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
"""Band set: satellite, wavelengths, units, date and root directory.
"""

import numpy
from qgis.PyQt.QtWidgets import QApplication

cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])
from qgis.core import Qgis
from ..core.language import tr
from . import satellite_detection as sat_detect
from .bandset_table import band_set_to_table


# add satellite list to combo
def add_satellite_to_combo(satellite_list):
    for i in satellite_list:
        cfg.dialog.ui.wavelength_sat_combo.addItem(i)
        cfg.dock_class_simpl_dlg.ui.wavelength_sat_combo.addItem(i)


# add unit list to combo
def add_unit_to_combo(unit_list):
    for i in unit_list:
        cfg.dialog.ui.unit_combo.addItem(i)


def satellite_wavelength():
    set_satellite_wavelength()


# set satellite wavelengths
def set_satellite_wavelength(satellite_name=None, bandset_number=None):
    if satellite_name is None:
        # chosen by the user in the menu: never overwritten by the detection
        sat_detect.manual = True
    cfg.logger.log.debug(
        'set_satellite_wavelength satellite_name: %s'
        % str(satellite_name)
    )
    if satellite_name is None:
        satellite_name = (
            cfg.dock_class_simpl_dlg.ui.wavelength_sat_combo.currentText()
        )
    if bandset_number is None:
        bandset_number = cfg.project_registry[cfg.reg_active_bandset_number]
    cfg.bandset_catalog.set_satellite_wavelength(
        satellite_name=satellite_name, bandset_number=bandset_number
    )
    # create table
    band_set_to_table(bandset_number)


# set satellite wavelengths
def set_satellite_wavelength_simplified():
    # chosen by the user in the menu: never overwritten by the detection
    sat_detect.manual = True
    satellite_name = (
        cfg.dock_class_simpl_dlg.ui.wavelength_sat_combo.currentText()
    )
    bandset_number = 1
    cfg.logger.log.debug(
        'set_satellite_wavelength satellite_name: %s' % str(satellite_name)
    )
    cfg.bandset_catalog.set_satellite_wavelength(
        satellite_name=satellite_name, bandset_number=bandset_number
    )
    # create table
    band_set_to_table(bandset_number)


# detect the satellite from the band file names (can be changed manually)
def auto_detect_satellite(bandset_number):
    try:
        if sat_detect.manual:
            return
        bandset_x = cfg.bandset_catalog.get_bandset_by_number(bandset_number)
        if bandset_x is None or bandset_x.get_band_count() == 0:
            return
        key = sat_detect.detect_satellite(bandset_x.get_absolute_paths())
        if key is None:
            return
        dock_combo = cfg.dock_class_simpl_dlg.ui.wavelength_sat_combo
        main_combo = cfg.dialog.ui.wavelength_sat_combo
        index = sat_detect.find_menu_item(dock_combo, key)
        if index < 0:
            return
        for combo in (dock_combo, main_combo):
            combo.blockSignals(True)
            combo.setCurrentIndex(index)
            combo.blockSignals(False)
        sat_detect.detected = True
        cfg.bandset_catalog.set_satellite_wavelength(
            satellite_name=dock_combo.itemText(index),
            bandset_number=bandset_number
        )
        cfg.iface.messageBar().pushMessage(
            'Raster Classification',
            tr('Satellite detected: %s. You can change it in the '
               'Wavelength menu.') % dock_combo.itemText(index).split(' [')[0],
            level=Qgis.MessageLevel.Info, duration=6
        )
    except Exception as err:
        cfg.logger.log.error('auto_detect_satellite: %s' % str(err))


