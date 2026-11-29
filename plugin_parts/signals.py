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


# connection of the signals of the widgets (connect_gui)

from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QPushButton, QMenu

from ..__init__ import version as semiautomatic_class_version
from ..core import config as cfg
from ..core import dock_progress
from .language_apply import apply_language


def connect_pointers():
    """ Map pointers. """
    cfg.classification_preview_pointer.leftClicked.connect(
        cfg.classification.pointer_left_click
    )
    cfg.classification_preview_pointer.rightClicked.connect(
        cfg.classification.pointer_right_click
    )
    cfg.download_products_pointer.leftClicked.connect(
        cfg.download_products.pointer_left_click
    )
    cfg.download_products_pointer.rightClicked.connect(
        cfg.download_products.pointer_right_click
    )
    cfg.circle_roi_pointer.leftClicked.connect(
        cfg.scp_dock.left_click_circle
    )
    cfg.circle_roi_pointer.rightClicked.connect(
        cfg.scp_dock.right_click_circle
    )
    cfg.circle_roi_pointer.moved.connect(cfg.scp_dock.moved_circle)
    cfg.manual_roi_pointer.leftClicked.connect(
        cfg.scp_dock.left_click_manual
    )
    cfg.manual_roi_pointer.rightClicked.connect(
        cfg.scp_dock.right_click_manual
    )


def connect_band_set():
    """ Band set tab. """
    """ Band set"""
    cfg.dialog.ui.toolButton_input_raster.clicked.connect(
        cfg.bst.add_file_to_band_set_action
    )
    # add loaded bands question box
    cfg.widget_dialog.ui.buttonBox.accepted.connect(cfg.bst.check_accepted)
    cfg.widget_dialog.ui.select_all_toolButton.clicked.connect(
        cfg.bst.select_all_bands
    )
    cfg.dialog.ui.add_loaded_bands_pushButton.clicked.connect(
        cfg.bst.add_loaded_band_to_bandset
    )
    cfg.dialog.ui.toolButton_custom_wavelength.clicked.connect(
        cfg.bst.set_custom_wavelength_action
    )
    cfg.dialog.ui.clear_bandset_toolButton.clicked.connect(
        cfg.bst.clear_bandset_action
    )
    cfg.dialog.ui.move_up_toolButton.clicked.connect(cfg.bst.move_up_band)
    cfg.dialog.ui.move_down_toolButton.clicked.connect(cfg.bst.move_down_band)
    cfg.dialog.ui.sort_by_name_toolButton.clicked.connect(
        cfg.bst.sort_bands_by_name
    )
    cfg.dialog.ui.remove_toolButton.clicked.connect(cfg.bst.remove_band)
    cfg.dialog.ui.add_band_set_toolButton.clicked.connect(
        cfg.bst.add_bandset_tab_action
    )
    cfg.dialog.ui.import_bandset_toolButton.clicked.connect(
        cfg.bst.import_bandset
    )
    cfg.dialog.ui.export_bandset_toolButton.clicked.connect(
        cfg.bst.export_bandset
    )
    cfg.dialog.ui.wavelength_sat_combo.currentIndexChanged.connect(
        cfg.bst.satellite_wavelength
    )
    cfg.dialog.ui.unit_combo.currentIndexChanged.connect(
        cfg.bst.satellite_unit
    )
    cfg.dialog.ui.bandset_dateEdit.dateChanged.connect(
        cfg.bst.set_bandset_date
    )
    cfg.dialog.ui.band_set_process_toolButton.clicked.connect(
        cfg.bst.perform_bandset_tools
    )
    cfg.dialog.ui.band_set_filter_lineEdit.textChanged.connect(
        cfg.bst.filter_table
    )
    cfg.dialog.ui.bandset_number_spinBox.valueChanged.connect(
        cfg.bst.change_bandset_tab_action
    )
    cfg.dialog.ui.bandset_tableWidget.doubleClicked.connect(
        cfg.bst.change_bandset_table_action
    )
    cfg.dialog.ui.bandset_date_lineEdit.editingFinished.connect(
        cfg.bst.edit_bandset_date
    )
    cfg.dialog.ui.root_dir_lineEdit.editingFinished.connect(
        cfg.bst.edit_bandset_root
    )
    cfg.dialog.ui.remove_bandset_toolButton.clicked.connect(
        cfg.bst.remove_bandsets
    )
    cfg.dialog.ui.move_down_toolButton_4.clicked.connect(
        cfg.bst.move_down_bandset
    )
    cfg.dialog.ui.move_up_toolButton_4.clicked.connect(cfg.bst.move_up_bandset)
    cfg.dialog.ui.sort_by_date.clicked.connect(cfg.bst.sort_bandsets_by_date)
    cfg.dialog.ui.rgb_toolButton.clicked.connect(cfg.bst.add_composite)


