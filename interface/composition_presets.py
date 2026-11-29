# Raster Classification
# Copyright (C) 2026 ANABA MANGA (https://anbmng.com).
# Derived from the Semi-Automatic Classification Plugin by Luca Congedo
# (GPL v3 or later). This file is part of Raster Classification and is
# distributed under the same license.

""" Predefined color compositions and spectral indices.

A preset picks the bands of the active band set by their center wavelength
(or, for Sentinel-2 files, by the band name such as B04 or B8A), so the user
does not need to count band positions.
"""

import os
import re
import time

from qgis.PyQt.QtWidgets import (
    QComboBox, QWidget, QHBoxLayout, QLabel
)
from qgis.core import (
    Qgis, QgsRasterLayer, QgsStyle, QgsColorRampShader, QgsRasterShader,
    QgsSingleBandPseudoColorRenderer, QgsProject, QgsTask, QgsFeedback,
    QgsApplication
)
from qgis.analysis import QgsRasterCalculator, QgsRasterCalculatorEntry

from ..core import config as cfg
from ..core import dock_progress
from ..core.language import tr

# spectral roles: (center wavelength in micrometers, tolerance)
ROLES = {
    'blue': (0.485, 0.04),
    'green': (0.560, 0.04),
    'red': (0.660, 0.04),
    'nir': (0.850, 0.05),
    'swir1': (1.610, 0.12),
    'swir2': (2.200, 0.15),
}
# Sentinel-2 band names for each role (used when wavelengths are missing)
S2_NAMES = {
    'blue': ('B02',), 'green': ('B03',), 'red': ('B04',),
    'nir': ('B08', 'B8A'), 'swir1': ('B11',), 'swir2': ('B12',),
}
ROLE_LABELS = {
    'blue': 'Blue (B02)', 'green': 'Green (B03)', 'red': 'Red (B04)',
    'nir': 'NIR (B08)', 'swir1': 'SWIR1 (B11)', 'swir2': 'SWIR2 (B12)',
}

CUSTOM_LABEL = 'Other (choose the bands)'

# every preset combo created (dock, toolbar)
COMBOS = []
CUSTOM_WIDGETS = []

# color composites: (label, (red, green, blue)); the first is the default
COMPOSITES = [
    ('Natural color (true color)', ('red', 'green', 'blue')),
    ('Color infrared (vegetation in red)', ('nir', 'red', 'green')),
    ('Agriculture', ('swir1', 'nir', 'blue')),
    ('Healthy vegetation', ('nir', 'swir1', 'blue')),
    ('Short-wave infrared', ('swir2', 'nir', 'red')),
    ('Urban', ('swir2', 'swir1', 'red')),
    ('Geology', ('swir2', 'swir1', 'blue')),
]
# spectral indices: (label, formula with two roles, min, max, ramp name)
INDICES = [
    ('NDVI - vegetation', ('nir', 'red'), -0.2, 0.9, 'RdYlGn'),
    ('NDWI - water', ('green', 'nir'), -0.8, 0.8, 'RdYlBu'),
    ('NDBI - built-up', ('swir1', 'nir'), -0.8, 0.5, 'Spectral'),
    ('NBR - burned areas', ('nir', 'swir2'), -0.5, 0.9, 'RdYlGn'),
]


def _wavelength_um(value):
    try:
        value = float(value)
    except (TypeError, ValueError):
        return None
    if value <= 0:
        return None
    # nanometers to micrometers
    return value / 1000 if value > 50 else value


def find_band(bandset_x, role):
    """ Return the band number of the band that best matches the role. """
    center, tolerance = ROLES[role]
    best = None
    best_distance = None
    for band in bandset_x.bands:
        wavelength = _wavelength_um(band['wavelength'])
        if wavelength is None:
            continue
        distance = abs(wavelength - center)
        if distance <= tolerance and (
                best_distance is None or distance < best_distance):
            best, best_distance = int(band['band_number']), distance
    if best is not None:
        return best
    # fallback: Sentinel-2 band name
    for name in S2_NAMES[role]:
        pattern = re.compile(r'(^|[_\W])%s(\W|_|$)' % name, re.IGNORECASE)
        for band in bandset_x.bands:
            if pattern.search(str(band['name'])):
                return int(band['band_number'])
    return None


