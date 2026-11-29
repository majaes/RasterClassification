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
"""Band set: table of the bands (full interface)."""

import numpy
from qgis.PyQt.QtWidgets import (
    QWidget, QGridLayout, QFrame, QAbstractItemView, QTableWidget,
    QTableWidgetItem, QApplication, QHeaderView
)

cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])
from .bandset_common import bandset_uid


# add band set tab
# noinspection PyTypeChecker
def add_band_set_tab(position=None, create_bandset_in_catalog=True):
    cfg.logger.log.debug('add_band_set_tab position: %s' % str(position))
    position = _tab_position(position, create_bandset_in_catalog)
    if cfg.bandset_tabs.get(position):
        cfg.logger.log.debug('existing bandset tab')
        return
    cfg.bandset_tabs[position] = bandset_uid()
    table_w_var = cfg.bandset_tabs[position]
    cfg.dialog.ui.bandset_number_spinBox.setMaximum(position)
    band_set_tab, grid_layout = _create_tab_widget(position, table_w_var)
    table_w = _create_table_widget(band_set_tab, table_w_var)
    _set_table_headers(table_w)
    _set_table_sizing(table_w)
    grid_layout.addWidget(table_w, 0, 0, 1, 1)
    _connect_edited_cell(table_w)
    _insert_bandset_tab(band_set_tab, position, table_w)
    _update_bandset_list(position)


# position of the new tab (creates the bandset in the catalog if needed)
def _tab_position(position, create_bandset_in_catalog):
    if len(cfg.bandset_tabs) == 0:
        position = 1
    elif position is None or int(position) > (len(cfg.bandset_tabs)):
        position = len(cfg.bandset_tabs) + 1
        if create_bandset_in_catalog:
            # create bandset
            bandset = cfg.rs.bandset.create(catalog=cfg.bandset_catalog)
            cfg.bandset_catalog.add_bandset(
                bandset=bandset, bandset_number=position, insert=True
            )
    return position


# tab widget and its grid layout
def _create_tab_widget(position, table_w_var):
    # noinspection PyArgumentList
    band_set_tab = QWidget()
    band_set_tab.setObjectName(table_w_var)
    grid_layout = QGridLayout(band_set_tab)
    grid_layout.setObjectName('grid_layout' + str(position))
    return band_set_tab, grid_layout


# table widget of the tab
def _create_table_widget(band_set_tab, table_w_var):
    if not hasattr(cfg.dialog.ui, 'table_widgets'):
        cfg.dialog.ui.table_widgets = {}
    cfg.dialog.ui.table_widgets[table_w_var] = QTableWidget(band_set_tab)
    table_w = cfg.dialog.ui.table_widgets[table_w_var]
    table_w.setFrameShape(QFrame.Shape.WinPanel)
    table_w.setFrameShadow(QFrame.Shadow.Sunken)
    table_w.setAlternatingRowColors(True)
    table_w.setSelectionMode(QAbstractItemView.SelectionMode.MultiSelection)
    table_w.setSelectionBehavior(
        QAbstractItemView.SelectionBehavior.SelectRows)
    table_w.setColumnCount(7)
    table_w.setObjectName(table_w_var)
    table_w.setRowCount(0)
    return table_w


# header items and their texts
def _set_table_headers(table_w):
    table_w.setHorizontalHeaderItem(0, QTableWidgetItem())
    table_w.setHorizontalHeaderItem(1, QTableWidgetItem())
    table_w.setHorizontalHeaderItem(2, QTableWidgetItem())
    table_w.setHorizontalHeaderItem(3, QTableWidgetItem())
    table_w.setHorizontalHeaderItem(4, QTableWidgetItem())
    table_w.setHorizontalHeaderItem(5, QTableWidgetItem())
    table_w.setHorizontalHeaderItem(6, QTableWidgetItem())
    table_w.horizontalHeaderItem(0).setText(
        QApplication.translate('semiautomaticclassificationplugin',
                               'Band name')
    )
    table_w.horizontalHeaderItem(1).setText(
        QApplication.translate('semiautomaticclassificationplugin',
                               'Center wavelength')
    )
    table_w.horizontalHeaderItem(2).setText(
        QApplication.translate('semiautomaticclassificationplugin',
                               'Multiplicative Factor')
    )
    table_w.horizontalHeaderItem(3).setText(
        QApplication.translate('semiautomaticclassificationplugin',
                               'Additive Factor')
    )
    table_w.horizontalHeaderItem(4).setText(
        QApplication.translate('semiautomaticclassificationplugin',
                               'Wavelength unit')
    )
    table_w.horizontalHeaderItem(5).setText(
        QApplication.translate('semiautomaticclassificationplugin', 'Path')
    )
    table_w.horizontalHeaderItem(6).setText(
        QApplication.translate('semiautomaticclassificationplugin', 'Date')
    )