def add_composition_widgets():
    """ Compositions, indices and export button of the panel. """
    """ SCP dock simplified """
    cfg.rgb_combo = cfg.dock_class_simpl_dlg.ui.rgb_combo
    cfg.rgb_combo.currentIndexChanged.connect(
        cfg.input_interface.rgb_combo_changed
    )
    # predefined compositions and spectral indices
    presets_combo = cfg.composition_presets.create_combo(
        cfg.dock_class_simpl_dlg.ui.frame_bandset, with_custom=True
    )
    cfg.dock_class_simpl_dlg.ui.horizontalLayout.addWidget(
        presets_combo, 1
    )
    export_button = QPushButton(cfg.dock_class_simpl_dlg.ui.frame_bandset)
    export_button.setIcon(QIcon(
        ':/plugins/raster_classification/icons/'
        'raster_classification_export.svg'))
    export_button.setText('Export')
    export_button.setToolTip(
        '3 bands: the displayed composition with the export window of '
        'QGIS. All bands: the whole band set with the original values')
    export_menu = QMenu(export_button)
    export_menu.addAction('Export 3 bands',
                          cfg.composition_presets.export_composition_native)
    export_menu.addAction('Export all bands',
                          cfg.composition_presets.export_all_bands)
    export_button.setMenu(export_menu)
    cfg.dock_class_simpl_dlg.ui.export_menu = export_menu
    cfg.dock_class_simpl_dlg.ui.horizontalLayout.addWidget(export_button, 0)
    cfg.dock_class_simpl_dlg.ui.export_composition_button = export_button
    # custom composition: one list of bands for each of R, G and B
    custom_widget = cfg.composition_presets.create_custom_widget(
        cfg.dock_class_simpl_dlg.ui.frame_bandset
    )
    cfg.dock_class_simpl_dlg.ui.gridLayout_2.addWidget(
        custom_widget, 1, 0, 1, 2
    )
    presets_combo.custom_widget = custom_widget


def add_download_and_settings_tabs():
    """ Download products and Settings tabs of the panel. """
    # Download products (third tab) and Settings (fourth tab): the
    # widgets of the main window are placed in the panel (a placeholder
    # keeps the tab numbers of the window)
    try:
        from qgis.PyQt.QtWidgets import QWidget
        from ..ui import download_layout
        from ..ui.settings_page import SettingsPage
        dock_ui = cfg.dock_class_simpl_dlg.ui
        old_tabs = cfg.dialog.ui.SCP_tabs
        page = cfg.dialog.ui.tab_download_products
        index = old_tabs.indexOf(page)
        if index >= 0:
            old_tabs.removeTab(index)
            old_tabs.insertTab(index, QWidget(), 'Download products')
        scroll, boxes = download_layout.build(cfg.dialog.ui)
        dock_ui.bandset_roi_tabs.addTab(scroll, 'Download products')
        dock_ui.download_boxes = boxes
        dock_ui.download_wrapped = scroll.wrapped
        cfg.download_dock_page = scroll
        settings = SettingsPage(semiautomatic_class_version())
        settings.on_language_changed = apply_language
        settings.set_account_widgets(cfg.dialog.ui)
        dock_ui.bandset_roi_tabs.addTab(settings, 'Settings')
        dock_ui.settings_page = settings
        # locked while a processing runs; the navigation stays possible
        dock_progress.PANELS.append(dock_ui.bandset_roi_tabs)
        cfg.dock_class_simpl_dlg.retranslate_custom()
        cfg.dock_class_simpl_dlg.apply_theme()
    except Exception as err:
        cfg.logger.log.error('download tab: %s' % str(err))