def _message(text, level=Qgis.MessageLevel.Warning):
    cfg.iface.messageBar().pushMessage(
        'Raster Classification', tr(text), level=level, duration=8
    )


def _active_bandset(quiet=False):
    number = cfg.project_registry[cfg.reg_active_bandset_number]
    bandset_x = cfg.bandset_catalog.get_bandset_by_number(number)
    if bandset_x is None or bandset_x.get_band_count() == 0:
        if not quiet:
            _message('Add bands to the band set first (Open file or '
                     'Add layer).')
        return None, number
    return bandset_x, number


def missing_roles(bandset_x, roles):
    """ Labels of the roles without a matching band in the band set. """
    if bandset_x is None:
        return [ROLE_LABELS[r] for r in roles]
    return [ROLE_LABELS[r] for r in roles if find_band(bandset_x, r) is None]


def _missing_message(name, missing):
    return tr('%s needs the band(s): %s. Add them to the band set.') % (
        name, ', '.join(missing))


def apply_composite(roles, name='This composition', quiet=False):
    bandset_x, number = _active_bandset(quiet)
    if bandset_x is None:
        return False
    missing = missing_roles(bandset_x, roles)
    if missing:
        if not quiet:
            _message(_missing_message(name, missing))
        return False
    numbers = [find_band(bandset_x, r) for r in roles]
    cfg.composition_layer_name = tr(name) if name != 'This composition' else None
    try:
        result = bool(cfg.utils.set_rgb_color_composite(
            '%s-%s-%s' % tuple(numbers), number
        ))
    finally:
        cfg.composition_layer_name = None
    if result:
        hide_index_layers()
    return result


def apply_default():
    """ Display the natural color composite of a new band set; when the
    bands are not recognized, the first three bands are used. """
    if not apply_composite(COMPOSITES[0][1], COMPOSITES[0][0], quiet=True):
        number = cfg.project_registry[cfg.reg_active_bandset_number]
        cfg.composition_layer_name = tr(COMPOSITES[0][0])
        # a raster already composed (R, G, B in this order) is shown as it
        # is; otherwise the first three bands are taken as blue, green, red
        rgb = '3-2-1'
        try:
            bands = cfg.bandset_catalog.get_bandset_by_number(number).bands
            if bands.shape[0] == 3 or bands['raster_band'].max() > 1:
                rgb = '1-2-3'
        except Exception as err:
            cfg.logger.log.error(str(err))
        try:
            cfg.utils.set_rgb_color_composite(rgb, number)
        finally:
            cfg.composition_layer_name = None
    hide_custom_widgets()
    for combo in COMBOS:
        combo.blockSignals(True)
        combo.setCurrentIndex(0)
        combo.setProperty('previous', 0)
        combo.setProperty('composition', 0)
        combo.blockSignals(False)


