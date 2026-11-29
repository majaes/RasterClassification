""" Checks of the plugin that run without the QGIS window.

Run them with the Python of QGIS, from the folder that contains the
RasterClassification folder:

    python-qgis-ltr.bat -m unittest discover -s RasterClassification/tests -v
"""
import ast
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
PLUGIN = os.path.dirname(HERE)
PARENT = os.path.dirname(PLUGIN)
for folder in (PARENT, PLUGIN, os.path.join(PLUGIN, 'lib')):
    if folder not in sys.path:
        sys.path.insert(0, folder)
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

NAME = os.path.basename(PLUGIN)
_APP = []


def get_app():
    """ One QGIS application for all the tests (the windows need it). """
    if not _APP:
        from qgis.core import QgsApplication
        app = QgsApplication([], False)
        app.initQgis()
        _APP.append(app)
    return _APP[0]


def plugin_python_files():
    for root, dirs, files in os.walk(PLUGIN):
        rel = os.path.relpath(root, PLUGIN).replace('\\', '/')
        if rel.startswith(('remotior_sensus', 'dev', 'releases', 'docs',
                           'tests', '.git')):
            continue
        for name in files:
            path = os.path.join(root, name)
            if (name.endswith('.py') and 'resources_rc' not in name
                    and not name.startswith('ui_')):
                yield path


class ImportTests(unittest.TestCase):
    """ Every module of the plugin imports, and the windows are built. """

    def test_all_modules_import(self):
        import importlib
        get_app()
        failed = []
        for folder in ('core', 'interface', 'ui', 'spectral_signature',
                       'map_pointers'):
            for name in sorted(os.listdir(os.path.join(PLUGIN, folder))):
                if name.endswith('.py') and name != '__init__.py':
                    module = '%s.%s.%s' % (NAME, folder, name[:-3])
                    try:
                        importlib.import_module(module)
                    except Exception as err:
                        failed.append('%s: %s' % (module, err))
        try:
            importlib.import_module(NAME + '.raster_classification')
        except Exception as err:
            failed.append('raster_classification: %s' % err)
        self.assertEqual(failed, [])

    def test_windows_are_built(self):
        get_app()
        module = __import__(NAME + '.ui.raster_classification_dialog',
                            fromlist=['x'])
        for name in ('RasterClassificationDialog', 'SpectralSignatureDialog',
                     'WidgetDialog'):
            window = getattr(module, name)()
            self.assertIsNotNone(window.ui)
        dock = module.DockClassSimplifiedDialog(None, None)
        self.assertIsNotNone(dock.ui)


class TranslationTests(unittest.TestCase):
    def test_every_tr_text_has_a_french_translation(self):
        language = __import__(NAME + '.core.language', fromlist=['x'])
        missing = []
        for path in plugin_python_files():
            with open(path, encoding='utf-8') as handle:
                tree = ast.parse(handle.read())
            for node in ast.walk(tree):
                if not isinstance(node, ast.Call) or not node.args:
                    continue
                func = getattr(node.func, 'id', None) or getattr(
                    node.func, 'attr', None)
                arg = node.args[0]
                if (func == 'tr' and isinstance(arg, ast.Constant)
                        and isinstance(arg.value, str) and arg.value.strip()
                        and language.lookup(arg.value) is None):
                    missing.append('%s:%s %r' % (
                        os.path.basename(path), node.lineno, arg.value[:50]))
        self.assertEqual(missing, [])


class SatelliteDetectionTests(unittest.TestCase):
    def setUp(self):
        self.detect = __import__(
            NAME + '.interface.satellite_detection', fromlist=['x'])

    def test_sentinel2_names(self):
        paths = ['T32NQJ_20210511T093031_B%s.jp2' % b
                 for b in ('02', '03', '04', '8A')]
        self.assertEqual(self.detect.detect_satellite(paths), 'Sentinel-2')

    def test_landsat_names(self):
        paths = ['LC08_L2SP_195029_20210511_20210518_02_T1_SR_B%s.TIF' % b
                 for b in (2, 3, 4)]
        self.assertEqual(self.detect.detect_satellite(paths),
                         'Landsat 8 OLI')

    def test_unknown_names_give_nothing(self):
        self.assertIsNone(self.detect.detect_satellite(['image.tif']))

    def test_suggestion_from_the_number_of_bands(self):
        self.assertEqual(self.detect.suggest_by_band_count(13), 'Sentinel-2')
        self.assertIsNone(self.detect.suggest_by_band_count(5))


