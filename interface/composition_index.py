# Raster Classification
# Copyright (C) 2026 ANABA MANGA (https://anbmng.com).
# Derived from the Semi-Automatic Classification Plugin by Luca Congedo
# (GPL v3 or later). This file is part of Raster Classification and is
# distributed under the same license.

""" Calculation of the spectral indices in a background task. """

import os
import time

from qgis.core import (
    Qgis, QgsRasterLayer, QgsStyle, QgsColorRampShader, QgsRasterShader,
    QgsSingleBandPseudoColorRenderer, QgsProject, QgsTask, QgsFeedback,
    QgsApplication
)
from qgis.analysis import QgsRasterCalculator, QgsRasterCalculatorEntry

from ..core import config as cfg
from ..core import dock_progress
from ..core.language import tr
from .composition_data import COMBOS, TASKS, INDEX_LAYER_IDS
from .composition_bands import _message, _active_bandset, missing_roles, _missing_message, find_band


__all__ = [
    'hide_index_layers',
    '_combo_back_to_composition',
    'IndexTask',
    'apply_index',
]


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
        self.error = None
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