def suggest_satellite_by_band_count(bandset_number):
    """ A file without the name of a satellite (stack of bands made by
    another software): the number of bands may tell the satellite. The user
    confirms; the answer is asked once for each number of bands. """
    try:
        if sat_detect.manual or sat_detect.detected:
            return
        dock_combo = cfg.dock_class_simpl_dlg.ui.wavelength_sat_combo
        if dock_combo.currentIndex() != 0:
            return
        bandset_x = cfg.bandset_catalog.get_bandset_by_number(bandset_number)
        count = bandset_x.get_band_count()
        key = sat_detect.suggest_by_band_count(count)
        if key is None or count in sat_detect.asked:
            return
        index = sat_detect.find_menu_item(dock_combo, key)
        if index < 0:
            return
        sat_detect.asked.add(count)
        name = dock_combo.itemText(index).split(' [')[0]
        answer = cfg.util_qt.question_box(
            tr('Satellite'),
            tr('The band set has %s bands and the files do not name a '
               'satellite. Use the wavelengths of %s? The bands must be in '
               'the order of the satellite.') % (count, name)
        )
        if not answer:
            return
        for combo in (dock_combo, cfg.dialog.ui.wavelength_sat_combo):
            combo.blockSignals(True)
            combo.setCurrentIndex(index)
            combo.blockSignals(False)
        sat_detect.detected = True
        cfg.bandset_catalog.set_satellite_wavelength(
            satellite_name=dock_combo.itemText(index),
            bandset_number=bandset_number
        )
    except Exception as err:
        cfg.logger.log.error('suggest_satellite_by_band_count: %s' % str(err))


def satellite_unit():
    set_band_unit()


# set band unit
def set_band_unit(unit_name=None, bandset_number=None):
    if bandset_number is None:
        bandset_number = cfg.project_registry[cfg.reg_active_bandset_number]
    bandset_x = cfg.bandset_catalog.get_bandset_by_number(bandset_number)
    bands = bandset_x.bands
    if unit_name is None:
        unit_name = cfg.dialog.ui.unit_combo.currentText()
    for band in bands:
        band['wavelength_unit'] = unit_name
    # create table
    band_set_to_table(bandset_number)


# set date
def set_bandset_date():
    bandset_number = cfg.project_registry[cfg.reg_active_bandset_number]
    q_date = cfg.dialog.ui.bandset_dateEdit.date()
    date = q_date.toPyDate().strftime('%Y-%m-%d')
    cfg.bandset_catalog.set_date(bandset_number=bandset_number, date=date)
    cfg.dialog.ui.bandset_date_lineEdit.setText(date)
    if bandset_number == cfg.project_registry[cfg.reg_training_bandset_number]:
        if cfg.scp_training is not None:
            cfg.scp_training.update_bandset()


# edit date
def edit_bandset_date():
    bandset_number = cfg.project_registry[cfg.reg_active_bandset_number]
    date = cfg.dialog.ui.bandset_date_lineEdit.text()
    if len(date) > 0:
        try:
            date = numpy.array(date, dtype='datetime64[D]')
        except Exception as err:
            cfg.log_exception(err)
            date = 'NaT'
    cfg.bandset_catalog.set_date(bandset_number=bandset_number, date=date)
    cfg.dialog.ui.bandset_date_lineEdit.blockSignals(True)
    cfg.dialog.ui.bandset_date_lineEdit.setText(str(date))
    cfg.dialog.ui.bandset_date_lineEdit.blockSignals(False)
    if bandset_number == cfg.project_registry[cfg.reg_training_bandset_number]:
        if cfg.scp_training is not None:
            cfg.scp_training.update_bandset()


# edit root directory
def edit_bandset_root():
    bandset_number = cfg.project_registry[cfg.reg_active_bandset_number]
    root = cfg.dialog.ui.root_dir_lineEdit.text()
    cfg.bandset_catalog.set_root_directory(
        bandset_number=bandset_number, root_directory=root
    )
    band_set_to_table(bandset_number)


# add file to band set action
# noinspection PyTypeChecker
def set_custom_wavelength_action():
    file = cfg.util_qt.get_open_file(
        None, QApplication.translate('semiautomaticclassificationplugin',
                                     'Select csv file'),
        '', 'TXT file (*.txt);;CSV file (*.csv)'
    )
    if len(file) > 0:
        with open(file, 'r') as f:
            text = f.read()
        if len(text) > 0:
            values = text.split(',')
            if len(values) == 1:
                values = text.split(';')
                if len(values) == 1:
                    values = text.split('\n')
                    if len(values) == 1:
                        return
            bandset_number = cfg.project_registry[
                cfg.reg_active_bandset_number
            ]
            cfg.bandset_catalog.set_wavelength(
                wavelength_list=values, unit=cfg.rs.configurations.wl_micro,
                bandset_number=bandset_number
            )
            # create table
            band_set_to_table(bandset_number)
