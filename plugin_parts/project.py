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


# project signals: saving, new project and reading, reset of the plugin

from os import path

from qgis.PyQt.QtWidgets import QApplication
from qgis.core import QgsProject

from ..core import config as cfg


# save tables when saving project
# noinspection PyArgumentList
def project_saved():
    cfg.logger.log.debug('project_saved')
    cfg.project_registry[
        cfg.reg_bandset_count] = cfg.bandset_catalog.get_bandset_count()

    # download table
    cfg.download_products.save_download_table()
    for r in cfg.project_registry:
        cfg.util_qgis.write_project_variable(r, cfg.project_registry[r])
    # save bandset table
    for bandset_number in range(
            1, cfg.project_registry[cfg.reg_bandset_count] + 1
    ):
        xml = cfg.bandset_catalog.export_bandset_as_xml(
            bandset_number=bandset_number
        )
        xml = str(xml).replace('\n', '')
        cfg.util_qgis.write_project_variable(
            '%s%s' % (cfg.reg_bandset, bandset_number), xml
        )



# get deleted dialog
def dialog_deleted():
    cfg.dialog = None


# reset all variables and interface
def reset_scp():
    cfg.logger.log.debug('reset_scp')
    if cfg.dialog is None:
        # imported here: see create_dialogs
        from ..ui.raster_classification_dialog import (
            RasterClassificationDialog
        )
        cfg.dialog = RasterClassificationDialog()
        cfg.dialog.destroyed.connect(dialog_deleted)
    cfg.ui_utils.set_interface(False)
    # clear band set
    t = cfg.dialog.ui.Band_set_tabWidget.count()
    for index in reversed(list(range(0, t))):
        cfg.bst.delete_bandset_tab(index)
    cfg.bandset_catalog = cfg.rs.bandset_catalog()
    # noinspection PyTypeChecker
    cfg.dock_class_simpl_dlg.ui.label_48.setText(
        QApplication.translate('semiautomaticclassificationplugin',
                               ' ROI & Signature list')
    )
    cfg.rgb_combo = cfg.dock_class_simpl_dlg.ui.rgb_combo
    cfg.utils.refresh_vector_layer()
    # reset tabs
    count = cfg.dialog.ui.Band_set_tabWidget.count()
    for i in list(reversed(range(0, count))):
        cfg.bst.delete_bandset_tab(i)
    cfg.bst.add_band_set_tab()
    cfg.bst.add_band_set_tab_simplified()
    cfg.dialog.ui.Band_set_tabWidget.blockSignals(True)
    cfg.project_path = QgsProject.instance().fileName()
    cfg.last_saved_dir = path.dirname(cfg.project_path)
    cfg.util_qt.clear_table(
        cfg.spectral_plot_dlg.ui.signature_list_plot_tableWidget
    )
    cfg.util_qt.clear_table(cfg.dialog.ui.signature_threshold_tableWidget)
    cfg.util_qt.clear_table(cfg.dialog.ui.download_images_tableWidget)
    cfg.scp_dock.TrainingVectorLayer(signature_catalog=False, output_path=None)
    # read variables
    cfg.bandset_tabs = {}
    cfg.project_registry = cfg.project_registry_default.copy()
    cfg.utils.read_project_variables()
    cfg.ui_utils.set_interface(True)
    # hide tabs
    cfg.dialog.ui.SCP_tabs.setStyleSheet(
        'QTabBar::tab {padding: 0px; max-height: 0px;}'
    )