def connect_dock_simplified():
    """ Band set and ROI part of the panel. """
    download_i = cfg.dock_class_simpl_dlg.ui.download_images_toolButton_2
    download_i.clicked.connect(
        cfg.input_interface.select_download_products_tab
    )
    wavelength_sat_combo = cfg.dock_class_simpl_dlg.ui.wavelength_sat_combo
    # locked, like the compositions, while a processing runs
    dock_progress.LOCKED.append(wavelength_sat_combo)
    wavelength_sat_combo.currentIndexChanged.connect(
        cfg.bst.set_satellite_wavelength_simplified
    )
    cfg.dock_class_simpl_dlg.ui.button_new_input.clicked.connect(
        cfg.scp_dock.create_training_input
    )
    cfg.dock_class_simpl_dlg.ui.button_reset_input.clicked.connect(
        cfg.scp_dock.reset_input
    )
    cfg.dock_class_simpl_dlg.ui.undo_save_Button.clicked.connect(
        cfg.scp_dock.undo_saved_roi
    )
    cfg.dock_class_simpl_dlg.ui.redo_save_Button.clicked.connect(
        cfg.scp_dock.redo_saved_roi
    )
    cfg.dock_class_simpl_dlg.ui.trainingFile_toolButton.clicked.connect(
        cfg.scp_dock.open_training_input_file
    )
    export_s = cfg.dock_class_simpl_dlg.ui.export_signature_list_toolButton
    export_s.clicked.connect(cfg.input_interface.export_signatures_tab)
    cfg.dock_class_simpl_dlg.ui.import_library_toolButton.clicked.connect(
        cfg.input_interface.import_signatures_tab
    )
    sign_s = cfg.dock_class_simpl_dlg.ui.signature_spectral_plot_toolButton
    sign_s.clicked.connect(cfg.scp_dock.add_signature_to_spectral_plot)
    cfg.dock_class_simpl_dlg.ui.delete_Signature_Button.clicked.connect(
        cfg.scp_dock.remove_selected_signatures
    )
    roi_spin = cfg.dock_class_simpl_dlg.ui.ROI_Macroclass_ID_spin
    roi_spin.valueChanged.connect(cfg.scp_dock.roi_macroclass_id_value)
    roi_spin.valueChanged.connect(cfg.scp_dock.update_create_button)
    roi_line = cfg.dock_class_simpl_dlg.ui.ROI_Macroclass_line
    roi_line.textChanged.connect(cfg.scp_dock.update_create_button)
    roi_line.editingFinished.connect(cfg.scp_dock.roi_macroclass_name_info)
    cfg.dock_class_simpl_dlg.ui.toolButton_input_raster.clicked.connect(
        cfg.bst.add_file_to_band_set_action
    )
    add_bands = cfg.dock_class_simpl_dlg.ui.add_loaded_bands_pushButton
    add_bands.clicked.connect(cfg.bst.add_loaded_band_to_bandset)
    cfg.dock_class_simpl_dlg.ui.clear_bandset_toolButton.clicked.connect(
        cfg.bst.clear_bandset_action
    )
    cfg.dock_class_simpl_dlg.ui.move_up_toolButton.clicked.connect(
        cfg.bst.move_up_band)
    cfg.dock_class_simpl_dlg.ui.move_down_toolButton.clicked.connect(
        cfg.bst.move_down_band)
    cfg.dock_class_simpl_dlg.ui.remove_toolButton.clicked.connect(
        cfg.bst.remove_band)
    cfg.dock_class_simpl_dlg.ui.polygonROI_Button.clicked.connect(
        cfg.scp_dock.pointer_manual_roi_active)
    cfg.dock_class_simpl_dlg.ui.pointerButton.clicked.connect(
        cfg.scp_dock.pointer_circle_roi_active)
    # Save creates the class; the ROIs are added to it by the right click
    cfg.dock_class_simpl_dlg.ui.button_Save_ROI.clicked.connect(
        cfg.scp_dock.create_class
    )
    cfg.dock_class_simpl_dlg.ui.previewButton.clicked.connect(
        cfg.classification.preview_button_clicked
    )
    # the button is released when another map tool is chosen
    cfg.map_canvas.mapToolSet.connect(
        cfg.classification.map_tool_changed
    )
    cfg.dock_class_simpl_dlg.ui.delete_class_Button.clicked.connect(
        cfg.scp_dock.delete_selected_classes
    )
    cfg.dock_class_simpl_dlg.ui.alg_combo.currentIndexChanged.connect(
        cfg.classification.reset_preview
    )
    cfg.dock_class_simpl_dlg.ui.button_classification.clicked.connect(
        cfg.classification.run_classification_action_simplified
    )


