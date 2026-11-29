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
"""Band set: table of the bands (simplified interface)."""

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (
    QFrame, QAbstractItemView, QTableWidget, QTableWidgetItem, QApplication
)

cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])
from .bandset_table_full import edited_bandset


# add band set tab
# noinspection PyTypeChecker
def add_band_set_tab_simplified():
    # noinspection PyArgumentList
    band_set_tab = cfg.dock_class_simpl_dlg.ui.frame_bandset
    grid_layout = cfg.dock_class_simpl_dlg.ui.grid_bandset
    cfg.dock_class_simpl_dlg.ui.tableWidget = QTableWidget(band_set_tab)
    table_w = cfg.dock_class_simpl_dlg.ui.tableWidget
    table_w.setFrameShape(QFrame.Shape.WinPanel)
    table_w.setFrameShadow(QFrame.Shadow.Sunken)
    table_w.setAlternatingRowColors(True)
    table_w.setSelectionMode(QAbstractItemView.SelectionMode.MultiSelection)
    table_w.setSelectionBehavior(
        QAbstractItemView.SelectionBehavior.SelectRows)
    table_w.setColumnCount(3)
    table_w.setObjectName('band_set_simpl_tab_widget')
    table_w.setRowCount(0)
    table_w.setHorizontalHeaderItem(0, QTableWidgetItem())
    table_w.setHorizontalHeaderItem(1, QTableWidgetItem())
    table_w.setHorizontalHeaderItem(2, QTableWidgetItem())
    table_w.horizontalHeaderItem(0).setText(
        QApplication.translate('semiautomaticclassificationplugin',
                               'Band name')
    )
    table_w.horizontalHeaderItem(1).setText(
        QApplication.translate('semiautomaticclassificationplugin',
                               'Center wavelength')
    )
    table_w.horizontalHeaderItem(2).setText(
        QApplication.translate('RasterClassification', 'File path'))
    table_w.verticalHeader().setDefaultSectionSize(24)
    # the long names and paths are cut in the middle: both ends stay visible
    table_w.setTextElideMode(Qt.TextElideMode.ElideMiddle)
    table_w.horizontalHeader().setStretchLastSection(True)
    grid_layout.addWidget(table_w, 0, 0, 1, 1)
    # connect to edited cell
    try:
        table_w.cellChanged.disconnect()
    except Exception as err:
        cfg.log_exception(err)
    table_w.cellChanged.connect(edited_bandset)
    cfg.util_qt.set_column_width_list(
        table_w, [[0, 140], [1, 150]]
    )
    cfg.logger.log.debug('add bandset simplified')


# header of the table of the bands in the language of the plugin
def retranslate_table():
    table_w = cfg.dock_class_simpl_dlg.ui.tableWidget
    table_w.horizontalHeaderItem(0).setText(
        QApplication.translate('RasterClassification', 'Band name'))
    table_w.horizontalHeaderItem(1).setText(
        QApplication.translate('RasterClassification', 'Center wavelength'))
    table_w.horizontalHeaderItem(2).setText(
        QApplication.translate('RasterClassification', 'File path'))


# band set to table simplified
def band_set_to_table_simplified():
    cfg.logger.log.debug('band_set_to_table_simplified')
    bandset_number = 1
    cfg.project_registry[cfg.reg_active_bandset_number] = bandset_number
    bandset_x = cfg.bandset_catalog.get_bandset_by_number(bandset_number)
    # add table without adding bandset in catalog
    if bandset_number not in cfg.bandset_tabs:
        add_band_set_tab_simplified()
    table_w = cfg.dock_class_simpl_dlg.ui.tableWidget
    bands = bandset_x.bands
    cfg.logger.log.debug('band_count: %s' % str(bandset_x.get_band_count()))
    if bands is not None:
        bands.sort(order='band_number')
        # create table
        table_w.blockSignals(True)
        cfg.util_qt.clear_table(table_w)
        table_w.setRowCount(bandset_x.get_band_count())
        for band in bands:
            # table rows
            c = band['band_number'] - 1
            cfg.logger.log.debug('band name: %s' % str(band['name']))
            cfg.util_qt.add_table_item(table_w, str(band['name']), c, 0)
            cfg.util_qt.add_table_item(table_w, str(band['wavelength']), c, 1)
            cfg.util_qt.add_table_item(
                table_w, str(band['path']), c, 2, enabled=False,
                tooltip=str(band['path']))
        # the wavelength column is shown only when the wavelengths are known
        # (satellite detected or chosen); with "Band order" the values are
        # just the band numbers
        real = False
        for band in bands:
            try:
                if (float(band['wavelength']) != float(band['band_number'])
                        and float(band['wavelength']) > 0):
                    real = True
            except (TypeError, ValueError):
                pass
        table_w.setColumnHidden(1, not real)
        table_w.blockSignals(False)
        # add virtual raster
        cfg.composition_presets.apply_default()
    else:
        table_w.blockSignals(True)
        cfg.util_qt.clear_table(table_w)
        table_w.blockSignals(False)
