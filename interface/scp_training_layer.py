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



from copy import deepcopy
import shutil
import zipfile

import numpy
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QColor, QFont
from qgis.PyQt.QtWidgets import (
    QTreeWidget, QTreeWidgetItem, QAbstractItemView, QApplication, QHeaderView
)

cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])

try:
    from rc_remotior_sensus.core.spectral_signatures import (
        SpectralSignaturesCatalog
    )
    from rc_remotior_sensus.util import raster_vector
except Exception as error:
    SpectralSignaturesCatalog = str
    cfg.log_exception(error)
from .scp_signature_buffer import SignatureCatalogBuffer
from .scp_common import (
    zoom_to_roi_polygons, macroclass_info_completer, update_create_button,
    select_class_from_tree
)
from .scp_menus import context_menu



""" Class to manage signature catalog and vector input in QGIS """


# noinspection PyUnresolvedReferences
class TrainingVectorLayer:

    # noinspection PyArgumentList
    def __init__(
            self, signature_catalog: SpectralSignaturesCatalog,
            output_path: str
    ):
        # vector layer
        self.vector = None
        self.layer = None
        # layer editing
        self.editing = False
        # dictionary of items of ROI and signatures in dock tree
        self.class_dock_tree = {}
        # dictionary of items of macroclasses in dock tree
        self.macroclass_dock_tree = {}
        self.collapse_tree = True
        # reset classification preview classifier
        cfg.classifier_preview = None
        cfg.dock_class_simpl_dlg.ui.button_Save_ROI.setEnabled(True)
        cfg.dock_class_simpl_dlg.ui.undo_save_Button.setEnabled(False)
        cfg.dock_class_simpl_dlg.ui.redo_save_Button.setEnabled(False)
        # reset
        # noinspection PySimplifyBooleanCheck
        if signature_catalog is False:
            # reset table tree
            self.tree = self.clear_tree()
            project = cfg.util_qgis.get_qgis_project()
            # remove training input
            if cfg.scp_training is not None:
                try:
                    project.removeMapLayer(cfg.scp_training.layer)
                except Exception as err:
                    cfg.log_exception(err)
            cfg.scp_training = None
            cfg.project_registry[cfg.reg_training_input_path] = ''
            cfg.dock_class_simpl_dlg.ui.trainingFile_lineEdit.setText('')
        # init
        else:
            cfg.logger.log.debug(
                'TrainingVectorLayer output_path: %s' % str(output_path)
            )
            # create buffer
            self.signature_catalog_buffer = SignatureCatalogBuffer(
                signature_catalog,
                max_size=cfg.qgis_registry[cfg.reg_max_train_buffer]
            )
            self.signature_catalog = signature_catalog
            cfg.logger.log.debug(
                'signature_catalog %s' % str(signature_catalog)
            )
            self.temporary_file = (
                cfg.rs.configurations.temp.temporary_file_path(
                    name_suffix='.scpx'
                )
            )
            cfg.logger.log.debug(
                'self.temporary_file: %s' % str(self.temporary_file)
            )
            # define output path
            self.output_path = output_path
            cfg.logger.log.debug(
                'self.output_path: %s' % str(self.output_path)
            )
            cfg.project_registry[cfg.reg_training_input_path] = output_path
            cfg.dock_class_simpl_dlg.ui.trainingFile_lineEdit.setText(
                output_path)
            # create self.layer in map
            self.add_vector_to_map()
            # connect project saved
            cfg.util_qgis.get_qgis_project().projectSaved.connect(
                self.project_saved
            )
            # connect to table tree
            self.tree = self.roi_signature_table_tree()

    # disable editing
    # noinspection PyPep8Naming
    def beforeEditingStarted(self):
        if not self.editing:
            self.layer.commitChanges(stopEditing=True)
            cfg.mx.msg_inf_1()


    # save signature catalog to file
    def signature_catalog_copy(self):
        cfg.logger.log.debug('signature_catalog_copy')
        signature_catalog = deepcopy(self.signature_catalog)
        # copy geometry file to a temporary file on disk: the classification
        # runs in other processes (spawn), which cannot read /vsimem
        geometry_temp_path = (
            cfg.rs.configurations.temp.temporary_file_path(
                name_suffix='.gpkg'
            )
        )
        raster_vector.gdal_copy_vector(
            signature_catalog.geometry_file, geometry_temp_path)
        signature_catalog.geometry_file = geometry_temp_path
        return signature_catalog

    # update_bandset
    # noinspection PyUnresolvedReferences
    def update_bandset(self):
        cfg.logger.log.debug('update bandset')
        try:
            bandset_x = cfg.bandset_catalog.get(
                cfg.project_registry[cfg.reg_training_bandset_number]
            )
            if cfg.util_gdal.compare_crs(self.signature_catalog.crs,
                                         bandset_x.crs) is False:
                cfg.mx.msg_err_8()
                # noinspection PyTypeChecker
                cfg.logger.log.debug(
                    'signature_catalog.crs: %s; bandset_x.crs: %s'
                    % (str(self.signature_catalog.crs), bandset_x.crs)
                )
            else:
                self.signature_catalog.bandset = bandset_x
                cfg.mx.msg_inf_7()
        except Exception as err:
            cfg.log_exception(err)

    # save signature catalog to file
    def project_saved(self):
        self.save_signature_catalog(path=self.output_path)
        # save backup
        self.save_signature_catalog(
            path='%s%s' % (self.output_path, cfg.backup_name)
        )

    # reset signature catalog
    # noinspection PyTypeChecker
    def reset_signature_catalog(self):
        cfg.logger.log.debug('reset_signature_catalog')
        project = cfg.util_qgis.get_qgis_project()
        try:
            project.removeMapLayer(self.layer)
        except Exception as err:
            cfg.log_exception(err)
        cfg.map_canvas.setRenderFlag(False)
        cfg.map_canvas.setRenderFlag(True)
        self.signature_catalog_buffer = None
        self.signature_catalog = None
        self.vector = None
        self.layer = None
        self.output_path = ''
        cfg.dock_class_simpl_dlg.ui.trainingFile_lineEdit.setText('')
        cfg.project_registry[cfg.reg_training_input_path] = ''
        # reset table tree
        self.tree = self.clear_tree()
        self.macroclass_dock_tree = {}

    # save signature catalog to file
    def save_signature_catalog(self, path=None, signature_id_list=None):
        if path is None:
            path = self.output_path
        if self.signature_catalog is not None:
            self.signature_catalog.save(
                output_path=path, signature_id_list=signature_id_list
            )
            cfg.logger.log.debug('save_signature_catalog: %s' % str(path))
        else:
            cfg.logger.log.debug('save_signature_catalog: catalog is None')

    # save signature catalog to temporary file
    def save_temporary_signature_catalog(self):
        cfg.logger.log.debug('save_temporary_signature_catalog')
        if self.signature_catalog is not None:
            self.signature_catalog.save(self.temporary_file)
            cfg.logger.log.debug(
                'save_temporary_signature_catalog: %s'
                % str(self.temporary_file)
            )
        else:
            cfg.logger.log.debug('save_signature_catalog: catalog is None')

    # set new signature catalog
    # noinspection PyArgumentList
    def set_signature_catalog(self, signature_catalog):
        cfg.logger.log.debug('set_signature_catalog')
        self.signature_catalog_buffer.set_catalog(signature_catalog)
        self.signature_catalog = signature_catalog
        # create self.layer in map
        self.add_vector_to_map()

    # edit vector
    def edit_vector(self, expression, field_name, value):
        self.editing = True
        cfg.util_qgis.edit_layer_features(
            layer=self.layer, expression=expression, field_name=field_name,
            value=value
        )
        self.editing = False

    # undo signature catalog
    def undo(self):
        cfg.logger.log.debug('undo')
        if self.signature_catalog is not None:
            cfg.logger.log.debug(
                'self.signature_catalog.geometry_file: %s'
                % str(self.signature_catalog.geometry_file)
            )
        self.signature_catalog = self.signature_catalog_buffer.undo()
        # connect to table tree
        self.tree = self.roi_signature_table_tree()
        # create self.layer in map
        self.add_vector_to_map()

    # redo signature catalog
    def redo(self):
        cfg.logger.log.debug('redo')
        if self.signature_catalog is not None:
            cfg.logger.log.debug(
                'self.signature_catalog.geometry_file: %s'
                % str(self.signature_catalog.geometry_file)
            )
        self.signature_catalog = self.signature_catalog_buffer.redo()
        # connect to table tree
        self.tree = self.roi_signature_table_tree()
        # create self.layer in map
        self.add_vector_to_map()

    # add vector to map
    def add_vector_to_map(self):
        project = cfg.util_qgis.get_qgis_project()
        cfg.map_canvas.setRenderFlag(False)
        if self.layer is not None:
            try:
                project.removeMapLayer(self.layer)
                self.vector = None
            except Exception as err:
                cfg.log_exception(err)
        if self.signature_catalog is not None:
            cfg.logger.log.debug(
                'self.signature_catalog.geometry_file: %s'
                % str(self.signature_catalog.geometry_file)
            )
        self.vector = cfg.util_qgis.add_vector_layer(
            self.signature_catalog.geometry_file, cfg.scp_layer_name, 'ogr'
        )
        self.vector.setReadOnly(True)
        self.vector.setCustomProperty('semiautomaticclassificationplugin', 'roi')
        self.layer = project.addMapLayer(self.vector)
        table_config = self.layer.attributeTableConfig()
        try:
            table_config.setColumnHidden(0, True)
            table_config.setColumnHidden(1, True)
            self.layer.setAttributeTableConfig(table_config)
            cfg.util_qgis.training_symbol(
                self.layer, self.signature_catalog.macroclasses_color_string,
                self.signature_catalog.macroclass_field
            )
        except Exception as err:
            cfg.logger.log.error(str(err))
        cfg.map_canvas.setRenderFlag(True)
        # disable layer editing
        self.layer.editingStarted.connect(self.beforeEditingStarted)


    # create ROI and signature table tree
    def roi_signature_table_tree(self, tree=None):
        cfg.logger.log.debug('roi_signature_table_tree')
        # reset classification preview classifier
        cfg.classifier_preview = None
        self.tree = self.clear_tree(tree)
        self.tree.blockSignals(True)
        self.tree.setSortingEnabled(False)
        macroclass_list = []
        # macroclasses
        for macroclass in self.signature_catalog.macroclasses:
            macroclass_name = self.signature_catalog.macroclasses[macroclass]
            macroclass_list.append(macroclass_name)
            if macroclass in self.signature_catalog.macroclasses_color_string:
                macroclass_color = (
                    self.signature_catalog.macroclasses_color_string[
                        macroclass
                    ]
                )
            else:
                macroclass_color = cfg.rs.shared_tools.random_color()
                self.signature_catalog.macroclasses_color_string[
                    macroclass] = macroclass_color
            # add macroclass items
            self.add_macroclass_tree_item(
                macroclass=macroclass, macroclass_info=macroclass_name,
                color=macroclass_color, checkbox_state=None
            )
        cfg.logger.log.debug('macroclass_list: %s' % str(macroclass_list))
        # add spectral signatures and ROIs
        if self.signature_catalog.table is None:
            signatures = []
        else:
            signatures = self.signature_catalog.table.signature_id.tolist()
        class_name_list = []
        for signature in signatures:
            if signature != 'N/A':
                signature_array = self.signature_catalog.table[
                    self.signature_catalog.table['signature_id'] == signature]
                macroclass_id = signature_array.macroclass_id[0]
                class_id = signature_array.class_id[0]
                class_name = signature_array.class_name[0]
                class_name_list.append(class_name)
                selected = signature_array.selected[0]
                geometry_check = signature_array.geometry[0]
                signature_check = signature_array.signature[0]
                color = signature_array.color[0]
                if signature_check == 1 and geometry_check == 1:
                    type_info = cfg.roi_and_signature_type
                elif geometry_check == 1:
                    type_info = cfg.roi_type
                elif signature_check == 1:
                    type_info = cfg.signature_type
                else:
                    type_info = ''
                    cfg.logger.log.error('type_info empty')
                # replace for checkbox state
                if selected == 1:
                    selected = 2
                self.add_class_tree_item(
                    macroclass_id=macroclass_id, class_id=class_id,
                    class_info=class_name, type_info=type_info,
                    signature_id=signature, color=color,
                    checkbox_state=selected
                )
        cfg.logger.log.debug('class_name_list: %s' % str(class_name_list))
        self.tree.show()
        self.tree.setSortingEnabled(True)
        self.tree.blockSignals(False)
        # info completer
        macroclass_info_completer(macroclass_list)
        # the ROIs take the color of their class on the map
        try:
            if self.layer is not None:
                cfg.util_qgis.training_symbol(
                    self.layer,
                    self.signature_catalog.macroclasses_color_string,
                    self.signature_catalog.macroclass_field
                )
        except Exception as err:
            cfg.logger.log.error(str(err))
        cfg.scp_training = self
        update_create_button()
        return self.tree

    # add signature item
    def add_class_tree_item(
            self, macroclass_id, class_id, class_info,
            type_info, signature_id, color=None, checkbox_state=None
    ):
        self.class_dock_tree[str(signature_id)] = QTreeWidgetItem()
        try:
            self.macroclass_dock_tree[macroclass_id].addChild(
                self.class_dock_tree[str(signature_id)]
            )
        except Exception as err:
            cfg.logger.log.error(str(err))
            self.add_macroclass_tree_item(macroclass=macroclass_id,
                                          macroclass_info='')
        self.class_dock_tree[str(signature_id)].setFlags(
            Qt.ItemFlag.ItemIsEditable | Qt.ItemFlag.ItemIsEnabled |
            Qt.ItemFlag.ItemIsUserCheckable |
            Qt.ItemFlag.ItemIsSelectable | Qt.ItemFlag.ItemIsDragEnabled
        )
        if checkbox_state is not None:
            self.class_dock_tree[str(signature_id)].setCheckState(
                0, cfg.util_qt.check_state_from_value(int(checkbox_state))
            )
        self.class_dock_tree[str(signature_id)].setData(
            0, 0, int(macroclass_id)
        )
        self.class_dock_tree[str(signature_id)].setData(1, 0, int(class_id))
        self.class_dock_tree[str(signature_id)].setData(2, 0, str(class_info))
        self.class_dock_tree[str(signature_id)].setData(3, 0, str(type_info))
        self.class_dock_tree[str(signature_id)].setData(
            5, 0, str(signature_id)
        )
        if color is not None and not cfg.simplified:
            self.class_dock_tree[str(signature_id)].setBackground(
                4, QColor(color)
            )

    # add macroclass item
    def add_macroclass_tree_item(
            self, macroclass, macroclass_info, color=None, checkbox_state=None
    ):
        row = self.tree.topLevelItemCount()
        self.macroclass_dock_tree[macroclass] = QTreeWidgetItem(row)
        self.tree.addTopLevelItem(self.macroclass_dock_tree[macroclass])
        self.macroclass_dock_tree[macroclass].setFlags(
            Qt.ItemFlag.ItemIsEditable | Qt.ItemFlag.ItemIsEnabled |
            Qt.ItemFlag.ItemIsSelectable | Qt.ItemFlag.ItemIsDropEnabled
        )
        self.macroclass_dock_tree[macroclass].setExpanded(True)
        self.macroclass_dock_tree[macroclass].setData(
            0, 0, int(macroclass)
        )
        self.macroclass_dock_tree[macroclass].setData(
            2, 0, str(macroclass_info)
        )
        self.macroclass_dock_tree[macroclass].setData(
            5, 0, int(macroclass)
        )
        font = QFont()
        font.setBold(True)
        self.macroclass_dock_tree[macroclass].setFont(0, font)
        self.macroclass_dock_tree[macroclass].setFont(2, font)
        if checkbox_state is not None:
            self.macroclass_dock_tree[macroclass].setCheckState(
                0, cfg.util_qt.check_state_from_value(checkbox_state)
            )
        if color is not None:
            self.macroclass_dock_tree[macroclass].setBackground(
                4, QColor(color)
            )

    # clear tree
    # noinspection PyUnresolvedReferences,PyTypeChecker
    def clear_tree(self, tree=None):
        cfg.logger.log.debug('clear_tree')
        self.class_dock_tree = {}
        self.macroclass_dock_tree = {}
        if tree is None:
            order = 0
            sorter = Qt.SortOrder.AscendingOrder
        else:
            order = tree.header().sortIndicatorOrder()
            sorter = tree.header().sortIndicatorSection()
            tree.deleteLater()
        cfg.dock_class_simpl_dlg.ui.signature_list_treeWidget = (
            QTreeWidget(cfg.dock_class_simpl_dlg.ui.sig_widget)
        )
        tree_widget = cfg.dock_class_simpl_dlg.ui.signature_list_treeWidget
        tree_widget.setEditTriggers(
            QAbstractItemView.EditTrigger.AnyKeyPressed
            | QAbstractItemView.EditTrigger.SelectedClicked
        )
        tree_widget.setAlternatingRowColors(True)
        tree_widget.setSelectionMode(
            QAbstractItemView.SelectionMode.MultiSelection
        )
        tree_widget.setIndentation(5)
        tree_widget.setExpandsOnDoubleClick(False)
        tree_widget.setObjectName('signature_list_treeWidget')
        tree_widget.setSortingEnabled(True)
        cfg.dock_class_simpl_dlg.ui.sig_gridLayout.addWidget(tree_widget,
                                                             1, 1, 1, 1)
        tree_widget.headerItem().setText(
            0, QApplication.translate('semiautomaticclassificationplugin',
                                      'Class')
        )
        tree_widget.headerItem().setText(
            1, QApplication.translate('semiautomaticclassificationplugin',
                                      'C ID')
        )
        tree_widget.headerItem().setText(
            2, QApplication.translate('semiautomaticclassificationplugin',
                                      'Name')
        )
        tree_widget.headerItem().setText(
            3, QApplication.translate('semiautomaticclassificationplugin',
                                      'Type')
        )
        tree_widget.headerItem().setText(
            4, QApplication.translate('semiautomaticclassificationplugin',
                                      'Color')
        )
        tree_widget.headerItem().setText(5, 'signature_id')
        # tree list
        tree_widget.header().hideSection(5)
        tree_widget.header().hideSection(1)
        tree_widget.header().hideSection(3)
        tree_widget.header().setSortIndicator(order, sorter)
        cfg.util_qt.set_tree_column_width_list(
            tree_widget, [[0, 60], [1, 30], [2, 260], [3, 40], [4, 30]]
        )
        # every column can be resized by hand; the last one (color) takes
        # the remaining width
        tree_widget.header().setSectionResizeMode(
            2, QHeaderView.ResizeMode.Interactive
        )
        tree_widget.header().setStretchLastSection(True)
        # connect to edited cell
        tree_widget.itemChanged.connect(self.edited_cell_tree)
        tree_widget.itemSelectionChanged.connect(select_class_from_tree)
        # connect to signature list double click
        tree_widget.itemDoubleClicked.connect(self.signature_tree_double_click)
        #  context menu
        tree_widget.setContextMenuPolicy(
            Qt.ContextMenuPolicy.CustomContextMenu)
        tree_widget.customContextMenuRequested.connect(context_menu)
        return tree_widget

    # edit macroclass value
    def edit_macroclass(self, macroclass_value):
        ids = self.get_highlighted_ids()
        for signature_id in ids:
            # set macroclass in table
            old_value = self.signature_catalog.table.macroclass_id[
                self.signature_catalog.table['signature_id'] == signature_id
                ]
            self.signature_catalog.table.macroclass_id[
                self.signature_catalog.table[
                    'signature_id'] == signature_id] = macroclass_value
            # add macroclass in dictionary
            if macroclass_value not in self.signature_catalog.macroclasses:
                self.signature_catalog.macroclasses[macroclass_value] = (
                    'macroclass'
                )
                macroclass_color = (
                    cfg.rs.shared_tools.random_color()
                )
                self.signature_catalog.macroclasses_color_string[
                    macroclass_value] = macroclass_color
            # check if isolated macroclass
            check_id = self.signature_catalog.table.macroclass_id[
                self.signature_catalog.table[
                    'macroclass_id'] == old_value]
            if len(check_id) == 0:
                try:
                    del self.signature_catalog.macroclasses[
                        old_value]
                    del self.macroclass_dock_tree[old_value]
                    cat = self.signature_catalog
                    del cat.macroclasses_color_string[old_value]
                except Exception as err:
                    cfg.log_exception(err)
            # set macroclass in geometry
            expression = '"%s" = \'%s\'' % (
                cfg.rs.configurations.uid_field_name, signature_id
            )
            self.edit_vector(
                expression=expression, field_name='macroclass_id',
                value=macroclass_value
            )

    # edited cell
    def edited_cell_tree(self, item, column):
        table = cfg.dock_class_simpl_dlg.ui.signature_list_treeWidget
        table.setSortingEnabled(False)
        table.blockSignals(True)
        reload = False
        # items
        try:
            signature_id = list(self.class_dock_tree.keys())[
                list(self.class_dock_tree.values()).index(item)]
            macroclass_id = False
        except Exception as err:
            cfg.log_exception(err)
            try:
                macroclass_id = list(self.macroclass_dock_tree.keys())[
                    list(self.macroclass_dock_tree.values()).index(item)]
                signature_id = False
            except Exception as err:
                cfg.logger.log.error(str(err))
                self.roi_signature_table_tree()
                return
        # item value
        value = item.text(column)
        cfg.logger.log.debug(
            'edited_cell_tree column: %s; value: %s'
            % (str(column), str(value))
        )
        cfg.logger.log.debug(
            'signature_id: %s; macroclass_id: %s'
            % (str(signature_id), str(macroclass_id))
        )
        # macroclass column
        if column == 0:
            # signature item
            if signature_id is not False:
                # get old value from table
                old_value = self.signature_catalog.table[
                    self.signature_catalog.table[
                        'signature_id'] == signature_id].macroclass_id[0]
                try:
                    value = int(value)
                except Exception as err:
                    cfg.log_exception(err)
                    item.setData(column, old_value)
                    value = old_value
                if old_value != value:
                    if value < 0:
                        item.setData(column, old_value)
                    else:
                        # set macroclass in table
                        self.signature_catalog.table.macroclass_id[
                            self.signature_catalog.table[
                                'signature_id'] == signature_id] = value
                        # add macroclass in dictionary
                        if value not in self.signature_catalog.macroclasses:
                            self.signature_catalog.macroclasses[value] = (
                                'macroclass'
                            )
                            macroclass_color = (
                                cfg.rs.shared_tools.random_color()
                            )
                            self.signature_catalog.macroclasses_color_string[
                                value] = macroclass_color
                        # check if isolated macroclass
                        check_id = self.signature_catalog.table.macroclass_id[
                            self.signature_catalog.table[
                                'macroclass_id'] == old_value]
                        if len(check_id) == 0:
                            try:
                                del self.signature_catalog.macroclasses[
                                    old_value]
                                del self.macroclass_dock_tree[old_value]
                                cat = self.signature_catalog
                                del cat.macroclasses_color_string[old_value]
                            except Exception as err:
                                cfg.log_exception(err)
                        # set macroclass in geometry
                        expression = '"%s" = \'%s\'' % (
                            cfg.rs.configurations.uid_field_name, signature_id
                        )
                        self.edit_vector(
                            expression=expression, field_name='macroclass_id',
                            value=value
                        )
                # set selected in table
                checked = item.checkState(0)
                if checked == 2:
                    self.signature_catalog.table.selected[
                        self.signature_catalog.table[
                            'signature_id'] == signature_id] = 1
                else:
                    self.signature_catalog.table.selected[
                        self.signature_catalog.table[
                            'signature_id'] == signature_id] = 0
                reload = True
            # macroclass item
            elif macroclass_id is not False:
                # get old value from table
                old_value = macroclass_id
                try:
                    value = int(value)
                except Exception as err:
                    cfg.log_exception(err)
                    item.setData(column, old_value)
                    value = old_value
                if old_value != value:
                    if value < 0:
                        item.setData(column, old_value)
                        value = old_value
                    # add macroclass in dictionary
                    if value not in self.signature_catalog.macroclasses:
                        self.signature_catalog.macroclasses[value] = (
                            'macroclass'
                        )
                        macroclass_color = cfg.rs.shared_tools.random_color()
                        self.signature_catalog.macroclasses_color_string[
                            value] = macroclass_color
                    # change signature macroclass
                    self.signature_catalog.table.macroclass_id[
                        self.signature_catalog.table[
                            'macroclass_id'] == old_value] = value
                    # check if isolated macroclass
                    check_id = self.signature_catalog.table.macroclass_id[
                        self.signature_catalog.table[
                            'macroclass_id'] == old_value]
                    if len(check_id) == 0:
                        try:
                            del self.signature_catalog.macroclasses[
                                old_value]
                            del self.macroclass_dock_tree[old_value]
                            cat = self.signature_catalog
                            del cat.macroclasses_color_string[old_value]
                        except Exception as err:
                            cfg.log_exception(err)
                    # set macroclass in geometry
                    expression = '"%s" = \'%s\'' % (
                        'macroclass_id', old_value
                    )
                    self.edit_vector(
                        expression=expression, field_name='macroclass_id',
                        value=value
                    )
                reload = True
            else:
                reload = True
        # class column
        elif column == 1:
            # signature item
            if signature_id is not False:
                # get old value from table
                old_value = self.signature_catalog.table[
                    self.signature_catalog.table[
                        'signature_id'] == signature_id].class_id[0]
                try:
                    value = int(value)
                except Exception as err:
                    cfg.log_exception(err)
                    item.setData(column, old_value)
                    value = old_value
                if old_value != value:
                    if value < 0:
                        item.setData(column, old_value)
                    else:
                        # set class in table
                        self.signature_catalog.table.class_id[
                            self.signature_catalog.table[
                                'signature_id'] == signature_id] = value
                        # set class in geometry
                        expression = '"%s" = \'%s\'' % (
                            cfg.rs.configurations.uid_field_name, signature_id
                        )
                        self.edit_vector(
                            expression=expression, field_name='class_id',
                            value=value
                        )
                # set selected in table
                checked = item.checkState(0)
                if checked == 2:
                    self.signature_catalog.table.selected[
                        self.signature_catalog.table[
                            'signature_id'] == signature_id] = 1
                else:
                    self.signature_catalog.table.selected[
                        self.signature_catalog.table[
                            'signature_id'] == signature_id] = 0
                reload = True
        # info column
        elif column == 2:
            # signature item
            if signature_id is not False:
                # set class in table
                self.signature_catalog.table.class_name[
                    self.signature_catalog.table[
                        'signature_id'] == signature_id] = str(value)
            # macroclass item
            elif macroclass_id is not False:
                self.signature_catalog.macroclasses[
                    macroclass_id] = str(value)
        # type column
        elif column == 3:
            item.setData(column, '')
        # color column
        elif column == 4:
            item.setData(column, '')
            table.clearSelection()
        table.setSortingEnabled(True)
        table.blockSignals(False)
        if reload:
            self.roi_signature_table_tree()
        else:
            # info completer
            macroclass_info = self.signature_catalog.macroclasses.values()
            macroclass_info_completer(macroclass_info)

    # signature table double click
    def signature_tree_double_click(self, item, column):
        table = cfg.dock_class_simpl_dlg.ui.signature_list_treeWidget
        table.setSortingEnabled(False)
        table.blockSignals(True)
        reload = False
        # items
        try:
            signature_id = list(self.class_dock_tree.keys())[
                list(self.class_dock_tree.values()).index(item)]
            macroclass_id = False
        except Exception as err:
            cfg.log_exception(err)
            macroclass_id = list(self.macroclass_dock_tree.keys())[
                list(self.macroclass_dock_tree.values()).index(item)]
            signature_id = False
        cfg.logger.log.debug(
            'signature_id: %s; macroclass_id: %s'
            % (str(signature_id), str(macroclass_id))
        )
        if column == 0 or column == 1 or column == 2 or column == 3:
            if macroclass_id is not False:
                item.setExpanded(not item.isExpanded())
            elif column == 2:
                expression = '"%s" = \'%s\' or ' % (
                    cfg.rs.configurations.uid_field_name, signature_id
                )
                expression = expression[:-4]
                cfg.logger.log.debug(
                    'zoom to expression: %s' % (str(expression))
                    )
                zoom_to_roi_polygons(expression)
        # color column
        elif column == 4:
            if macroclass_id is not False:
                color = cfg.util_qt.select_color()
                if color is not None:
                    self.signature_catalog.macroclasses_color_string[
                        macroclass_id] = color.toRgb().name()
                    reload = True
        table.setSortingEnabled(True)
        table.blockSignals(False)
        if reload:
            self.roi_signature_table_tree()

    # select all signatures
    def select_all_signatures(self, check=None, selected=None):
        # select all
        if check is True:
            self.all_items_set_state(1, selected)
        # unselect all
        else:
            self.all_items_set_state(0, selected)

    # set all items to state 0 or 2
    def all_items_set_state(self, value, only_selected=None):
        tree = cfg.dock_class_simpl_dlg.ui.signature_list_treeWidget
        if only_selected is False:
            # set same state for all
            self.signature_catalog.table.selected[
                self.signature_catalog.table[
                    'signature_id'] != '0'] = value
        else:
            for row in tree.selectedItems():
                # classes
                if len(row.text(1)) > 0:
                    signature = row.text(5)
                    # set selected
                    # noinspection PyUnresolvedReferences
                    self.signature_catalog.table.selected[
                        self.signature_catalog.table[
                            'signature_id'] == signature] = value
                # macroclasses
                else:
                    count = row.childCount()
                    for selected_row in range(0, count):
                        signature = row.child(selected_row).text(5)
                        # set selected
                        # noinspection PyUnresolvedReferences
                        self.signature_catalog.table.selected[
                            self.signature_catalog.table[
                                'signature_id'] == signature] = value
        self.roi_signature_table_tree()

    # change color
    def change_color(self, color):
        tree = cfg.dock_class_simpl_dlg.ui.signature_list_treeWidget
        if len(tree.selectedItems()) > 0:
            for item in tree.selectedItems():
                try:
                    signature_id = list(self.class_dock_tree.keys())[
                        list(self.class_dock_tree.values()).index(item)]
                    macroclass_id = False
                except Exception as err:
                    cfg.log_exception(err)
                    macroclass_id = list(self.macroclass_dock_tree.keys())[
                        list(self.macroclass_dock_tree.values()).index(item)]
                    signature_id = False
                # set color in table
                # signature item
                if signature_id is not False:
                    # set color in table
                    self.signature_catalog.table.color[
                        self.signature_catalog.table[
                            'signature_id'] == signature_id] = str(
                        color.toRgb().name()
                    )
                # macroclass item
                elif macroclass_id is not False:
                    self.signature_catalog.macroclasses_color_string[
                        macroclass_id] = color.toRgb().name()
        self.roi_signature_table_tree()

    # add signature
    def add_spectral_signature_to_catalog(
            self, values, wavelengths, standard_deviations,
            macroclass_id=None, macroclass_name=None, class_id=None,
            class_name=None
    ):
        color_string = cfg.rs.shared_tools.random_color()
        unit = self.signature_catalog.bandset.get_wavelength_units()[0]
        if macroclass_id is None:
            macroclass_id = cfg.project_registry[cfg.reg_roi_macroclass_id]
        if macroclass_name is None:
            macroclass_name = cfg.project_registry[cfg.reg_roi_macroclass_name]
        if class_id is None:
            class_id = int(cfg.project_registry[cfg.reg_roi_class_id])
        if class_name is None:
            class_name = cfg.project_registry[cfg.reg_roi_class_name]
        value_list = []
        wavelength_list = []
        standard_deviation_list = []
        bandset_wavelength = self.signature_catalog.bandset.bands['wavelength']
        wavelength = numpy.array(wavelengths)
        for b in bandset_wavelength.tolist():
            arg_min = numpy.abs(wavelength - b).argmin()
            wavelength_list.append(b)
            value_list.append(values[arg_min])
            standard_deviation_list.append(standard_deviations[arg_min])
        self.signature_catalog.add_spectral_signature(
            value_list=value_list, macroclass_id=macroclass_id,
            class_id=class_id, macroclass_name=macroclass_name,
            class_name=class_name, wavelength_list=wavelength_list,
            standard_deviation_list=standard_deviation_list, geometry=0,
            signature=1, color_string=color_string, pixel_count=0,
            unit=unit
        )
        self.roi_signature_table_tree()

    # delete highlighted signatures
    def delete_selected_signatures(self):
        ids = self.get_highlighted_ids()
        for signature in ids:
            self.signature_catalog.remove_signature_by_id(
                signature_id=signature
            )

    # merge highlighted signatures
    def merge_selected_signatures(self):
        ids = self.get_highlighted_ids()
        random_color = cfg.rs.shared_tools.random_color()
        try:
            self.signature_catalog.merge_signatures_by_id(
                signature_id_list=ids, calculate_signature=True,
                macroclass_id=int(
                    cfg.project_registry[cfg.reg_roi_macroclass_id]
                ),
                class_id=int(cfg.project_registry[cfg.reg_roi_class_id]),
                macroclass_name=cfg.project_registry[
                    cfg.reg_roi_macroclass_name
                ],
                class_name=cfg.project_registry[cfg.reg_roi_class_name],
                color_string=random_color
            )
        except Exception as err:
            cfg.log_exception(err)
            cfg.mx.msg_err_6()
            cfg.logger.log.error('signature ids: %s' % (str(ids)))

    # import spectral signature file
    def import_file(self, file_path):
        self.signature_catalog.import_file(file_path=file_path)
        self.roi_signature_table_tree()

    # import spectral signature file old version
    def import_scp_file(self, scp_file_path):
        with zipfile.ZipFile(scp_file_path) as open_file:
            for file_name in open_file.namelist():
                if file_name.endswith('.gpkg'):
                    unzip_file = open_file.open(file_name)
                    file_path = (
                        cfg.rs.configurations.temp.temporary_file_path(
                            name_suffix='.gpkg'
                        )
                    )
                    try:
                        unzip_temp_text = open(file_path, 'wb')
                        with unzip_file, unzip_temp_text:
                            # noinspection PyTypeChecker
                            shutil.copyfileobj(unzip_file, unzip_temp_text)
                        unzip_temp_text.close()
                    except Exception as err:
                        cfg.log_exception(err)
                    break
        self.signature_catalog.import_vector(
            file_path=file_path,
            macroclass_field='MC_ID',
            macroclass_name_field='MC_name',
            class_field='C_ID', class_name_field='C_name',
            calculate_signature=True
        )
        self.roi_signature_table_tree()

    # import csv file to catalog
    def import_csv_file(self, file_path):
        random_color = cfg.rs.shared_tools.random_color()
        try:
            self.signature_catalog.import_spectral_signature_csv(
                csv_path=file_path,
                macroclass_id=int(
                    cfg.project_registry[cfg.reg_roi_macroclass_id]
                ),
                class_id=int(cfg.project_registry[cfg.reg_roi_class_id]),
                macroclass_name=cfg.project_registry[
                    cfg.reg_roi_macroclass_name],
                class_name=cfg.project_registry[cfg.reg_roi_class_name],
                color_string=random_color
            )
            self.roi_signature_table_tree()
        except Exception as err:
            cfg.log_exception(err)
            cfg.mx.msg_err_6()
            cfg.logger.log.error('import_csv_file: %s' % (str(file_path)))

    # import vector file
    def import_vector(
            self, file_path, macroclass_field, macroclass_name_field,
            class_field, class_name_field, calculate_signature
    ):
        self.signature_catalog.import_vector(
            file_path=file_path, macroclass_field=macroclass_field,
            macroclass_name_field=macroclass_name_field,
            class_field=class_field, class_name_field=class_name_field,
            calculate_signature=calculate_signature
        )
        self.roi_signature_table_tree()

    # calculate signature of highlighted signatures
    def calculate_signature_of_selected_signatures(self):
        ids = self.get_highlighted_ids()
        for _id in ids:
            signature_array = self.signature_catalog.table[
                self.signature_catalog.table['signature_id'] == _id]
            if len(signature_array.geometry) > 0:
                geometry_check = signature_array.geometry[0]
            else:
                geometry_check = 0
            if geometry_check == 1:
                macroclass_id = signature_array.macroclass_id[0]
                class_id = signature_array.class_id[0]
                class_name = signature_array.class_name[0]
                color = signature_array.color[0]
                macroclass_name = self.signature_catalog.macroclasses[
                    macroclass_id
                ]
                try:
                    # calculate signature as merging one ROI
                    self.signature_catalog.merge_signatures_by_id(
                        signature_id_list=[_id], calculate_signature=True,
                        macroclass_id=macroclass_id, class_id=class_id,
                        macroclass_name=macroclass_name, class_name=class_name,
                        color_string=color
                    )
                    # remove original signature
                    self.signature_catalog.remove_signature_by_id(
                        signature_id=_id
                    )
                except Exception as err:
                    cfg.mx.msg_err_6()
                    cfg.logger.log.error('signature id: %s; %s'
                                         % (str(_id), str(err)))

    # get highlighted IDs
    def get_highlighted_ids(self, select_all=None, signatures=None):
        tree = cfg.dock_class_simpl_dlg.ui.signature_list_treeWidget
        if select_all is True:
            # get only signature
            if signatures is True:
                ids = self.signature_catalog.table.signature_id[
                    self.signature_catalog.table['signature'] == 1
                    ].tolist()
            else:
                ids = self.signature_catalog.table.signature_id.tolist()
        else:
            ids = []
            for row in tree.selectedItems():
                # classes
                if len(row.text(1)) > 0:
                    signature = row.text(5)
                    # set selected
                    # noinspection PyUnresolvedReferences
                    ids.append(
                        self.signature_catalog.table.signature_id[
                            self.signature_catalog.table[
                                'signature_id'] == signature][0].item()
                    )
                # macroclasses
                else:
                    count = row.childCount()
                    for selected_row in range(0, count):
                        signature = row.child(selected_row).text(5)
                        # set selected
                        # noinspection PyUnresolvedReferences
                        ids.append(
                            self.signature_catalog.table.signature_id[
                                self.signature_catalog.table[
                                    'signature_id'] == signature][0].item()
                        )
        cfg.logger.log.debug('get_highlighted_ids: %s' % (str(ids)))
        return ids

    # collapse menu
    def collapse(self):
        if self.collapse_tree:
            tree = cfg.dock_class_simpl_dlg.ui.signature_list_treeWidget
            tree.collapseAll()
            self.collapse_tree = False
        else:
            tree = cfg.dock_class_simpl_dlg.ui.signature_list_treeWidget
            tree.expandAll()
            self.collapse_tree = True
