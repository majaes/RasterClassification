# SemiAutomaticClassificationPlugin
# The Semi-Automatic Classification Plugin for QGIS allows for the supervised 
# classification of remote sensing images, providing tools for the download, 
# the preprocessing and postprocessing of images.
# begin: 2012-12-29
# Copyright (C) 2012-2026 by Luca Congedo.
# Author: Luca Congedo
# Email: ing.congedoluca@gmail.com
#
# This file is part of SemiAutomaticClassificationPlugin.
# SemiAutomaticClassificationPlugin is free software: you can redistribute it 
# and/or modify it under the terms of the GNU General Public License 
# as published by the Free Software Foundation, 
# either version 3 of the License, or (at your option) any later version.
# SemiAutomaticClassificationPlugin is distributed in the hope that it will be 
# useful, but WITHOUT ANY WARRANTY; without even the implied warranty
# of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.
# See the GNU General Public License for more details.
# You should have received a copy of the GNU General Public License
# along with SemiAutomaticClassificationPlugin. 
# If not, see <https://www.gnu.org/licenses/>.
"""Band set: loading of files and layers into the band set.
"""

from qgis.PyQt.QtWidgets import QApplication, QListWidgetItem

cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])
from qgis.core import Qgis
from ..core import dock_progress
from ..core.language import tr
from .bandset_common import RASTER_FILTER
from .bandset_table import band_set_to_table
from .bandset_wavelength import (
    auto_detect_satellite, suggest_satellite_by_band_count
)


# add file to band set action
# noinspection PyTypeChecker
def add_file_to_band_set_action():
    files = cfg.util_qt.get_open_files(
        None, QApplication.translate('semiautomaticclassificationplugin',
                                     'Select input raster'),
        '', RASTER_FILTER
    )
    add_file_to_band_set(files)


# add loaded band to current band set
def add_loaded_band_to_bandset():
    cfg.logger.log.info('add_loaded_band_to_bandset')
    # clear the list
    cfg.widget_dialog.ui.listWidget.clear()
    # add raster list
    # noinspection PyArgumentList
    layers = cfg.util_qgis.get_qgis_project().mapLayers().values()
    layer_path_list = []
    for layer in sorted(layers, key=lambda c: c.name()):
        # single band rasters and rasters already composed (several bands)
        if layer.type() == cfg.util_qgis.get_qgis_map_raster():
            item = QListWidgetItem()
            item.setCheckState(cfg.util_qt.get_unchecked())
            item.setText(layer.name())
            layer_path_list.append(layer.source().split("|layername=")[0])
            cfg.widget_dialog.ui.listWidget.addItem(item)
    cfg.dialog_accepted = False
    cfg.widget_dialog.exec()
    if cfg.dialog_accepted:
        checked_files = []
        for index in range(cfg.widget_dialog.ui.listWidget.count()):
            if (cfg.widget_dialog.ui.listWidget.item(index).checkState()
                    == cfg.util_qt.get_checked()):
                checked_files.append(layer_path_list[index])
        add_file_to_band_set(checked_files)


# create the band set from files; the loading can be cancelled
def _create_bandset(files, bandset_number, unit, root_directory, wavelengths):
    if wavelengths is not None or len(files) < 2:
        cfg.bandset_catalog.create_bandset(
            paths=files, bandset_number=bandset_number, insert=False,
            unit=unit, root_directory=root_directory,
            wavelengths=wavelengths
        )
        return
    # first file, then the others one by one (with progress and Cancel)
    cfg.bandset_catalog.create_bandset(
        paths=files[:1], bandset_number=bandset_number, insert=False,
        unit=unit, root_directory=root_directory, wavelengths=wavelengths
    )
    total = len(files)
    for i, file in enumerate(files[1:], start=1):
        dock_progress.update(100 * i / total)
        QApplication.instance().processEvents()
        if dock_progress.is_cancelled():
            # back to the empty band set
            cfg.bandset_catalog.clear_bandset(bandset_number)
            return
        cfg.bandset_catalog.add_band_to_bandset(
            path=file, bandset_number=bandset_number, raster_band=1,
            root_directory=root_directory
        )


