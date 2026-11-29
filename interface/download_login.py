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
"""Download products: login data of the accounts.
"""



cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])

""" Login data: only the user name is remembered (never the password) """


# Earthdata user
def remember_user_earthdata():
    if cfg.dialog.ui.remember_user_checkBox_3.isChecked():
        cfg.qgis_registry[cfg.reg_earthdata_user] = (
            cfg.dialog.ui.user_earthdata_lineEdit.text())


# Earthdata user checkbox
def remember_user_earthdata_checkbox():
    if cfg.dialog.ui.remember_user_checkBox_3.isChecked():
        remember_user_earthdata()
    else:
        cfg.qgis_registry[cfg.reg_earthdata_user] = ''


# Copernicus data user
def remember_user_copernicus():
    if cfg.dialog.ui.remember_user_checkBox_5.isChecked():
        cfg.qgis_registry[cfg.reg_copernicus_user] = (
            cfg.dialog.ui.user_copernicus_lineEdit.text())


# Copernicus service data user checkbox
def remember_user_copernicus_checkbox():
    if cfg.dialog.ui.remember_user_checkBox_5.isChecked():
        remember_user_copernicus()
    else:
        cfg.qgis_registry[cfg.reg_copernicus_user] = ''