def connect_download():
    """ Download products tab. """
    """ Download product"""
    cfg.dialog.ui.find_images_toolButton.clicked.connect(
        cfg.download_products.find_images
    )
    cfg.dialog.ui.selectUL_toolButton_3.clicked.connect(
        cfg.download_products.pointer_active
    )
    cfg.dialog.ui.toolButton_display.clicked.connect(
        cfg.download_products.display_images
    )
    cfg.dialog.ui.toolButton_OSM.clicked.connect(
        cfg.download_products.display_osm
    )
    cfg.dialog.ui.remove_image_toolButton.clicked.connect(
        cfg.download_products.remove_image_from_table
    )
    cfg.dialog.ui.clear_table_toolButton.clicked.connect(
        cfg.download_products.clear_table
    )
    cfg.dialog.ui.download_images_Button.clicked.connect(
        cfg.download_products.download_images_action
    )
    cfg.dialog.ui.export_links_Button.clicked.connect(
        cfg.download_products.export_links
    )
    cfg.dialog.ui.import_table_pushButton.clicked.connect(
        cfg.download_products.import_table_text
    )
    cfg.dialog.ui.export_table_pushButton.clicked.connect(
        cfg.download_products.export_table_to_text
    )
    cfg.dialog.ui.show_area_radioButton_2.clicked.connect(
        cfg.download_products.show_hide_area
    )
    cfg.dialog.ui.check_toolButton_2.clicked.connect(
        cfg.download_products.check_all_bands
    )
    cfg.dialog.ui.remember_user_checkBox_3.stateChanged.connect(
        cfg.download_products.remember_user_earthdata_checkbox
    )
    cfg.dialog.ui.user_earthdata_lineEdit.editingFinished.connect(
        cfg.download_products.remember_user_earthdata
    )
    cfg.dialog.ui.password_earthdata_lineEdit.editingFinished.connect(
        cfg.download_products.remember_user_earthdata
    )
    cfg.dialog.ui.remember_user_checkBox_5.stateChanged.connect(
        cfg.download_products.remember_user_copernicus_checkbox
    )
    cfg.dialog.ui.user_copernicus_lineEdit.editingFinished.connect(
        cfg.download_products.remember_user_copernicus
    )
    cfg.dialog.ui.password_copernicus_lineEdit.editingFinished.connect(
        cfg.download_products.remember_user_copernicus
    )
    cfg.dialog.ui.download_images_tableWidget.itemSelectionChanged.connect(
        cfg.download_products.table_click
    )
    cfg.dialog.ui.products_filter_lineEdit.textChanged.connect(
        cfg.download_products.filter_table
    )