def _loading_cancelled():
    cfg.iface.messageBar().pushMessage(
        'Raster Classification', tr('Loading cancelled.'),
        level=Qgis.MessageLevel.Warning, duration=5
    )


# add files to band set
def add_file_to_band_set(files):
    if len(files) > 0:
        # moving progress bar while the data are imported
        dock_progress.busy(tr('Loading bands ...'))
        QApplication.instance().processEvents()
        try:
            _add_file_to_band_set(files)
        finally:
            dock_progress.finish()


def _file_band_count(path):
    """ Number of bands of a raster file (1 when it cannot be read). """
    try:
        from osgeo import gdal
        dataset = gdal.Open(path)
        return max(1, dataset.RasterCount)
    except Exception as err:
        cfg.logger.log.error(str(err))
        return 1


def _add_file_to_band_set(files):
    if len(files) > 0:
        cfg.logger.log.debug('add_file_to_band_set files: %s' % str(files))
        cfg.rs.configurations.action = True
        bandset_number = cfg.project_registry[cfg.reg_active_bandset_number]
        unit = cfg.dialog.ui.unit_combo.currentText()
        satellite = cfg.dialog.ui.wavelength_sat_combo.currentText()
        root_directory = cfg.dialog.ui.root_dir_lineEdit.text()
        if len(root_directory) == 0:
            root_directory = None
        if root_directory is not None:
            temp_files = []
            for f in files:
                temp_files.append(
                    cfg.utils.absolute_to_relative(f, root_directory)
                )
            files = temp_files
        if satellite == cfg.rs.configurations.no_satellite:
            wavelengths = None
        else:
            wavelengths = [satellite]
            unit = None
        # check empty bandset
        bandset_x = cfg.bandset_catalog.get_bandset_by_number(bandset_number)
        cfg.logger.log.debug('bandset_x: %s' % str(bandset_x))
        if bandset_x is None:
            # create bandset
            _create_bandset(
                files, bandset_number, unit, root_directory, wavelengths
            )
        else:
            bands = bandset_x.bands
            if bands is None or bands.shape[0] == 0:
                try:
                    # create bandset
                    _create_bandset(
                        files, bandset_number, unit, root_directory,
                        wavelengths
                    )
                except Exception as err:
                    cfg.mx.msg_err_5()
                    cfg.logger.log.error(str(err))
            else:
                total = len(files)
                for i, file in enumerate(files):
                    dock_progress.update(100 * i / total)
                    QApplication.instance().processEvents()
                    if dock_progress.is_cancelled():
                        break
                    # all the bands of a file that is already composed
                    for raster_band in range(1, _file_band_count(file) + 1):
                        cfg.bandset_catalog.add_band_to_bandset(
                            path=file, bandset_number=bandset_number,
                            raster_band=raster_band,
                            root_directory=root_directory
                        )
        if dock_progress.is_cancelled():
            _loading_cancelled()
        else:
            auto_detect_satellite(bandset_number)
            suggest_satellite_by_band_count(bandset_number)
        # create table
        band_set_to_table(bandset_number)


# select all
def select_all_bands():
    if cfg.widget_dialog.ui.listWidget.count() > 0:
        if (cfg.widget_dialog.ui.listWidget.item(0).checkState()
                == cfg.util_qt.get_checked()):
            state = cfg.util_qt.get_unchecked()
        else:
            state = cfg.util_qt.get_checked()
        for index in range(cfg.widget_dialog.ui.listWidget.count()):
            if (cfg.widget_dialog.ui.listWidget.item(0).checkState()
                    == cfg.util_qt.get_checked()):
                cfg.widget_dialog.ui.listWidget.item(index).setCheckState(
                    cfg.util_qt.check_state_from_value(state)
                )
            else:
                cfg.widget_dialog.ui.listWidget.item(index).setCheckState(
                    cfg.util_qt.check_state_from_value(state)
                )
