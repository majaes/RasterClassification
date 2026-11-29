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



cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])

from qgis.PyQt.QtCore import Qt
from .scp_common import (
    zoom_to_roi_polygons, macroclass_info_completer
)



""" TrainingLayerTreeEditMixin """


class TrainingLayerTreeEditMixin:

    # edited cell
    def edited_cell_tree(self, item, column):
        table = cfg.dock_class_simpl_dlg.ui.signature_list_treeWidget
        table.setSortingEnabled(False)
        table.blockSignals(True)
        reload = False
        # items
        found, signature_id, macroclass_id = self._edited_find_item(item)
        if not found:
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
            reload = self._edited_macroclass_column(
                item, column, value, signature_id, macroclass_id
            )
        # class column
        elif column == 1:
            reload = self._edited_class_column(
                item, column, value, signature_id
            )
        # info column
        elif column == 2:
            self._edited_info_column(value, signature_id, macroclass_id)
        # type column
        elif column == 3:
            item.setData(column, Qt.ItemDataRole.DisplayRole, '')
        # color column
        elif column == 4:
            item.setData(column, Qt.ItemDataRole.DisplayRole, '')
            table.clearSelection()
        table.setSortingEnabled(True)
        table.blockSignals(False)
        if reload:
            self.roi_signature_table_tree()
        else:
            # info completer
            macroclass_info = self.signature_catalog.macroclasses.values()
            macroclass_info_completer(macroclass_info)

    # find the signature or macroclass of the edited item
    def _edited_find_item(self, item):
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
                return False, None, None
        return True, signature_id, macroclass_id

    # macroclass column
    def _edited_macroclass_column(
            self, item, column, value, signature_id, macroclass_id
    ):
        reload = False
        # signature item
        if signature_id is not False:
            self._edited_macroclass_of_signature(
                item, column, value, signature_id
            )
            reload = True
        # macroclass item
        elif macroclass_id is not False:
            self._edited_macroclass_of_macroclass(
                item, column, value, macroclass_id
            )
            reload = True
        else:
            reload = True
        return reload

    # macroclass column, signature item
    def _edited_macroclass_of_signature(
            self, item, column, value, signature_id
    ):
        # get old value from table
        old_value = self.signature_catalog.table[
            self.signature_catalog.table[
                'signature_id'] == signature_id].macroclass_id[0]
        try:
            value = int(value)
        except Exception as err:
            cfg.log_exception(err)
            item.setData(column, Qt.ItemDataRole.DisplayRole, old_value)
            value = old_value
        if old_value != value:
            if value < 0:
                item.setData(column, Qt.ItemDataRole.DisplayRole, old_value)
            else:
                self._edited_set_signature_macroclass(
                    value, old_value, signature_id
                )
        self._edited_selected_after_macroclass(item, signature_id)

    # set the macroclass of a signature in table, dictionary and geometry
    def _edited_set_signature_macroclass(
            self, value, old_value, signature_id
    ):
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

    # set selected in table (macroclass column)
    def _edited_selected_after_macroclass(self, item, signature_id):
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

    # macroclass column, macroclass item
    def _edited_macroclass_of_macroclass(
            self, item, column, value, macroclass_id
    ):
        # get old value from table
        old_value = macroclass_id
        try:
            value = int(value)
        except Exception as err:
            cfg.log_exception(err)
            item.setData(column, Qt.ItemDataRole.DisplayRole, old_value)
            value = old_value
        if old_value != value:
            if value < 0:
                item.setData(column, Qt.ItemDataRole.DisplayRole, old_value)
                value = old_value
            self._edited_change_macroclass(value, old_value)

    # change the macroclass of the signatures in table, dictionary, geometry
    def _edited_change_macroclass(self, value, old_value):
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

    # class column
    def _edited_class_column(self, item, column, value, signature_id):
        reload = False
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
                item.setData(column, Qt.ItemDataRole.DisplayRole, old_value)
                value = old_value
            if old_value != value:
                if value < 0:
                    item.setData(column, Qt.ItemDataRole.DisplayRole, old_value)
                else:
                    self._edited_set_signature_class(value, signature_id)
            self._edited_selected_after_class(item, signature_id)
            reload = True
        return reload

    # set the class of a signature in table and geometry
    def _edited_set_signature_class(self, value, signature_id):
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

    # set selected in table (class column)
    def _edited_selected_after_class(self, item, signature_id):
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

    # info column
    def _edited_info_column(self, value, signature_id, macroclass_id):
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