def apply_index(label, roles, minimum, maximum, ramp_name):
    bandset_x, number = _active_bandset()
    if bandset_x is None:
        return False
    name = label.split(' ')[0]
    missing = missing_roles(bandset_x, roles)
    if missing:
        _message(_missing_message(name, missing))
        return False
    first = find_band(bandset_x, roles[0])
    second = find_band(bandset_x, roles[1])
    entries = []
    layers = []
    for ref, band_number in (('a', first), ('b', second)):
        layer = QgsRasterLayer(bandset_x.get_absolute_path(band_number))
        if not layer.isValid():
            _message(tr('Unable to open band %s') % band_number)
            return False
        layers.append(layer)
        entry = QgsRasterCalculatorEntry()
        entry.ref = '%s@1' % ref
        entry.raster = layer
        entry.bandNumber = 1
        entries.append(entry)
    # use the grid of the finer band for the result
    base = min(layers, key=lambda x: x.rasterUnitsPerPixelX())
    output = os.path.join(
        cfg.temp_dir, '%s_%s.tif' % (name, time.strftime('%Y%m%d_%H%M%S'))
    )
    calc = QgsRasterCalculator(
        '("a@1" - "b@1") / ("a@1" + "b@1")', output, 'GTiff', base.extent(),
        base.crs(), base.width(), base.height(), entries,
        QgsProject.instance().transformContext()
    )
    # the calculation runs in the background: QGIS stays usable
    task = IndexTask(calc, layers, output, name, number, minimum, maximum,
                     ramp_name)
    TASKS.append(task)
    QgsApplication.taskManager().addTask(task)
    # the bar of the panel follows the calculation, with Cancel
    dock_progress.start(task.cancel)
    task.progressChanged.connect(dock_progress.update)
    _message(
        tr('Calculating %s in the background (progress in the Tasks panel, '
           'you can keep working). The result is added to the map when '
           'finished.') % name, Qgis.MessageLevel.Info
    )
    return True


# running tasks (kept alive until they finish)
TASKS = []
# ids of the index layers added to the map
INDEX_LAYER_IDS = []


def hide_index_layers():
    """ Hide the index layers, so that the composition is visible. """
    root = QgsProject.instance().layerTreeRoot()
    for layer_id in list(INDEX_LAYER_IDS):
        node = root.findLayer(layer_id)
        if node is None:
            INDEX_LAYER_IDS.remove(layer_id)
        else:
            node.setItemVisibilityChecked(False)


def _combo_back_to_composition():
    for combo in COMBOS:
        composition = combo.property('composition') or 0
        combo.blockSignals(True)
        combo.setCurrentIndex(composition)
        combo.setProperty('previous', composition)
        combo.blockSignals(False)


class IndexTask(QgsTask):
    """ Calculation of a spectral index in a background task. """

    def __init__(self, calc, layers, output, name, number, minimum, maximum,
                 ramp_name):
        flag = getattr(QgsTask, 'Flag', QgsTask).CanCancel
        QgsTask.__init__(self, 'Raster Classification: %s' % name, flag)
        self.calc = calc
        # the input layers must stay alive during the calculation
        self.layers = layers
        self.output = output
        self.name = name
        self.number = number
        self.minimum = minimum
        self.maximum = maximum
        self.ramp_name = ramp_name
        self.feedback = QgsFeedback()
        self.feedback.progressChanged.connect(self.setProgress)

    def run(self):
        try:
            return self.calc.processCalculation(self.feedback) == 0
        except Exception as err:
            self.error = str(err)
            return False

    def cancel(self):
        self.feedback.cancel()
        QgsTask.cancel(self)

    def finished(self, result):
        if self in TASKS:
            TASKS.remove(self)
        self.layers = None
        dock_progress.finish()
        if not result:
            if os.path.isfile(self.output):
                try:
                    os.remove(self.output)
                except OSError:
                    pass
            _message(tr('%s calculation stopped.') % self.name)
            _combo_back_to_composition()
            return
        layer = QgsRasterLayer(
            self.output, '%s %s' % (self.name, self.number)
        )
        if not layer.isValid():
            _message(tr('Unable to open the %s result') % self.name)
            _combo_back_to_composition()
            return
        ramp = QgsStyle.defaultStyle().colorRamp(self.ramp_name)
        shader = QgsColorRampShader(self.minimum, self.maximum, ramp)
        shader.classifyColorRamp(7)
        raster_shader = QgsRasterShader()
        raster_shader.setRasterShaderFunction(shader)
        layer.setRenderer(QgsSingleBandPseudoColorRenderer(
            layer.dataProvider(), 1, raster_shader
        ))
        QgsProject.instance().addMapLayer(layer)
        INDEX_LAYER_IDS.append(layer.id())
        _message(tr('%s calculated: %s') % (self.name, self.output),
                 Qgis.MessageLevel.Info)


