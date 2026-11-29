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
"""Classification: options of the tab (radio buttons, classifier file, pretrained models)."""

from qgis.PyQt.QtGui import QIcon, QPixmap
from qgis.PyQt.QtWidgets import QApplication
from .classification_common import reset_preview

cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])


# set variable for macroclass classification
def macroclass_radio():
    if cfg.dialog.ui.macroclass_radioButton.isChecked() is True:
        cfg.dialog.ui.class_radioButton.blockSignals(True)
        cfg.dialog.ui.class_radioButton.setChecked(0)
        cfg.dialog.ui.class_radioButton.blockSignals(False)
    else:
        cfg.dialog.ui.macroclass_radioButton.blockSignals(True)
        cfg.dialog.ui.macroclass_radioButton.setChecked(1)
        cfg.dialog.ui.macroclass_radioButton.blockSignals(False)
    reset_preview()


# set variable for class classification
def class_radio():
    if cfg.dialog.ui.class_radioButton.isChecked() is True:
        cfg.dialog.ui.macroclass_radioButton.blockSignals(True)
        cfg.dialog.ui.macroclass_radioButton.setChecked(0)
        cfg.dialog.ui.macroclass_radioButton.blockSignals(False)
    else:
        cfg.dialog.ui.class_radioButton.blockSignals(True)
        cfg.dialog.ui.class_radioButton.setChecked(1)
        cfg.dialog.ui.class_radioButton.blockSignals(False)
    reset_preview()


# set variable for scaling
def z_scaling_radio():
    if cfg.dialog.ui.z_score_radioButton.isChecked() is True:
        cfg.dialog.ui.linear_scaling_radioButton.blockSignals(True)
        cfg.dialog.ui.linear_scaling_radioButton.setChecked(0)
        cfg.dialog.ui.linear_scaling_radioButton.blockSignals(False)
    else:
        cfg.dialog.ui.z_score_radioButton.blockSignals(True)
        cfg.dialog.ui.z_score_radioButton.setChecked(1)
        cfg.dialog.ui.z_score_radioButton.blockSignals(False)
    reset_preview()


# set variable for scaling
def linear_scaling_radio():
    if cfg.dialog.ui.linear_scaling_radioButton.isChecked() is True:
        cfg.dialog.ui.z_score_radioButton.blockSignals(True)
        cfg.dialog.ui.z_score_radioButton.setChecked(0)
        cfg.dialog.ui.z_score_radioButton.blockSignals(False)

    else:
        cfg.dialog.ui.linear_scaling_radioButton.blockSignals(True)
        cfg.dialog.ui.linear_scaling_radioButton.setChecked(1)
        cfg.dialog.ui.linear_scaling_radioButton.blockSignals(False)
    reset_preview()


# changed tab
def changed_tab(index):
    icon = QIcon()
    icon.addPixmap(
        QPixmap(
            ':/plugins/raster_classification/icons/'
            'raster_classification_options.svg'
        ), QIcon.Mode.Normal, QIcon.State.Off
    )
    count = cfg.dialog.ui.toolBox_classification.count()
    for position in range(0, count):
        cfg.dialog.ui.toolBox_classification.setItemIcon(position, QIcon())
    cfg.dialog.ui.toolBox_classification.setItemIcon(index, icon)
    reset_preview()

