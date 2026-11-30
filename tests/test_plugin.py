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


    def test_every_translate_text_has_a_french_translation(self):
        language = __import__(NAME + '.core.language', fromlist=['x'])
        missing = []
        for path in plugin_python_files():
            if os.sep + 'lib' + os.sep in path:
                continue
            with open(path, encoding='utf-8') as handle:
                tree = ast.parse(handle.read())
            for node in ast.walk(tree):
                if (not isinstance(node, ast.Call) or len(node.args) < 2
                        or getattr(node.func, 'attr', None) != 'translate'):
                    continue
                arg = node.args[1]
                if (isinstance(arg, ast.Constant)
                        and isinstance(arg.value, str) and arg.value.strip()
                        and language.lookup(arg.value) is None):
                    missing.append('%s:%s %r' % (
                        os.path.basename(path), node.lineno, arg.value[:50]))
        self.assertEqual(missing, [])


class MemoryTests(unittest.TestCase):
    def test_ram_value_is_limited_to_a_quarter_of_the_memory(self):
        get_app()
        system = __import__(NAME + '.core.utils_system', fromlist=['x'])
        total = system.total_memory_mb()
        self.assertIsNotNone(total)
        self.assertGreater(total, 512)
        quarter = max(1000, int(total / 4))
        self.assertEqual(system.default_ram(), quarter)
        self.assertEqual(system.limit_ram(978944), quarter)
        # below 1000 the library reads gigabytes: replaced by the default
        self.assertEqual(system.limit_ram(956), quarter)
        self.assertEqual(system.limit_ram(1000), min(1000, quarter))


class ExcepthookFilterTests(unittest.TestCase):
    """ With the French translator, QGIS can offer texts that are not UTF-8
    (accents of a layer path): the error without traceback is not reported,
    the other errors are. """

    def test_only_the_error_without_traceback_is_filtered(self):
        import sys
        get_app()
        language = __import__(NAME + '.core.language', fromlist=['x'])
        calls = []
        original = sys.excepthook
        base = sys.excepthook = lambda t, v, tb: calls.append(t)
        try:
            language.set_language('fr', remember=False)
            hook = sys.excepthook
            self.assertIsNot(hook, base)
            error = UnicodeDecodeError('utf-8', b'F:/T', 4, 5, 'invalid')
            hook(UnicodeDecodeError, error, None)
            self.assertEqual(calls, [])
            try:
                raise error
            except UnicodeDecodeError:
                exc_type, exc_value, exc_tb = sys.exc_info()
            hook(exc_type, exc_value, exc_tb)
            hook(ValueError, ValueError('x'), None)
            self.assertEqual(calls, [UnicodeDecodeError, ValueError])
            language.set_language('en', remember=False)
            self.assertIs(sys.excepthook, base)
            self.assertEqual(language.current_language(), 'en')
        finally:
            language.set_language('en', remember=False)
            sys.excepthook = original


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


class MixedResolutionTests(unittest.TestCase):
    """ Bands of several resolutions (10 m and 60 m): a small ROI has the same
    pixels in every band, so its signature has no empty value. """

    def test_small_roi_signature_has_no_empty_value(self):
        import math
        from osgeo import gdal, ogr, osr
        import rc_remotior_sensus
        get_app()
        folder = tempfile.mkdtemp()
        paths = []
        for name, size, step in (('fine', 120, 10.0), ('coarse', 20, 60.0)):
            path = os.path.join(folder, name + '.tif')
            dataset = gdal.GetDriverByName('GTiff').Create(
                path, size, size, 1, gdal.GDT_UInt16)
            dataset.SetGeoTransform((500000.0, step, 0.0, 4001200.0, 0.0,
                                     -step))
            dataset.SetProjection('EPSG:32632')
            dataset.GetRasterBand(1).Fill(100 if name == 'fine' else 900)
            dataset = None
            paths.append(path)
        roi = os.path.join(folder, 'roi.gpkg')
        source = ogr.GetDriverByName('GPKG').CreateDataSource(roi)
        srs = osr.SpatialReference()
        srs.ImportFromEPSG(32632)
        layer = source.CreateLayer('roi', srs, ogr.wkbPolygon)
        feature = ogr.Feature(layer.GetLayerDefn())
        # 50 m x 50 m: 25 pixels of 10 m, at most one pixel of 60 m
        feature.SetGeometry(ogr.CreateGeometryFromWkt(
            'POLYGON((500500 4000700,500550 4000700,500550 4000650,'
            '500500 4000650,500500 4000700))'))
        layer.CreateFeature(feature)
        source = None
        session = rc_remotior_sensus.Session(
            n_processes=1, available_ram=500, temporary_directory=folder,
            log_level=40)
        try:
            catalog = session.bandset_catalog()
            catalog.create_bandset(paths=paths, bandset_number=1,
                                   insert=False)
            signatures = session.spectral_signatures_catalog(
                bandset=catalog.get(1))
            values, _std, _wavelengths, count = signatures.calculate_signature(
                roi)
            self.assertFalse(any(math.isnan(float(v)) for v in values))
            self.assertGreaterEqual(count, 9)
            self.assertEqual(sorted(round(float(v)) for v in values),
                             [100, 900])
        finally:
            session.close()