# row height, hidden wavelengths, resize modes
def _set_table_sizing(table_w):
    table_w.verticalHeader().setDefaultSectionSize(24)
    # no wavelengths until a satellite is known
    table_w.setColumnHidden(1, True)
    # the name column takes the free width, the wavelength column stays
    # visible beside it (no horizontal scrolling)
    header = table_w.horizontalHeader()
    header.setStretchLastSection(False)
    header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
    header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)


# connect to edited cell
def _connect_edited_cell(table_w):
    try:
        table_w.cellChanged.disconnect()
    except Exception as err:
        cfg.log_exception(err)
    table_w.cellChanged.connect(edited_bandset)


# insert the tab in the tab widget, column widths, hidden tab bar
def _insert_bandset_tab(band_set_tab, position, table_w):
    if cfg.dialog.ui.Band_set_tabWidget.count() == int(position):
        cfg.dialog.ui.Band_set_tabWidget.removeTab(int(position) - 1)
    cfg.dialog.ui.Band_set_tabWidget.insertTab(
        int(position) - 1, band_set_tab,
        '%s %s' % (cfg.bandset_tab_name, str(position))
    )
    cfg.util_qt.set_column_width_list(
        table_w, [[0, 350], [1, 150], [2, 150], [3, 150], [4, 150], [5, 150]]
    )
    # hide tabs
    cfg.dialog.ui.Band_set_tabWidget.setStyleSheet(
        'QTabBar::tab {padding: 0px; max-height: 0px;}'
    )


# band sets table row, current bandset, registry count
def _update_bandset_list(position):
    cfg.dialog.ui.bandset_tableWidget.setRowCount(position)
    cfg.util_qt.add_table_item(
        cfg.dialog.ui.bandset_tableWidget, '', int(position) - 1, 0
    )
    # change spinbox value (tabs are connected)
    cfg.dialog.ui.bandset_number_spinBox.setValue(position)
    cfg.project_registry[cfg.reg_bandset_count] = (
        cfg.bandset_catalog.get_bandset_count())
    cfg.logger.log.debug(
        'bandset_count: %s; table count: %s; current index: %s'
        % (str(cfg.project_registry[cfg.reg_bandset_count]),
           str(cfg.dialog.ui.Band_set_tabWidget.count()),
           str(cfg.dialog.ui.Band_set_tabWidget.currentIndex())
           )
    )


# add band set tab
# band set edited
def edited_bandset(row, column):
    bandset_number = cfg.project_registry[cfg.reg_active_bandset_number]
    table_w = cfg.dialog.ui.table_widgets[cfg.bandset_tabs[bandset_number]]
    cfg.logger.log.debug('edited_bandset column: %s' % str(column))
    if column == 0:
        _edited_name(table_w, row, column, bandset_number)
    elif column == 1:
        _edited_wavelength(table_w, row, column, bandset_number)
    elif column == 2:
        _edited_multiplicative_factor(table_w, row, column, bandset_number)
    elif column == 3:
        _edited_additive_factor(table_w, row, column, bandset_number)
    elif column == 4:
        _edited_wavelength_unit(table_w, row, column, bandset_number)
    elif column == 5:
        _edited_path(table_w, row, column, bandset_number)
    elif column == 6:
        _edited_date(table_w, row, column, bandset_number)


# band name edited
def _edited_name(table_w, row, column, bandset_number):
    band_names = cfg.bandset_catalog.get_bandset(
        bandset_number, attribute='name'
    )
    table_w.blockSignals(True)
    cfg.util_qt.set_table_item(table_w, row, column, str(band_names[row]))
    table_w.blockSignals(False)