def connect_signature_io():
    """ Export and import of spectral signatures. """
    """ Export spectral signature """
    cfg.dialog.ui.export_SCP_pushButton.clicked.connect(
        cfg.scp_dock.export_signature_file
    )
    cfg.dialog.ui.export_SHP_pushButton.clicked.connect(
        cfg.scp_dock.export_signature_vector
    )
    cfg.dialog.ui.export_CSV_library_toolButton.clicked.connect(
        cfg.scp_dock.export_signature_as_csv
    )

    """ Import spectral signature """
    cfg.dialog.ui.open_library_pushButton.clicked.connect(
        cfg.scp_dock.import_library_file
    )
    cfg.dialog.ui.open_shapefile_pushButton.clicked.connect(
        cfg.scp_dock.open_vector
    )
    cfg.dialog.ui.import_shapefile_pushButton.clicked.connect(
        cfg.scp_dock.import_vector
    )
    cfg.dialog.ui.usgs_library_comboBox.currentIndexChanged.connect(
        cfg.usgs_spectral_lib.library_changed
    )
    cfg.dialog.ui.add_usgs_library_pushButton.clicked.connect(
        cfg.usgs_spectral_lib.add_signature_to_catalog
    )


def connect_classification():
    """ Classification tab. """
    """ Classification """
    cfg.dialog.ui.toolBox_classification.currentChanged.connect(
        cfg.classification.changed_tab
    )
    cfg.dialog.ui.band_set_comb_spinBox_12.valueChanged.connect(
        cfg.classification.reset_preview
    )
    cfg.dialog.ui.pytorch_radioButton.toggled.connect(
        cfg.classification.reset_preview
    )
    cfg.dialog.ui.hidden_layers_lineEdit.textChanged.connect(
        cfg.classification.reset_preview
    )
    cfg.dialog.ui.activation_lineEdit.textChanged.connect(
        cfg.classification.reset_preview
    )
    cfg.dialog.ui.batch_size_lineEdit.textChanged.connect(
        cfg.classification.reset_preview
    )
    cfg.dialog.ui.max_features_lineEdit.textChanged.connect(
        cfg.classification.reset_preview
    )
    cfg.dialog.ui.kernel_lineEdit.textChanged.connect(
        cfg.classification.reset_preview
    )
    cfg.dialog.ui.gamma_lineEdit.textChanged.connect(
        cfg.classification.reset_preview
    )
    cfg.dialog.ui.max_iterations_SpinBox.valueChanged.connect(
        cfg.classification.reset_preview
    )
    cfg.dialog.ui.training_proportion_SpinBox.valueChanged.connect(
        cfg.classification.reset_preview
    )
    cfg.dialog.ui.alpha_SpinBox.valueChanged.connect(
        cfg.classification.reset_preview
    )
    cfg.dialog.ui.learning_rate_SpinBox.valueChanged.connect(
        cfg.classification.reset_preview
    )
    cfg.dialog.ui.number_trees_SpinBox.valueChanged.connect(
        cfg.classification.reset_preview
    )
    cfg.dialog.ui.min_split_SpinBox.valueChanged.connect(
        cfg.classification.reset_preview
    )
    cfg.dialog.ui.param_c_SpinBox.valueChanged.connect(
        cfg.classification.reset_preview
    )
    cfg.dialog.ui.steps_SpinBox.valueChanged.connect(
        cfg.classification.reset_preview
    )
    cfg.dialog.ui.steps_SpinBox_2.valueChanged.connect(
        cfg.classification.reset_preview
    )
    cfg.dialog.ui.steps_SpinBox_3.valueChanged.connect(
        cfg.classification.reset_preview
    )
    cfg.dialog.ui.cross_validation_checkBox.stateChanged.connect(
        cfg.classification.reset_preview
    )
    cfg.dialog.ui.cross_validation_checkBox_2.stateChanged.connect(
        cfg.classification.reset_preview
    )
    cfg.dialog.ui.cross_validation_checkBox_3.stateChanged.connect(
        cfg.classification.reset_preview
    )
    cfg.dialog.ui.best_estimator_checkBox.stateChanged.connect(
        cfg.classification.reset_preview
    )
    cfg.dialog.ui.best_estimator_checkBox_2.stateChanged.connect(
        cfg.classification.reset_preview
    )
    cfg.dialog.ui.best_estimator_checkBox_3.stateChanged.connect(
        cfg.classification.reset_preview
    )
    cfg.dialog.ui.class_weight_checkBox.stateChanged.connect(
        cfg.classification.reset_preview
    )
    cfg.dialog.ui.class_weight_checkBox_2.stateChanged.connect(
        cfg.classification.reset_preview
    )
    cfg.dialog.ui.ovr_checkBox.stateChanged.connect(
        cfg.classification.reset_preview
    )
    cfg.dialog.ui.macroclass_radioButton.toggled.connect(
        cfg.classification.macroclass_radio
    )
    cfg.dialog.ui.class_radioButton.toggled.connect(
        cfg.classification.class_radio
    )
    cfg.dialog.ui.linear_scaling_radioButton.toggled.connect(
        cfg.classification.linear_scaling_radio
    )
    cfg.dialog.ui.z_score_radioButton.toggled.connect(
        cfg.classification.z_scaling_radio
    )
    cfg.dialog.ui.pretrained_model_combo.currentIndexChanged.connect(
        cfg.classification.pretrained_model_info
    )
    cfg.dialog.ui.pretrained_model_combo_2.currentIndexChanged.connect(
        cfg.classification.pretrained_model_info_2
    )
    cfg.dialog.ui.pretrained_model_combo_3.currentIndexChanged.connect(
        cfg.classification.pretrained_model_info_3
    )
    cfg.dialog.ui.load_classifier_Button.clicked.connect(
        cfg.classification.open_classifier
    )
    cfg.dialog.ui.button_classification.clicked.connect(
        cfg.classification.run_classification_action
    )
    cfg.dialog.ui.save_classifier_button.clicked.connect(
        cfg.classification.save_classifier_action
    )
    cfg.dialog.ui.classification.clicked.connect(cfg.classification.set_script)