# load classifier
# noinspection PyTypeChecker
def open_classifier():
    file = cfg.util_qt.get_open_file(
        None, QApplication.translate('semiautomaticclassificationplugin',
                                     'Select a classifier file'), '',
        'Classifier (*%s)' % cfg.rs.configurations.rsmo_suffix
    )
    if len(file) > 0:
        cfg.dialog.ui.label_classifier.setText(file)
        temp_dir = cfg.rs.configurations.temp.create_temporary_directory()
        file_list = cfg.rs.files_directories.unzip_file(file, temp_dir)
        # open classification framework
        for f in file_list:
            f_name = cfg.rs.files_directories.file_name(f)
            if f_name == cfg.rs.configurations.classification_framework:
                with open(f, 'r') as f_file:
                    classification_framework = f_file.read()
                lines = classification_framework.split(
                    cfg.rs.configurations.new_line
                )
                for line in lines:
                    variable = line.split('=')
                    if (variable[0] ==
                            cfg.rs.configurations.algorithm_name_framework):
                        algorithm_name = variable[1]
                        cfg.dialog.ui.name_classifier.setText(algorithm_name)
                        break
            break
    else:
        cfg.dialog.ui.label_classifier.setText('')
        cfg.dialog.ui.name_classifier.setText('')

# pretrained model info
def pretrained_model_info():
    pretrained_model = cfg.dialog.ui.pretrained_model_combo.currentText()
    text = cfg.rs.configurations.pretrained_model_dict[pretrained_model]
    cfg.dialog.ui.pretrained_textBrowser.clear()
    cfg.dialog.ui.pretrained_textBrowser.setText(text)


# pretrained model info
def pretrained_model_info_2():
    pretrained_model = cfg.dialog.ui.pretrained_model_combo_2.currentText()
    text = cfg.rs.configurations.pretrained_model_dict[pretrained_model]
    cfg.dialog.ui.pretrained_textBrowser_2.clear()
    cfg.dialog.ui.pretrained_textBrowser_2.setText(text)

# pretrained segmentation model info
def pretrained_model_info_3():
    pretrained_model = cfg.dialog.ui.pretrained_model_combo_3.currentText()
    text = cfg.rs.configurations.segmentation_model_dict[pretrained_model]
    cfg.dialog.ui.pretrained_textBrowser_3.clear()
    cfg.dialog.ui.pretrained_textBrowser_3.setText(text)


# pretrained model info
def add_pretrained_model_info_to_combo(info_dict):
    for i in info_dict:
        cfg.dialog.ui.pretrained_model_combo.addItem(i)
        cfg.dialog.ui.pretrained_model_combo_2.addItem(i)

# pretrained segmentation model info
def add_pretrained_segmentation_info_to_combo(info_dict):
    for i in info_dict:
        cfg.dialog.ui.pretrained_model_combo_3.addItem(i)


# order Sentinel-2 bands in bandset
def order_bandset_pretrained_sentinel_2(bandset):
    # order bands in band set
    # B04, B03, B02, B05, B06, B07, B08, B11, B12
    wl_list = [
        cfg.rs.configurations.satellites[
            cfg.rs.configurations.satSentinel2][0][3],
        cfg.rs.configurations.satellites[
            cfg.rs.configurations.satSentinel2][0][2],
        cfg.rs.configurations.satellites[
            cfg.rs.configurations.satSentinel2][0][1],
        cfg.rs.configurations.satellites[
            cfg.rs.configurations.satSentinel2][0][4],
        cfg.rs.configurations.satellites[
            cfg.rs.configurations.satSentinel2][0][5],
        cfg.rs.configurations.satellites[
            cfg.rs.configurations.satSentinel2][0][6],
        cfg.rs.configurations.satellites[
            cfg.rs.configurations.satSentinel2][0][7],
        cfg.rs.configurations.satellites[
            cfg.rs.configurations.satSentinel2][0][11],
        cfg.rs.configurations.satellites[
            cfg.rs.configurations.satSentinel2][0][12],
    ]
    s2_bands = bandset.get_absolute_paths()
    s2_band_list = []
    for wl in wl_list:
        band = bandset.get_band_by_wavelength(wavelength=wl,
                                                output_as_number=True)
        s2_band_list.append(s2_bands[band - 1])
    bandset_catalog_s2 = cfg.rs.bandset_catalog()
    bandset_catalog_s2.create_bandset(paths=s2_band_list, bandset_number=2)
    return bandset_catalog_s2.get(2)