# band wavelength edited
def _edited_wavelength(table_w, row, column, bandset_number):
    try:
        value = float(table_w.item(row, column).text())
        bandset_x = cfg.bandset_catalog.get_bandset_by_number(
            bandset_number
        )
        bands = bandset_x.bands
        bands['wavelength'][bands['band_number'] == row + 1] = value
        bandset_x.sort_bands_by_wavelength()
        # create table
        band_set_to_table(bandset_number)
    except Exception as err:
        cfg.log_exception(err)
        band_wavelength = cfg.bandset_catalog.get_bandset(
            bandset_number, attribute='wavelength'
        )
        value = band_wavelength[row]
        table_w.blockSignals(True)
        cfg.util_qt.set_table_item(table_w, row, column, str(value))
        table_w.blockSignals(False)


# band multiplicative factor edited
def _edited_multiplicative_factor(table_w, row, column, bandset_number):
    try:
        value = float(table_w.item(row, column).text())
        bandset_x = cfg.bandset_catalog.get_bandset_by_number(
            bandset_number
        )
        bands = bandset_x.bands
        bands['multiplicative_factor'][
            bands['band_number'] == row + 1] = value
        if (bandset_number
                == cfg.project_registry[cfg.reg_training_bandset_number]):
            if cfg.scp_training is not None:
                cfg.scp_training.update_bandset()
    except Exception as err:
        cfg.log_exception(err)
        band_value = cfg.bandset_catalog.get_bandset(
            bandset_number, attribute='multiplicative_factor'
        )
        value = band_value[row]
        table_w.blockSignals(True)
        cfg.util_qt.set_table_item(table_w, row, column, str(value))
        table_w.blockSignals(False)


# band additive factor edited
def _edited_additive_factor(table_w, row, column, bandset_number):
    try:
        value = float(table_w.item(row, column).text())
        bandset_x = cfg.bandset_catalog.get_bandset_by_number(
            bandset_number
        )
        bands = bandset_x.bands
        bands['additive_factor'][bands['band_number'] == row + 1] = value
        if (bandset_number
                == cfg.project_registry[cfg.reg_training_bandset_number]):
            if cfg.scp_training is not None:
                cfg.scp_training.update_bandset()
    except Exception as err:
        cfg.log_exception(err)
        band_value = cfg.bandset_catalog.get_bandset(
            bandset_number, attribute='additive_factor'
        )
        value = band_value[row]
        table_w.blockSignals(True)
        cfg.util_qt.set_table_item(table_w, row, column, str(value))
        table_w.blockSignals(False)


# wavelength unit edited
def _edited_wavelength_unit(table_w, row, column, bandset_number):
    band_value = cfg.bandset_catalog.get_bandset(
        bandset_number, attribute='wavelength_unit'
    )
    table_w.blockSignals(True)
    cfg.util_qt.set_table_item(table_w, row, column, str(band_value[row]))
    table_w.blockSignals(False)


# band path edited
def _edited_path(table_w, row, column, bandset_number):
    path = table_w.item(row, column).text()
    if len(path) > 0:
        bandset_x = cfg.bandset_catalog.get_bandset_by_number(
            bandset_number
        )
        bands = bandset_x.bands
        bands['path'][bands['band_number'] == row + 1] = path
        if (bandset_number
                == cfg.project_registry[cfg.reg_training_bandset_number]):
            if cfg.scp_training is not None:
                cfg.scp_training.update_bandset()
    else:
        band_value = cfg.bandset_catalog.get_bandset(
            bandset_number, attribute='path'
        )
        value = band_value[row]
        table_w.blockSignals(True)
        cfg.util_qt.set_table_item(table_w, row, column, str(value))
        table_w.blockSignals(False)


# band date edited
def _edited_date(table_w, row, column, bandset_number):
    try:
        value = table_w.item(row, column).text()
        if len(value) > 0:
            numpy.array(value, dtype='datetime64[D]')
            bandset_x = cfg.bandset_catalog.get_bandset_by_number(
                bandset_number
            )
            bands = bandset_x.bands
            bands['date'][bands['band_number'] == row + 1] = value
            if (bandset_number ==
                    cfg.project_registry[cfg.reg_training_bandset_number]):
                if cfg.scp_training is not None:
                    cfg.scp_training.update_bandset()
        band_value = cfg.bandset_catalog.get_bandset(
            bandset_number, attribute='date'
        )
        value = band_value[row]
        if value is None:
            value = 'NaT'
        table_w.blockSignals(True)
        cfg.util_qt.set_table_item(table_w, row, column, str(value))
        table_w.blockSignals(False)
    except Exception as err:
        cfg.log_exception(err)
        band_value = cfg.bandset_catalog.get_bandset(
            bandset_number, attribute='date'
        )
        value = band_value[row]
        if value is None:
            value = 'NaT'
        table_w.blockSignals(True)
        cfg.util_qt.set_table_item(table_w, row, column, str(value))
        table_w.blockSignals(False)