def _band_label(band):
    """ Short label of a band: name and center wavelength. """
    name = str(band['name'])
    last = name.split('_')[-1]
    short = last if len(last) <= 12 else name
    wavelength = _wavelength_um(band['wavelength'])
    if wavelength is not None and wavelength < 50:
        return '%s (%g \u00b5m)' % (short, wavelength)
    return short


def create_custom_widget(parent):
    """ Row with one list of bands for each of R, G and B. """
    widget = QWidget(parent)
    layout = QHBoxLayout(widget)
    layout.setContentsMargins(0, 0, 0, 0)
    widget.combos = []
    for letter, tip in (('R', 'Red'), ('G', 'Green'), ('B', 'Blue')):
        label = QLabel(letter, widget)
        label.setToolTip('%s band' % tip)
        combo = QComboBox(widget)
        combo.setToolTip('Band displayed in %s' % tip.lower())
        combo.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        combo.setMinimumContentsLength(8)
        combo.activated.connect(lambda _i, w=widget: apply_custom(w))
        layout.addWidget(label)
        layout.addWidget(combo, 1)
        widget.combos.append(combo)
    widget.setVisible(False)
    CUSTOM_WIDGETS.append(widget)
    return widget


def fill_custom_widget(widget, bandset_x):
    """ List the bands of the band set; keep the choice when possible. """
    previous = [c.currentData() for c in widget.combos]
    numbers = sorted(int(b['band_number']) for b in bandset_x.bands)
    defaults = []
    for i, role in enumerate(('red', 'green', 'blue')):
        value = previous[i] if previous[i] in numbers else None
        if value is None:
            value = find_band(bandset_x, role)
        if value is None:
            value = numbers[min(2 - i, len(numbers) - 1)]
        defaults.append(value)
    for combo, default in zip(widget.combos, defaults):
        combo.blockSignals(True)
        combo.clear()
        for band in sorted(bandset_x.bands, key=lambda b: b['band_number']):
            combo.addItem(_band_label(band), int(band['band_number']))
        combo.setCurrentIndex(max(0, combo.findData(default)))
        combo.blockSignals(False)


def apply_custom(widget):
    bandset_x, number = _active_bandset()
    if bandset_x is None:
        return False
    numbers = [c.currentData() for c in widget.combos]
    if None in numbers:
        return False
    cfg.composition_layer_name = tr('Custom composition')
    try:
        result = bool(cfg.utils.set_rgb_color_composite(
            '%s-%s-%s' % tuple(numbers), number
        ))
    finally:
        cfg.composition_layer_name = None
    if result:
        hide_index_layers()
    return result


def show_custom(widget):
    bandset_x, _n = _active_bandset()
    if bandset_x is None:
        return False
    fill_custom_widget(widget, bandset_x)
    widget.setVisible(True)
    return apply_custom(widget)


def hide_custom_widgets():
    for widget in CUSTOM_WIDGETS:
        widget.setVisible(False)


def export_composition_native():
    """ Open the export window of QGIS (Save raster layer as) for the
    displayed composition: format, extent, resolution and options as in
    QGIS. The mode "Image" saves the colours as displayed. """
    number = cfg.project_registry[cfg.reg_active_bandset_number]
    layer = cfg.virtual_bandset_dict.get(number)
    try:
        valid = (layer is not None and cfg.util_qgis.get_qgis_project()
                 .mapLayer(layer.id()) is not None)
    except RuntimeError:
        valid = False
    if not valid:
        _message('Display a color composition first.')
        return False
    cfg.iface.setActiveLayer(layer)
    cfg.iface.actionLayerSaveAs().trigger()
    return True