class OptionalPackageTests(unittest.TestCase):
    """ An algorithm that needs a package which is missing is refused with a
    clear message instead of failing; the others are never refused. """

    def test_missing_package_is_detected(self):
        import importlib
        import rc_remotior_sensus
        get_app()
        cfg = importlib.import_module(NAME + '.core.config')
        tab = importlib.import_module(NAME + '.interface.classification_tab')
        folder = tempfile.mkdtemp()
        cfg.rs = rc_remotior_sensus.Session(
            n_processes=1, available_ram=500, temporary_directory=folder,
            log_level=40)
        try:
            conf = cfg.rs.configurations
            self.assertIsNone(tab._missing_package(conf.maximum_likelihood))
            self.assertIsNone(tab._missing_package(conf.minimum_distance))
            try:
                import sklearn  # noqa
                expected = None
            except Exception:
                expected = 'scikit-learn'
            self.assertEqual(tab._missing_package(conf.random_forest),
                             expected)
        finally:
            cfg.rs.close()
            cfg.rs = None


class TreeItemTests(unittest.TestCase):
    """ QTreeWidgetItem.setData needs (column, role, value): a call with two
    arguments whose first one is a column raises a TypeError. """

    def test_tree_item_setdata_has_a_role(self):
        wrong = []
        for path in plugin_python_files():
            with open(path, encoding='utf-8') as handle:
                tree = ast.parse(handle.read())
            for node in ast.walk(tree):
                if (isinstance(node, ast.Call)
                        and getattr(node.func, 'attr', None) == 'setData'
                        and len(node.args) == 2
                        and isinstance(node.args[0], ast.Name)
                        and node.args[0].id == 'column'):
                    wrong.append('%s:%s' % (os.path.basename(path),
                                            node.lineno))
        self.assertEqual(wrong, [])


class ExportedLayerStyleTests(unittest.TestCase):
    """ The exported bands are shown like the composition they come from. """

    def test_bands_of_the_composition_and_stretch(self):
        import importlib
        from osgeo import gdal
        from qgis.core import QgsRasterLayer
        get_app()
        cfg = importlib.import_module(NAME + '.core.config')
        export = importlib.import_module(
            NAME + '.interface.composition_export')
        folder = tempfile.mkdtemp()
        path = os.path.join(folder, 'five.tif')
        dataset = gdal.GetDriverByName('GTiff').Create(
            path, 10, 10, 4, gdal.GDT_UInt16)
        dataset.SetGeoTransform((500000.0, 10.0, 0.0, 4000000.0, 0.0, -10.0))
        dataset.SetProjection('EPSG:32632')
        for band in range(4):
            dataset.GetRasterBand(band + 1).Fill(10 * (band + 1))
        dataset = None
        calls = []

        class Util:
            @staticmethod
            def set_raster_contrast_enhancement(layer, contrast):
                calls.append(contrast)

        cfg.util_qgis = Util
        try:
            # the composition (8, 7, 3) with a file that keeps the bands
            # [3, 8, 1, 7] in this order: 8 is the 2nd, 7 the 4th, 3 the 1st
            layer = QgsRasterLayer(path, 'x')
            self.assertTrue(layer.isValid())
            self.assertTrue(export.style_exported_layer(
                layer, (8, 7, 3), [3, 8, 1, 7]))
            renderer = layer.renderer()
            self.assertEqual((renderer.redBand(), renderer.greenBand(),
                              renderer.blueBand()), (2, 4, 1))
            self.assertEqual(len(calls), 1)
            # a band of the composition is not in the file: the default
            # bands are kept, the stretch is applied
            layer = QgsRasterLayer(path, 'y')
            renderer = layer.renderer()
            default = (renderer.redBand(), renderer.greenBand(),
                       renderer.blueBand())
            export.style_exported_layer(layer, (8, 7, 3), [1, 2, 3, 4])
            renderer = layer.renderer()
            self.assertEqual((renderer.redBand(), renderer.greenBand(),
                              renderer.blueBand()), default)
            self.assertEqual(len(calls), 2)
        finally:
            cfg.util_qgis = None