# band set to table
def band_set_to_table(bandset_number):
    cfg.logger.log.debug(
        'band_set_to_table bandset_number: %s' % str(bandset_number)
    )
    bandset_x = cfg.bandset_catalog.get_bandset_by_number(bandset_number)
    # add table without adding bandset in catalog
    if bandset_number not in cfg.bandset_tabs:
        add_band_set_tab(
            position=bandset_number, create_bandset_in_catalog=False
        )
    table_w = cfg.dialog.ui.table_widgets[cfg.bandset_tabs[bandset_number]]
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
                table_w, str(band['multiplicative_factor']), c, 2
            )
            cfg.util_qt.add_table_item(
                table_w, str(band['additive_factor']), c, 3
            )
            cfg.util_qt.add_table_item(
                table_w, str(band['wavelength_unit']), c, 4
            )
            cfg.util_qt.add_table_item(table_w, str(band['path']), c, 5)
            cfg.util_qt.add_table_item(table_w, str(band['date']), c, 6)
        table_w.blockSignals(False)
        # band sets table
        cfg.dialog.ui.bandset_tableWidget.blockSignals(True)
        names = str(bandset_x.get_band_attributes('name')).replace(
            "'", ''
        ).replace('[', '').replace(']', '')
        if names == 'None':
            names = ''
        cfg.util_qt.add_table_item(
            cfg.dialog.ui.bandset_tableWidget, str(names),
            int(bandset_number) - 1, 0
        )
        cfg.dialog.ui.bandset_tableWidget.blockSignals(False)
        if bandset_number == (
                cfg.dialog.ui.Band_set_tabWidget.currentIndex() + 1):
            # set date
            date = cfg.bandset_catalog.get_date(bandset_number)
            if len(date) > 0:
                try:
                    numpy.array(date, dtype='datetime64[D]')
                except Exception as err:
                    cfg.log_exception(err)
                    date = 'NaT'
            cfg.dialog.ui.bandset_date_lineEdit.blockSignals(True)
            cfg.dialog.ui.bandset_date_lineEdit.setText(date)
            cfg.dialog.ui.bandset_date_lineEdit.blockSignals(False)
            # set root directory
            root = cfg.bandset_catalog.get_root_directory(bandset_number)
            if root is None or root == 'None':
                root = ''
            cfg.dialog.ui.root_dir_lineEdit.blockSignals(True)
            cfg.dialog.ui.root_dir_lineEdit.setText(root)
            cfg.dialog.ui.root_dir_lineEdit.blockSignals(False)
    else:
        table_w.blockSignals(True)
        cfg.util_qt.clear_table(table_w)
        table_w.setColumnHidden(1, True)
        table_w.blockSignals(False)
        # band sets table
        cfg.dialog.ui.bandset_tableWidget.blockSignals(True)
        cfg.util_qt.add_table_item(
            cfg.dialog.ui.bandset_tableWidget, '', int(bandset_number) - 1, 0
        )
        cfg.dialog.ui.bandset_tableWidget.blockSignals(False)
        if bandset_number == (
                cfg.dialog.ui.Band_set_tabWidget.currentIndex() + 1):
            # set date
            date = 'NaT'
            cfg.dialog.ui.bandset_date_lineEdit.blockSignals(True)
            cfg.dialog.ui.bandset_date_lineEdit.setText(date)
            cfg.dialog.ui.bandset_date_lineEdit.blockSignals(False)
            # set root directory
            root = ''
            cfg.dialog.ui.root_dir_lineEdit.blockSignals(True)
            cfg.dialog.ui.root_dir_lineEdit.setText(root)
            cfg.dialog.ui.root_dir_lineEdit.blockSignals(False)
    if bandset_number == cfg.project_registry[cfg.reg_training_bandset_number]:
        if cfg.scp_training is not None:
            cfg.scp_training.update_bandset()
    # remove the old composite first, then (simplified interface) display
    # the new one: the reverse order removed the freshly created layer
    cfg.utils.remove_rgb_color_composite(bandset_number)
    if cfg.simplified and bandset_number == 1:
        cfg.bst.band_set_to_table_simplified()