def connect_spectral_plot():
    """ Spectral signature plot window. """
    """ Spectral signature plot """
    cfg.spectral_plot_dlg.ui.band_lines_checkBox.stateChanged.connect(
        cfg.spectral_signature_plotter.refresh_plot
    )
    cfg.spectral_plot_dlg.ui.grid_checkBox.stateChanged.connect(
        cfg.spectral_signature_plotter.grid_checkbox
    )
    cfg.spectral_plot_dlg.ui.sigma_checkBox.stateChanged.connect(
        cfg.spectral_signature_plotter.sigma_checkbox
    )
    cfg.spectral_plot_dlg.ui.add_signature_list_pushButton.clicked.connect(
        cfg.spectral_signature_plotter.add_to_signature_list
    )
    cfg.spectral_plot_dlg.ui.remove_Signature_Button.clicked.connect(
        cfg.spectral_signature_plotter.remove_signature
    )
    cfg.spectral_plot_dlg.ui.fitToAxes_pushButton.clicked.connect(
        cfg.spectral_signature_plotter.fit_plot_to_axes
    )
    button_1 = cfg.spectral_plot_dlg.ui.calculate_spectral_distance_Button
    button_1.clicked.connect(
        cfg.spectral_signature_plotter.calculate_spectral_distances
    )
    cfg.spectral_plot_dlg.ui.plot_text_spinBox.valueChanged.connect(
        cfg.spectral_signature_plotter.set_plot_legend_length
    )
    cfg.spectral_plot_dlg.ui.save_plot_pushButton.clicked.connect(
        cfg.spectral_signature_plotter.save_plot
    )
    table_1 = cfg.spectral_plot_dlg.ui.signature_list_plot_tableWidget
    table_1.doubleClicked.connect(
        cfg.spectral_signature_plotter.signature_list_double_click
    )
    table_1.cellChanged.connect(cfg.spectral_signature_plotter.edited_cell)


def connect_gui():
    connect_pointers()
    connect_band_set()
    add_composition_widgets()
    add_download_and_settings_tabs()
    connect_dock_simplified()
    connect_download()
    connect_signature_io()
    connect_classification()
    connect_spectral_plot()

    cfg.logger.log.debug('GUI connected')
