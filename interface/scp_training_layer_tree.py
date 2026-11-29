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



from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QColor, QFont
from qgis.PyQt.QtWidgets import (
    QTreeWidget, QTreeWidgetItem, QAbstractItemView, QApplication, QHeaderView
)

cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])

from .scp_common import (
    macroclass_info_completer, update_create_button,
    select_class_from_tree
)
from .scp_menus import context_menu



""" TrainingLayerTreeMixin """


class TrainingLayerTreeMixin:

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