# order Sentinel-2 bands in bandset
def order_bandset_pretrained_sentinel_2_rgb8(bandset):
    # order bands in band set
    # B04, B03, B02, B08
    wl_list = [
        cfg.rs.configurations.satellites[
            cfg.rs.configurations.satSentinel2][0][3],
        cfg.rs.configurations.satellites[
            cfg.rs.configurations.satSentinel2][0][2],
        cfg.rs.configurations.satellites[
            cfg.rs.configurations.satSentinel2][0][1],
        cfg.rs.configurations.satellites[
            cfg.rs.configurations.satSentinel2][0][7],
    ]
    s2_bands = bandset.get_absolute_paths()
    s2_band_list = []
    for wl in wl_list:
        band = bandset.get_band_by_wavelength(wavelength=wl,
                                                output_as_number=True)
        s2_band_list.append(s2_bands[band - 1])
    bandset_catalog_s2 = cfg.rs.bandset_catalog()
    bandset_catalog_s2.create_bandset(paths=s2_band_list, bandset_number=2)
    return bandset_catalog_s2.get(2)

# order Sentinel-2 bands in bandset
def order_bandset_pretrained_sentinel_2_rgb(bandset):
    # order bands in band set
    # B04, B03, B02
    wl_list = [
        cfg.rs.configurations.satellites[
            cfg.rs.configurations.satSentinel2][0][3],
        cfg.rs.configurations.satellites[
            cfg.rs.configurations.satSentinel2][0][2],
        cfg.rs.configurations.satellites[
            cfg.rs.configurations.satSentinel2][0][1],
    ]
    s2_bands = bandset.get_absolute_paths()
    s2_band_list = []
    for wl in wl_list:
        band = bandset.get_band_by_wavelength(wavelength=wl,
                                                output_as_number=True)
        s2_band_list.append(s2_bands[band - 1])
    bandset_catalog_s2 = cfg.rs.bandset_catalog()
    bandset_catalog_s2.create_bandset(paths=s2_band_list, bandset_number=2)
    return bandset_catalog_s2.get(2)


# order Landsat 8/9 bands in bandset
def order_bandset_pretrained_landsat89(bandset):
    # order bands in band set
    # B01, B02, B03, B04, B05, B06, B07, B08, B09, B10, B11
    wl_list = [
        cfg.rs.configurations.satellites[
            cfg.rs.configurations.satLandsat89][0][0],
        cfg.rs.configurations.satellites[
            cfg.rs.configurations.satLandsat89][0][1],
        cfg.rs.configurations.satellites[
            cfg.rs.configurations.satLandsat89][0][2],
        cfg.rs.configurations.satellites[
            cfg.rs.configurations.satLandsat89][0][4],
        cfg.rs.configurations.satellites[
            cfg.rs.configurations.satLandsat89][0][5],
        cfg.rs.configurations.satellites[
            cfg.rs.configurations.satLandsat89][0][7],
        cfg.rs.configurations.satellites[
            cfg.rs.configurations.satLandsat89][0][8],
        cfg.rs.configurations.satellites[
            cfg.rs.configurations.satLandsat89][0][3],
        cfg.rs.configurations.satellites[
            cfg.rs.configurations.satLandsat89][0][6],
        cfg.rs.configurations.satellites[
            cfg.rs.configurations.satLandsat89][0][9],
        cfg.rs.configurations.satellites[
            cfg.rs.configurations.satLandsat89][0][10],
    ]
    s2_bands = bandset.get_absolute_paths()
    s2_band_list = []
    for wl in wl_list:
        band = bandset.get_band_by_wavelength(wavelength=wl,
                                                output_as_number=True)
        s2_band_list.append(s2_bands[band - 1])
    bandset_catalog_s2 = cfg.rs.bandset_catalog()
    bandset_catalog_s2.create_bandset(paths=s2_band_list, bandset_number=2)
    return bandset_catalog_s2.get(2)