class ExportBandsTask(QgsTask):
    """ Export of the bands in a background task (the panel stays usable and
    the export can be cancelled). """

    def __init__(self, virtual, names, values):
        flag = getattr(QgsTask, 'Flag', QgsTask).CanCancel
        QgsTask.__init__(self, 'Raster Classification: %s' % tr(
            'Export all the bands'), flag)
        self.virtual = virtual
        self.names = names
        self.values = values
        self.selection = values['path'][:-4] + '_selection.vrt'
        self.error = None

    def _progress(self, complete, _message, _data):
        self.setProgress(complete * 100)
        return 0 if self.isCanceled() else 1

    def run(self):
        from osgeo import gdal
        values = self.values
        try:
            gdal.UseExceptions()
            # the chosen bands, with their names (a virtual file)
            select_options = dict(format='VRT', bandList=values['bands'])
            if values['nodata'] is not None:
                select_options['noData'] = values['nodata']
            chosen = gdal.Translate(self.selection, self.virtual,
                                    **select_options)
            for index, band in enumerate(values['bands']):
                chosen.GetRasterBand(index + 1).SetDescription(
                    self.names[band - 1])
            chosen.FlushCache()
            chosen = None
            creation = ['COMPRESS=%s' % values['compression']] + list(
                values['format_options'])
            x_res, y_res = values['resolution']
            west, north, east, south = values['window']
            if values['reproject']:
                warp_options = dict(
                    format=values['driver'], dstSRS=values['crs'],
                    outputBounds=(west, south, east, north), xRes=x_res,
                    yRes=y_res, resampleAlg=values['resampling'],
                    creationOptions=creation, multithread=True,
                    callback=self._progress)
                if values['nodata'] is not None:
                    warp_options['srcNodata'] = values['nodata']
                    warp_options['dstNodata'] = values['nodata']
                gdal.Warp(values['path'], self.selection, **warp_options)
            else:
                gdal.Translate(
                    values['path'], self.selection, format=values['driver'],
                    projWin=values['window'], xRes=x_res, yRes=y_res,
                    resampleAlg=values['resampling'],
                    creationOptions=creation, callback=self._progress)
            return not self.isCanceled()
        except Exception as err:
            self.error = str(err)
            return False

    def cancel(self):
        QgsTask.cancel(self)

    def finished(self, result):
        if self in TASKS:
            TASKS.remove(self)
        dock_progress.finish()
        path = self.values['path']
        try:
            os.remove(self.selection)
        except OSError:
            pass
        if not result:
            try:
                os.remove(path)
            except OSError:
                pass
            if self.isCanceled() or self.error is None:
                _message(tr('Export cancelled.'), Qgis.MessageLevel.Info)
            else:
                cfg.logger.log.error(self.error)
                _message(tr('Export failed: %s') % self.error,
                         Qgis.MessageLevel.Critical)
            return
        if self.values['add_to_map']:
            exported = cfg.iface.addRasterLayer(
                path, os.path.splitext(os.path.basename(path))[0])
            if exported is None or not exported.isValid():
                _message(tr('Export failed: %s') % path,
                         Qgis.MessageLevel.Critical)
                return
        _message(tr('Bands saved: %s') % path, Qgis.MessageLevel.Success)


def export_all_bands():
    """ Window of the export of all the bands of the band set (file, extent,
    resolution, bands, options); the bands are saved with their original
    values (no stretch), so the file can be classified later. """
    from ..ui.export_dialog import ExportBandsDialog
    if is_busy():
        _message('Wait for the running processing to finish.')
        return False
    bandset_x, number = _active_bandset()
    if bandset_x is None:
        return False
    names = [str(n) for n in bandset_x.bands['name'].tolist()]
    nodata = None
    try:
        value = float(bandset_x.bands['nodata'][0])
        if value == value:
            nodata = value
    except (TypeError, ValueError, IndexError):
        pass
    virtual = cfg.bandset_catalog.create_virtual_raster(
        bandset_number=number)
    dialog = ExportBandsDialog(
        virtual, names, cfg.map_canvas, nodata=nodata,
        directory=cfg.last_saved_dir or '', parent=cfg.iface.mainWindow())
    if not dialog.exec():
        return False
    values = dialog.values()
    cfg.last_saved_dir = os.path.dirname(values['path'])
    task = ExportBandsTask(virtual, names, values)
    TASKS.append(task)
    dock_progress.start(task.cancel)
    task.progressChanged.connect(dock_progress.update)
    QgsApplication.taskManager().addTask(task)
    return True


