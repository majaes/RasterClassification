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



from qgis.PyQt.QtWidgets import (
    QHBoxLayout, QVBoxLayout, QGridLayout, QLabel, QSizePolicy, QFrame
)
from .collapsible import CollapsibleBox


class DockLayoutsMixin:
    """ Layout builders of DockClassSimplifiedDialog (moved as they are). """

    def _rebuild_bandset_layout(self):
        """ More ergonomic band set tab: the table takes the space, the
        buttons are grouped around it, then composition and satellite. """
        ui = self.ui
        old = ui.gridLayout_5
        # detach the old arrangement (the widgets are reused)
        old.removeItem(ui.gridLayout_8)
        old.removeItem(ui.horizontalLayout_4)
        for layout, widgets in (
                (ui.gridLayout_2, (
                    ui.toolButton_input_raster, ui.add_loaded_bands_pushButton,
                    ui.move_up_toolButton, ui.move_down_toolButton,
                    ui.remove_toolButton, ui.clear_bandset_toolButton)),
                (ui.horizontalLayout_4, (ui.label_150,
                                         ui.wavelength_sat_combo))):
            for widget in widgets:
                layout.removeWidget(widget)
        root = QVBoxLayout()
        root.setSpacing(6)
        ui.frame_bandset.setFrameShape(QFrame.Shape.NoFrame)
        # group 1: the bands
        box_bands = CollapsibleBox('Band set', ui.frame_bandset, stretch=True,
                                 collapsible=False)
        ui.box_bandset = box_bands
        inner = QVBoxLayout(box_bands.body)
        # the table of the bands (the plugin puts it in grid_bandset) and,
        # beside it in one column, the buttons that load the bands and those
        # that act on the selected bands
        middle = QHBoxLayout()
        ui.grid_bandset = QGridLayout()
        middle.addLayout(ui.grid_bandset, 1)
        side = QVBoxLayout()
        side.addWidget(ui.toolButton_input_raster)
        side.addWidget(ui.add_loaded_bands_pushButton)
        # the buttons on the bands are at the bottom of the column, apart
        # from the buttons that load the bands
        side.addStretch(1)
        side.addWidget(ui.move_up_toolButton)
        side.addWidget(ui.move_down_toolButton)
        side.addWidget(ui.remove_toolButton)
        side.addWidget(ui.clear_bandset_toolButton)
        middle.addLayout(side, 0)
        inner.addLayout(middle, 1)
        # group 2: satellite and composition (the plugin adds the list and
        # the R, G, B lists)
        box_sat = CollapsibleBox('Satellite and composition',
                                 ui.frame_bandset, collapsible=False)
        ui.box_satellite = box_sat
        composition = QGridLayout()
        row = QHBoxLayout()
        label = QLabel('Composition', ui.frame_bandset)
        ui.label_composition = label
        label.setToolTip('Color composition displayed for the band set')
        row.addWidget(label, 0)
        ui.horizontalLayout = row
        composition.addLayout(row, 0, 0, 1, 2)
        ui.gridLayout_2 = composition
        satellite = QHBoxLayout()
        ui.label_150.setText('Satellite')
        ui.label_150.setToolTip(
            'Satellite of the images: detected from the file names, '
            'and can be changed here')
        satellite.addWidget(ui.label_150, 0)
        satellite.addWidget(ui.wavelength_sat_combo, 1)
        inner_sat = QVBoxLayout(box_sat.body)
        inner_sat.addLayout(satellite)
        inner_sat.addLayout(composition)
        root.addWidget(box_bands, 1)
        root.addWidget(box_sat)
        old.addLayout(root, 1, 0, 1, 3)
        ui.bandset_root_layout = root

    def _rebuild_roi_layout(self):
        """ ROI tab in the order of the work: training file, class, drawing
        tools, then the list of the classes and ROIs (the largest part). """
        ui = self.ui
        ui.gridLayout_12.removeItem(ui.gridLayout_13)
        for layout, widgets in (
                (ui.gridLayout_4, (
                    ui.trainingFile_toolButton, ui.button_new_input,
                    ui.import_library_toolButton,
                    ui.export_signature_list_toolButton,
                    ui.delete_Signature_Button, ui.polygonROI_Button,
                    ui.pointerButton, ui.signature_spectral_plot_toolButton,
                    ui.delete_class_Button)),
                (ui.gridLayout_27, (
                    ui.undo_save_Button, ui.redo_save_Button, ui.label_44,
                    ui.ROI_Macroclass_ID_spin, ui.label_45,
                    ui.ROI_Macroclass_line, ui.button_Save_ROI)),
                (ui.gridLayout_10, (
                    ui.trainingFile_lineEdit, ui.button_reset_input))):
            for widget in widgets:
                layout.removeWidget(widget)
        ui.gridLayout_11.removeItem(ui.gridLayout_10)
        frame = ui.frame_2
        root = QVBoxLayout()
        root.setSpacing(6)
        # 1. training file
        ui.frame_2.setFrameShape(QFrame.Shape.NoFrame)
        box_file = CollapsibleBox('Training file', frame, collapsible=False)
        ui.box_file = box_file
        grid_file = QGridLayout(box_file.body)
        for index, widget in enumerate((
                ui.button_new_input, ui.trainingFile_toolButton,
                ui.import_library_toolButton,
                ui.export_signature_list_toolButton)):
            grid_file.addWidget(widget, index // 2, index % 2)
        grid_file.addWidget(ui.trainingFile_lineEdit, 2, 0)
        grid_file.addWidget(ui.button_reset_input, 2, 1)
        for column in range(2):
            grid_file.setColumnStretch(column, 1)
        root.addWidget(box_file)
        # 2. class: number, name, create, delete
        box_class = CollapsibleBox('Class', frame, collapsible=False)
        ui.box_class = box_class
        row_class = QGridLayout(box_class.body)
        row_class.addWidget(ui.label_44, 0, 0)
        row_class.addWidget(ui.ROI_Macroclass_ID_spin, 0, 1)
        row_class.addWidget(ui.label_45, 0, 2)
        row_class.addWidget(ui.ROI_Macroclass_line, 0, 3)
        row_class.addWidget(ui.button_Save_ROI, 1, 0, 1, 2)
        row_class.addWidget(ui.delete_class_Button, 1, 2, 1, 2)
        row_class.setColumnStretch(3, 1)
        root.addWidget(box_class)
        # 3. ROI: drawing tools, undo and redo, delete, spectral plot
        box_roi = CollapsibleBox('ROI', frame, collapsible=False)
        ui.box_roi = box_roi
        grid_roi = QGridLayout(box_roi.body)
        grid_roi.addWidget(ui.polygonROI_Button, 0, 0)
        grid_roi.addWidget(ui.pointerButton, 0, 1)
        grid_roi.addWidget(ui.undo_save_Button, 1, 0)
        grid_roi.addWidget(ui.redo_save_Button, 1, 1)
        grid_roi.addWidget(ui.delete_Signature_Button, 2, 0)
        grid_roi.addWidget(ui.signature_spectral_plot_toolButton, 2, 1)
        for column in range(2):
            grid_roi.setColumnStretch(column, 1)
        root.addWidget(box_roi)
        # 4. the list takes the free space
        ui.sig_widget.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        box_list = CollapsibleBox('Classes and ROIs', frame, stretch=True,
                                collapsible=False)
        ui.box_list = box_list
        layout_list = QVBoxLayout(box_list.body)
        layout_list.addWidget(ui.sig_widget)
        root.addWidget(box_list, 1)
        ui.gridLayout_12.addLayout(root, 1, 0, 1, 1)
        ui.gridLayout_12.setRowStretch(1, 1)
