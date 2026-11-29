# Raster Classification
# Copyright (C) 2026 ANABA MANGA (https://anbmng.com).
# Derived from the Semi-Automatic Classification Plugin by Luca Congedo
# (GPL v3 or later). This file is part of Raster Classification and is
# distributed under the same license.

""" Export of the composition and of all the bands. """

import os

from qgis.core import Qgis, QgsTask, QgsApplication

from ..core import config as cfg
from ..core import dock_progress
from ..core.language import tr
from .composition_data import TASKS
from .composition_bands import _message, _active_bandset, is_busy


__all__ = [
    'export_composition_native',
    'ExportBandsTask',
    'export_all_bands',
]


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