class CompositionVrtTests(unittest.TestCase):
    """ The export of the composition offers only its three bands. """

    def test_vrt_with_the_three_bands_named(self):
        import importlib
        from osgeo import gdal
        export = importlib.import_module(
            NAME + '.interface.composition_export')
        folder = tempfile.mkdtemp()
        path = os.path.join(folder, 'four.tif')
        dataset = gdal.GetDriverByName('GTiff').Create(
            path, 6, 4, 4, gdal.GDT_UInt16)
        dataset.SetGeoTransform((500000.0, 10.0, 0.0, 4000000.0, 0.0, -10.0))
        dataset.SetProjection('EPSG:32632')
        for band in range(4):
            dataset.GetRasterBand(band + 1).Fill(10 * (band + 1))
        dataset = None
        vrt = os.path.join(folder, 'three.vrt')
        export.build_composition_vrt(
            path, [4, 2, 1], ['b1', 'b2', 'b3', 'b4'], vrt)
        result = gdal.Open(vrt)
        self.assertEqual(result.RasterCount, 3)
        self.assertEqual(
            [result.GetRasterBand(i + 1).GetDescription() for i in range(3)],
            ['b4', 'b2', 'b1'])
        self.assertEqual(
            [int(result.GetRasterBand(i + 1).ReadAsArray()[0, 0])
             for i in range(3)], [40, 20, 10])


class CustomSourceTests(unittest.TestCase):
    def test_assets_are_split(self):
        sources = __import__(NAME + '.core.custom_sources', fromlist=['x'])
        self.assertEqual(sources.parse_assets(' B02, B03 ,,B04'),
                         ['B02', 'B03', 'B04'])


class MultibandBandsetTests(unittest.TestCase):
    """ A raster already composed (several bands in one file). """

    def test_bands_of_one_file_and_export_values(self):
        from osgeo import gdal
        import rc_remotior_sensus as remotior_sensus
        self.assertIsNotNone(get_app())
        folder = tempfile.mkdtemp()
        path = os.path.join(folder, 'stack.tif')
        driver = gdal.GetDriverByName('GTiff')
        dataset = driver.Create(path, 20, 10, 3, gdal.GDT_UInt16)
        dataset.SetGeoTransform((500000.0, 10.0, 0.0, 4000000.0, 0.0, -10.0))
        dataset.SetProjection('EPSG:32632')
        for band in range(3):
            dataset.GetRasterBand(band + 1).Fill(100 * (band + 1))
        dataset = None
        session = remotior_sensus.Session(
            n_processes=1, available_ram=500, temporary_directory=folder,
            log_level=40)
        try:
            catalog = session.bandset_catalog()
            catalog.create_bandset(paths=[path], bandset_number=1,
                                   insert=False)
            bandset = catalog.get(1)
            self.assertEqual(bandset.get_band_count(), 3)
            self.assertEqual(bandset.bands['raster_band'].tolist(), [1, 2, 3])
            virtual = catalog.create_virtual_raster(bandset_number=1)
            dialog_module = __import__(NAME + '.ui.export_dialog',
                                       fromlist=['x'])
            dialog = dialog_module.ExportBandsDialog(
                virtual, ['a', 'b', 'c'], None, nodata=0, directory=folder)
            dialog.path_edit.setText(os.path.join(folder, 'out'))
            values = dialog.values()
            self.assertEqual(values['bands'], [1, 2, 3])
            self.assertEqual(values['resolution'], (10.0, 10.0))
            self.assertFalse(values['reproject'])
            self.assertTrue(values['path'].endswith('out.tif'))
        finally:
            session.close()


if __name__ == '__main__':
    unittest.main()