class PresetCombo(QComboBox):
    """ Combo of the predefined compositions; the entries whose bands are
    not in the band set are greyed out, with the missing bands as tooltip. """

    def showPopup(self):
        try:
            bandset_x, _n = _active_bandset(quiet=True)
            model = self.model()
            n = len(COMPOSITES)
            if is_busy():
                # a processing is running: no other composition can be
                # chosen until it is finished
                for i in range(self.count()):
                    item = model.item(i)
                    item.setEnabled(False)
                    item.setToolTip('Wait for the running processing')
                QComboBox.showPopup(self)
                return
            for i in range(self.count()):
                if i >= n + len(INDICES):
                    # custom composition: needs at least one band
                    model.item(i).setEnabled(bandset_x is not None)
                    continue
                roles = COMPOSITES[i][1] if i < n else INDICES[i - n][1]
                missing = missing_roles(bandset_x, roles)
                item = model.item(i)
                item.setEnabled(not missing)
                item.setToolTip(
                    '' if not missing else 'Missing: %s' % ', '.join(missing)
                )
        except Exception as err:
            cfg.log_exception(err)
        QComboBox.showPopup(self)


def is_busy():
    """ True while a processing (index calculation, band loading) runs. """
    return bool(TASKS) or dock_progress.is_active()


def preset_selected(combo, previous):
    index = combo.currentIndex()
    if is_busy():
        # not while another processing runs (wheel or keyboard)
        combo.blockSignals(True)
        combo.setCurrentIndex(previous)
        combo.blockSignals(False)
        _message('Wait for the running processing to finish.')
        return
    n = len(COMPOSITES)
    custom_index = n + len(INDICES)
    ok = False
    try:
        if index == custom_index:
            widget = getattr(combo, 'custom_widget', None)
            ok = widget is not None and show_custom(widget)
            if ok:
                combo.setProperty('composition', index)
        elif index < n:
            hide_custom_widgets()
            ok = apply_composite(COMPOSITES[index][1], COMPOSITES[index][0])
            if ok:
                combo.setProperty('composition', index)
        else:
            # the calculation starts in the background: the combo shows the
            # index, and goes back to the composition if it fails
            ok = apply_index(*INDICES[index - n])
    except Exception as err:
        cfg.logger.log.error(str(err))
        _message(str(err))
    if ok:
        combo.setProperty('previous', index)
    else:
        combo.blockSignals(True)
        combo.setCurrentIndex(previous)
        combo.blockSignals(False)


def retranslate():
    """ The entries of the lists are shown in the language of the plugin. """
    for combo in COMBOS:
        labels = [c[0] for c in COMPOSITES] + [i[0] for i in INDICES]
        for index, label in enumerate(labels):
            if index < combo.count():
                combo.setItemText(index, tr(label))
        if combo.count() > len(labels):
            combo.setItemText(len(labels), tr(CUSTOM_LABEL))


def create_combo(parent, with_custom=False):
    combo = PresetCombo(parent)
    for label, _roles in COMPOSITES:
        combo.addItem(label)
    for label, *_rest in INDICES:
        combo.addItem(label)
    if with_custom:
        combo.addItem(CUSTOM_LABEL)
    combo.setProperty('previous', 0)
    combo.setProperty('composition', 0)
    combo.setToolTip(
        'Color composition of the band set (default: natural color), or '
        'calculation of a spectral index. Entries that need bands missing '
        'from the band set are greyed out.'
    )
    combo.activated.connect(
        lambda _i, c=combo: preset_selected(c, c.property('previous') or 0)
    )
    COMBOS.append(combo)
    return combo
