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


# restore of the saved settings when the panel starts

from qgis.PyQt.QtCore import QSize, QDate
from qgis.PyQt.QtWidgets import QApplication

from ..core import config as cfg
from ..core import custom_sources


def restore_general_options():
    """ Log, news, compression, ROI, SMTP and sound options. """
    # set log state
    cfg.dialog.ui.log_checkBox.setCheckState(
        cfg.util_qt.check_state_from_value(
            int(cfg.qgis_registry[cfg.reg_log_key])
        )
    )
    if cfg.rs is not None:
        if cfg.qgis_registry[cfg.reg_log_key] == 2:
            # debug
            cfg.rs.set(log_level=10)
            cfg.mx.msg_inf_3()
        else:
            # info
            cfg.rs.set(log_level=20)
    cfg.logger.log.debug(
        'logger: %s' % cfg.qgis_registry[cfg.reg_log_key]
    )
    # set download news state
    cfg.dialog.ui.download_news_checkBox.setCheckState(
        cfg.util_qt.check_state_from_value(
            int(cfg.qgis_registry[cfg.reg_download_news])
        )
    )
    # set raster compression
    cfg.dialog.ui.raster_compression_checkBox.setCheckState(
        cfg.util_qt.check_state_from_value(
            int(cfg.qgis_registry[cfg.reg_raster_compression])
        )
    )
    # set ROI transparency
    cfg.dialog.ui.transparency_Slider.setValue(
        int(cfg.qgis_registry[cfg.reg_roi_transparency])
    )
    # gdal path
    cfg.dialog.ui.gdal_path_lineEdit.setText(
        cfg.qgis_registry[cfg.reg_gdal_path]
    )
    # ROI color
    cfg.dialog.ui.change_color_Button.setStyleSheet(
        'background-color :' + cfg.qgis_registry[cfg.reg_roi_color]
    )
    cfg.dialog.ui.transparency_Label.setText(
        QApplication.translate(
            'semiautomaticclassificationplugin', 'Transparency '
        ) + str(cfg.qgis_registry[cfg.reg_roi_transparency]) + '%'
    )
    cfg.dialog.ui.transparency_Slider.setValue(
        cfg.qgis_registry[cfg.reg_roi_transparency]
    )
    # set SMTP checkbox state
    cfg.dialog.ui.smtp_checkBox.setCheckState(
        cfg.util_qt.check_state_from_value(
            int(cfg.qgis_registry[cfg.reg_smtp_check])
        )
    )
    if cfg.qgis_registry[cfg.reg_smtp_check] == 2:
        cfg.smtp_notification = True
    else:
        cfg.smtp_notification = False
    # set sound state
    cfg.dialog.ui.sound_checkBox.setCheckState(
        cfg.util_qt.check_state_from_value(
            int(cfg.qgis_registry[cfg.reg_sound])
        )
    )
    # raster variable name
    cfg.dialog.ui.variable_name_lineEdit.setText(
        cfg.qgis_registry[cfg.reg_raster_variable_name]
    )
    # group name
    cfg.dialog.ui.group_name_lineEdit.setText(
        cfg.qgis_registry[cfg.reg_group_name]
    )
    # hide tabs
    cfg.dialog.ui.SCP_tabs.setStyleSheet(
        'QTabBar::tab {padding: 0px; max-height: 0px;}'
    )


def restore_window_and_accounts():
    """ Window size, RAM, CPU, SMTP and download accounts, dates. """
    # set window size
    cfg.dialog.blockSignals(True)
    cfg.dialog.resize(
        int(cfg.qgis_registry[cfg.reg_window_size_w]),
        int(cfg.qgis_registry[cfg.reg_window_size_h])
    )
    cfg.dialog.blockSignals(False)
    cfg.dialog.ui.widget.setMinimumSize(QSize(50, 0))
    cfg.dialog.ui.widget.setMaximumSize(QSize(400, 16777215))
    cfg.dialog.ui.splitter.setSizes(
        cfg.qgis_registry[cfg.reg_splitter_sizes]
    )
    # set RAM value
    # a value above half of the memory of the computer is reduced
    cfg.qgis_registry[cfg.reg_ram_value] = cfg.utils.limit_ram(
        int(cfg.qgis_registry[cfg.reg_ram_value])
    )
    cfg.dialog.ui.RAM_spinBox.setValue(
        int(cfg.qgis_registry[cfg.reg_ram_value])
    )
    # set CPU value
    cfg.dialog.ui.CPU_spinBox.setValue(
        cfg.qgis_registry[cfg.reg_threads_value]
    )
    try:
        # set SMTP server
        cfg.dialog.ui.smtp_server_lineEdit.setText(
            cfg.qgis_registry[cfg.reg_smtp_server]
        )
        # set SMTP to emails
        cfg.dialog.ui.to_email_lineEdit.setText(
            cfg.qgis_registry[cfg.reg_smtp_emails]
        )
        # set SMTP user and password
        cfg.dialog.ui.smtp_user_lineEdit.setText(
            cfg.qgis_registry[cfg.reg_smtp_user]
        )
    except Exception as err:
        cfg.log_exception(err)
    cfg.smtp_user = cfg.qgis_registry[
        cfg.reg_smtp_user]
    cfg.smtp_recipients = cfg.qgis_registry[
        cfg.reg_smtp_emails]
    cfg.smtp_server = cfg.qgis_registry[
        cfg.reg_smtp_server]
    try:
        # set earthdata user and password
        cfg.dialog.ui.user_earthdata_lineEdit.setText(
            cfg.qgis_registry[cfg.reg_earthdata_user]
        )
    except Exception as err:
        cfg.log_exception(err)
    try:
        # set copernicus user and password
        cfg.dialog.ui.user_copernicus_lineEdit.setText(
            cfg.qgis_registry[cfg.reg_copernicus_user]
        )
    except Exception as err:
        cfg.log_exception(err)
    cfg.dialog.ui.dateEdit_to.setDate(QDate.currentDate())
    cfg.dialog.ui.dateEdit_from.setDate(
        QDate.currentDate().addDays(-365)
    )


def fill_download_sources():
    """ Satellite list of the download tab (also custom sources). """
    # add satellite list to combo
    try:
        for product in (
                cfg.rs.configurations.product_description.keys()):
            cfg.dialog.ui.landsat_satellite_combo.addItem(product)
    except Exception as err:
        cfg.log_exception(err)
        # backward compatibility remotior sensus < 0.2
        for product in cfg.rs.configurations.product_list:
            cfg.dialog.ui.landsat_satellite_combo.addItem(product)
    # sources added by the user
    try:
        for source in custom_sources.load():
            custom_sources.register(cfg.rs.configurations, source)
            cfg.dialog.ui.landsat_satellite_combo.addItem(
                source['name'])
    except Exception as err:
        cfg.log_exception(err)


def set_names():
    """ Spectral library combo and default names. """
    # add color list to combo
    cfg.usgs_spectral_lib.add_spectral_library_to_combo()
    # bandset virtual raster
    cfg.virtual_bandset_name = QApplication.translate(
        'semiautomaticclassificationplugin', 'Virtual Band Set '
    )
    cfg.bandset_tab_name = QApplication.translate(
        'semiautomaticclassificationplugin', 'Band set '
    )
    cfg.scp_layer_name = QApplication.translate(
        'semiautomaticclassificationplugin', 'SCP training layer'
    )