class MaximumLikelihoodMixedResolutionTests(unittest.TestCase):
    """ Maximum likelihood with 10 m and 60 m bands: the pixels of a ROI are
    labelled with the class of the ROI. """

    def test_roi_pixels_get_their_own_class(self):
        import numpy as np
        from osgeo import gdal, ogr, osr
        import rc_remotior_sensus
        get_app()
        folder = tempfile.mkdtemp()
        rng = np.random.RandomState(3)
        left = np.zeros((120, 120), bool)
        left[:, :60] = True
        paths = []
        for name, size, step, level in (
                ('f1', 120, 10.0, (300, 900)), ('f2', 120, 10.0, (500, 700)),
                ('f3', 120, 10.0, (800, 600)), ('c1', 20, 60.0, (200, 1000)),
                ('c2', 20, 60.0, (400, 800))):
            if size == 120:
                mask = left
            else:
                mask = np.zeros((20, 20), bool)
                mask[:, :10] = True
            data = np.where(mask, level[0], level[1]) + rng.normal(
                0, 25 if size == 120 else 4, (size, size))
            if size == 20:
                # a gradient: the mean of a ROI depends on how its pixels
                # are weighted in the coarse bands
                data = data + 40 * (np.arange(20)[None, :] % 10)
            path = os.path.join(folder, name + '.tif')
            dataset = gdal.GetDriverByName('GTiff').Create(
                path, size, size, 1, gdal.GDT_UInt16)
            dataset.SetGeoTransform((500000.0, step, 0.0, 4001200.0, 0.0,
                                     -step))
            dataset.SetProjection('EPSG:32632')
            dataset.GetRasterBand(1).WriteArray(data.astype('uint16'))
            dataset = None
            paths.append(path)
        session = rc_remotior_sensus.Session(
            n_processes=1, available_ram=500, temporary_directory=folder,
            log_level=40)
        try:
            catalog = session.bandset_catalog()
            catalog.create_bandset(paths=paths, bandset_number=1,
                                   insert=False)
            bandset = catalog.get(1)
            signatures = session.spectral_signatures_catalog(bandset=bandset)
            rois = {1: (500110, 500260), 2: (500710, 500860)}
            for value, (x0, x1) in rois.items():
                roi = os.path.join(folder, 'roi%d.gpkg' % value)
                source = ogr.GetDriverByName('GPKG').CreateDataSource(roi)
                srs = osr.SpatialReference()
                srs.ImportFromEPSG(32632)
                layer = source.CreateLayer('roi', srs, ogr.wkbPolygon)
                feature = ogr.Feature(layer.GetLayerDefn())
                feature.SetGeometry(ogr.CreateGeometryFromWkt(
                    'POLYGON((%d 4000900,%d 4000900,%d 4000750,%d 4000750,'
                    '%d 4000900))' % (x0, x1, x1, x0, x0)))
                layer.CreateFeature(feature)
                source = None
                signatures.import_vector(
                    roi, macroclass_value=value, class_value=value,
                    macroclass_name='c%d' % value, class_name='c%d' % value)
            result = session.band_classification(
                input_bands=bandset,
                output_path=os.path.join(folder, 'out.tif'),
                spectral_signatures=signatures, macroclass=True,
                algorithm_name=session.configurations.maximum_likelihood,
                threshold=False, signature_raster=False,
                cross_validation=False, classification_confidence=False)
            self.assertTrue(result.check)
            labels = gdal.Open(result.path).ReadAsArray()
            self.assertGreater(float((labels[:, :60] == 1).mean()), 0.9)
            self.assertGreater(float((labels[:, 60:] == 2).mean()), 0.9)
        finally:
            session.close()


