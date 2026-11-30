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


# parts of RasterClassification.initGui: panel, combos, tables and fields

import qgis.utils as qgis_utils
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import (
    QApplication, QHeaderView, QLineEdit, QComboBox
)
from qgis.core import Qgis

from ..__init__ import version as semiautomatic_class_version
from ..core import config as cfg


def add_panel_to_qgis():
    """ Dock widget, menu entry and toolbar button of the panel. """
    try:
        # the dock opens docked on the right side of the QGIS window
        dock_widget = cfg.dock_class_simpl_dlg
        cfg.iface.addDockWidget(
            Qt.DockWidgetArea.RightDockWidgetArea, dock_widget
        )
        dock_widget.setFloating(False)
        # menu entry and toolbar button to show or hide the panel:
        # the panel can be opened again after it was closed
        show_action = dock_widget.toggleViewAction()
        show_action.setIcon(
            QIcon('%s/raster_classification.png' % cfg.plugin_dir)
        )
        show_action.setText('Raster Classification')
        show_action.setToolTip(
            'Show or hide the Raster Classification panel'
        )
        # directly in the Extensions menu (addPluginToMenu would create a
        # sub menu with a single entry)
        cfg.iface.pluginMenu().addAction(show_action)
        cfg.iface.addToolBarIcon(show_action)
        cfg.show_action = show_action
    except Exception as err:
        cfg.log_exception(err)
        qgis_utils.iface.messageBar().pushMessage(
            'Raster Classification',
            QApplication.translate(
                'semiautomaticclassificationplugin',
                'Please restart QGIS for installing the '
                'Raster Classification'
            ),
            level=Qgis.Info
        )


def fill_combos(remotior_sensus):
    """ Combos of the band set and classification, version labels. """
    cfg.bst.add_satellite_to_combo(cfg.rs.configurations.sat_band_list)
    cfg.bst.add_unit_to_combo(cfg.rs.configurations.unit_list)
    cfg.classification.add_pretrained_model_info_to_combo(
        cfg.rs.configurations.pretrained_model_dict
    )
    cfg.classification.add_pretrained_segmentation_info_to_combo(
        cfg.rs.configurations.segmentation_model_dict
    )
    cfg.bst.add_band_set_tab_simplified()
    cfg.scp_dock.TrainingVectorLayer(signature_catalog=False,
                                     output_path=None)
    # set plugin version
    try:
        cfg.dialog.ui.plugin_version_label.setText(
            semiautomatic_class_version()
            + '\n(built on Remotior Sensus '
            + str(remotior_sensus.__version__) + ')'
        )
    except Exception as err:
        cfg.log_exception(err)
        cfg.dialog.ui.plugin_version_label.setText(
            semiautomatic_class_version()
        )
    cfg.dock_class_simpl_dlg.ui.plugin_version_label2.setText(
        'Raster Classification %s' % semiautomatic_class_version()
    )
    algorithm_list = [
        cfg.rs.configurations.maximum_likelihood,
        cfg.rs.configurations.minimum_distance,
        cfg.rs.configurations.multi_layer_perceptron,
        cfg.rs.configurations.random_forest,
        cfg.rs.configurations.spectral_angle_mapping,
        cfg.rs.configurations.support_vector_machine,
    ]
    cfg.input_interface.add_algorithm_to_combo(algorithm_list)
    wavelength_sat_combo = (
        cfg.dock_class_simpl_dlg.ui.wavelength_sat_combo
    )
    wavelength_sat_combo.setSizeAdjustPolicy(
        QComboBox.SizeAdjustPolicy.AdjustToContentsOnFirstShow
    )
    wavelength_sat_combo.setMinimumContentsLength(10)
    cfg.dock_class_simpl_dlg.ui.alg_combo.setSizeAdjustPolicy(
        QComboBox.SizeAdjustPolicy.AdjustToContentsOnFirstShow
    )
    cfg.dock_class_simpl_dlg.ui.alg_combo.setMinimumContentsLength(
        10
    )


def configure_widgets():
    """ Disabled boxes, row heights, tables and password fields. """
    # disabled band set boxes
    cfg.dialog.ui.band_set_comb_spinBox_2.setEnabled(False)
    cfg.dialog.ui.band_set_comb_spinBox_9.setEnabled(False)
    cfg.dialog.ui.band_set_comb_spinBox_12.setEnabled(False)
    cfg.dialog.ui.band_set_comb_spinBox_5.setEnabled(False)
    cfg.dialog.ui.band_set_comb_spinBox.setEnabled(False)
    cfg.dialog.ui.band_set_comb_spinBox_16.setEnabled(False)
    cfg.dialog.ui.band_set_comb_spinBox_17.setEnabled(False)
    cfg.dialog.ui.band_set_comb_spinBox_18.setEnabled(False)
    cfg.dialog.ui.macroclass_radioButton.setEnabled(False)
    cfg.dialog.ui.class_radioButton.setEnabled(False)
    # row height
    cfg.dialog.ui.download_images_tableWidget.verticalHeader(
    ).setDefaultSectionSize(24)
    cfg.dialog.ui.bands_tableWidget.verticalHeader(
    ).setDefaultSectionSize(24)
    # spectral signature threshold table
    cfg.util_qt.insert_table_column(
        cfg.dialog.ui.signature_threshold_tableWidget, 7,
        cfg.signature_id_column_name, 20, True
    )
    sig_table = cfg.dialog.ui.signature_threshold_tableWidget
    sig_table.verticalHeader(
    ).setDefaultSectionSize(24)
    cfg.dialog.ui.point_tableWidget.verticalHeader(
    ).setDefaultSectionSize(24)
    sig_list = cfg.spectral_plot_dlg.ui.signature_list_plot_tableWidget
    # spectral signature plot list
    cfg.util_qt.insert_table_column(
        sig_list, 6, cfg.signature_id_column_name, 20, True
    )
    cfg.util_qt.sort_table_column(sig_list, 3)
    cfg.util_qt.set_column_width_list(
        sig_list, [[0, 20], [1, 40], [2, 120], [3, 40], [4, 120],
                   [5, 20]]
    )
    sig_list.verticalHeader().setDefaultSectionSize(24)
    try:
        sig_list.horizontalHeader().setSectionResizeMode(
            2, QHeaderView.ResizeMode.Stretch
        )
        sig_list.horizontalHeader().setSectionResizeMode(
            4, QHeaderView.ResizeMode.Stretch
        )
    except Exception as err:
        cfg.log_exception(err)
    # passwords
    cfg.dialog.ui.smtp_password_lineEdit.setEchoMode(
        QLineEdit.EchoMode.Password
    )
    cfg.dialog.ui.password_earthdata_lineEdit.setEchoMode(
        QLineEdit.EchoMode.Password
    )
    cfg.dialog.ui.password_copernicus_lineEdit.setEchoMode(
        QLineEdit.EchoMode.Password
    )
    # signature threshold (the column of the identifiers is added above)
    cfg.util_qt.set_column_width_list(
        sig_table, [[4, 100], [5, 100], [6, 100]]
    )
    try:
        sig_table.horizontalHeader().setSectionResizeMode(
            1, QHeaderView.ResizeMode.Stretch
        )
        sig_table.horizontalHeader().setSectionResizeMode(
            3, QHeaderView.ResizeMode.Stretch
        )
    except Exception as err:
        cfg.log_exception(err)
    # product download tab
    cfg.util_qt.set_column_width_list(
        cfg.dialog.ui.download_images_tableWidget,
        [[0, 100], [1, 400]]
    )