class RemoveSignatureTests(unittest.TestCase):
    """ A class stays in the list when its last ROI is deleted from the
    list of ROIs (and it is removed when the class itself is deleted). """

    def _catalog(self, folder, session):
        from osgeo import gdal, ogr, osr
        path = os.path.join(folder, 'band.tif')
        dataset = gdal.GetDriverByName('GTiff').Create(
            path, 40, 40, 1, gdal.GDT_UInt16)
        dataset.SetGeoTransform((500000.0, 10.0, 0.0, 4000400.0, 0.0, -10.0))
        dataset.SetProjection('EPSG:32632')
        dataset.GetRasterBand(1).Fill(100)
        dataset = None
        roi = os.path.join(folder, 'roi.gpkg')
        source = ogr.GetDriverByName('GPKG').CreateDataSource(roi)
        srs = osr.SpatialReference()
        srs.ImportFromEPSG(32632)
        layer = source.CreateLayer('roi', srs, ogr.wkbPolygon)
        feature = ogr.Feature(layer.GetLayerDefn())
        feature.SetGeometry(ogr.CreateGeometryFromWkt(
            'POLYGON((500100 4000300,500200 4000300,500200 4000200,'
            '500100 4000200,500100 4000300))'))
        layer.CreateFeature(feature)
        source = None
        catalog = session.bandset_catalog()
        catalog.create_bandset(paths=[path], bandset_number=1, insert=False)
        signatures = session.spectral_signatures_catalog(
            bandset=catalog.get(1))
        signatures.import_vector(roi, macroclass_value=1, class_value=1,
                                 macroclass_name='eau', class_name='eau')
        return signatures

    def test_macroclass_is_kept_or_removed(self):
        import rc_remotior_sensus
        get_app()
        folder = tempfile.mkdtemp()
        session = rc_remotior_sensus.Session(
            n_processes=1, available_ram=500, temporary_directory=folder,
            log_level=40)
        try:
            for keep in (True, False):
                signatures = self._catalog(
                    tempfile.mkdtemp(dir=folder), session)
                self.assertIn(1, signatures.macroclasses)
                identifier = signatures.table.signature_id[0]
                signatures.remove_signature_by_id(
                    signature_id=identifier, keep_macroclass=keep)
                self.assertEqual(1 in signatures.macroclasses, keep)
        finally:
            session.close()


class UpdateRepositoryTests(unittest.TestCase):
    """ The repository of anbmng.com is added only when it does not exist,
    and removed only when the plugin added it. """

    NAME = 'ANB MNG TEST'
    URL = 'https://anbmng.com/plugins.xml'

    def setUp(self):
        get_app()
        self.updates = __import__(NAME + '.core.updates', fromlist=['x'])
        self._clean()

    def tearDown(self):
        self._clean()

    def _clean(self):
        from qgis.core import QgsSettings
        settings = QgsSettings()
        settings.remove('app/plugin_repositories/' + self.NAME)
        settings.remove(self.updates.ADDED_BY_PLUGIN_KEY + '/' + self.NAME)

    def test_added_then_removed(self):
        from qgis.core import QgsSettings
        updates = self.updates
        self.assertFalse(updates.is_registered(self.NAME))
        self.assertTrue(updates.register_repository(self.NAME, self.URL))
        settings = QgsSettings()
        group = 'app/plugin_repositories/' + self.NAME
        self.assertEqual(settings.value(group + '/url'), self.URL)
        self.assertTrue(settings.value(group + '/enabled', type=bool))
        self.assertEqual(settings.value(group + '/authcfg'), '')
        self.assertTrue(updates.added_by_plugin(self.NAME))
        self.assertTrue(updates.unregister_repository(self.NAME))
        self.assertFalse(updates.is_registered(self.NAME))

    def test_existing_entry_is_kept(self):
        from qgis.core import QgsSettings
        updates = self.updates
        QgsSettings().setValue(
            'app/plugin_repositories/%s/url' % self.NAME, 'https://x.test/')
        self.assertFalse(updates.register_repository(self.NAME, self.URL))
        self.assertFalse(updates.unregister_repository(self.NAME))
        self.assertTrue(updates.is_registered(self.NAME))
        self.assertEqual(QgsSettings().value(
            'app/plugin_repositories/%s/url' % self.NAME), 'https://x.test/')


class UpdateBoxTests(unittest.TestCase):
    def test_box_is_unticked_by_default_and_has_a_text(self):
        get_app()
        from qgis.core import QgsSettings
        if QgsSettings().contains('app/plugin_repositories/ANB MNG/url'):
            self.skipTest('the repository already exists in this profile')
        page_module = __import__(NAME + '.ui.settings_page', fromlist=['x'])
        page = page_module.SettingsPage('Version test')
        self.assertFalse(page.check_updates.isChecked())
        self.assertIn('anbmng.com', page.check_updates.text())
        self.assertTrue(page.check_updates.toolTip())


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
        finally:
            session.close()


if __name__ == '__main__':
    unittest.main()
