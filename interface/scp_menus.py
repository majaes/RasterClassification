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



from qgis.PyQt.QtGui import QIcon, QAction
from qgis.PyQt.QtWidgets import QMenu, QApplication

cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])
from .scp_signatures import (
    calculate_signatures, merge_signatures, remove_selected_signatures,
    add_signature_to_spectral_plot
)
from .scp_common import zoom_to_roi_polygons




# properties menu
def properties_menu():
    add_signature_to_spectral_plot(1)


# collapse menu
def collapse_menu():
    cfg.scp_training.collapse()


# change macroclass menu
# noinspection PyTypeChecker
def change_macroclass_menu():
    dock_tree = cfg.dock_class_simpl_dlg.ui.signature_list_treeWidget
    if len(dock_tree.selectedItems()) > 0:
        answer = cfg.util_qt.question_box(
            QApplication.translate('semiautomaticclassificationplugin',
                                   'Change Macroclass ID'),
            QApplication.translate(
                'semiautomaticclassificationplugin',
                'Change the Macroclass ID for highlighted items to'
            )
            + ' %s ?' % str(cfg.project_registry[cfg.reg_roi_macroclass_id])
        )
        if answer is True:
            cfg.scp_training.edit_macroclass(
                cfg.project_registry[cfg.reg_roi_macroclass_id]
            )
            cfg.scp_training.roi_signature_table_tree()


# change color menu
def change_color_menu():
    color = cfg.util_qt.select_color()
    if color is not None:
        cfg.scp_training.change_color(color)


# clear selection menu
def clear_selection_menu():
    table = cfg.dock_class_simpl_dlg.ui.signature_list_treeWidget
    table.clearSelection()


# zoom to menu
def zoom_to_menu():
    ids = cfg.scp_training.get_highlighted_ids(
        select_all=False, signatures=False
    )
    expression = ''
    for _id in ids:
        expression += '"%s" = \'%s\' or ' % (
            cfg.rs.configurations.uid_field_name, _id
        )
    expression = expression[:-4]
    cfg.logger.log.debug('zoom_to_menu expression: %s' % (str(expression)))
    zoom_to_roi_polygons(expression)


# select all menu
def select_all_menu():
    checked = None
    table = cfg.dock_class_simpl_dlg.ui.signature_list_treeWidget
    if len(table.selectedItems()) > 0:
        selected = True
        items = table.selectedItems()
    else:
        selected = False
        items = []
        checked = cfg.scp_training.signature_catalog.table.selected[0]
    # get check value
    for i in items:
        # classes
        if len(i.text(1)) > 0:
            checked = i.checkState(0)
        # macroclasses
        else:
            count = i.childCount()
            for r in range(0, count):
                checked = i.child(r).checkState(0)
        break
    if checked == 2 or checked == 1:
        cfg.scp_training.select_all_signatures(check=False, selected=selected)
    elif checked == 0:
        cfg.scp_training.select_all_signatures(check=True, selected=selected)




""" Context menu """


# add item to menu
def add_menu_item(menu, function, icon_name, name, tooltip=''):
    try:
        action = QAction(
            QIcon(
                ':/plugins/raster_classification/icons/%s'
                % icon_name
            ), name, cfg.iface.mainWindow()
        )
    except Exception as err:
        cfg.log_exception(err)
        action = QAction(name, cfg.iface.mainWindow())
    action.setObjectName('action')
    action.setToolTip(tooltip)
    # noinspection PyUnresolvedReferences
    action.triggered.connect(function)
    menu.addAction(action)
    return action


# menu
# noinspection PyTypeChecker
def context_menu(event):
    menu = QMenu()
    menu.setToolTipsVisible(True)
    add_menu_item(
        menu, zoom_to_menu,
        'raster_classification_zoom_to_ROI.svg',
        QApplication.translate('semiautomaticclassificationplugin', 'Zoom to')
    )
    add_menu_item(
        menu, select_all_menu,
        'raster_classification_options.svg',
        QApplication.translate('semiautomaticclassificationplugin',
                               'Check/uncheck')
    )
    add_menu_item(
        menu, clear_selection_menu,
        'raster_classification_select_all.svg',
        QApplication.translate('semiautomaticclassificationplugin',
                               'Clear selection')
    )
    add_menu_item(
        menu, collapse_menu, 'raster_classification_docks.svg',
        QApplication.translate('semiautomaticclassificationplugin',
                               'Collapse/expand all')
    )
    menu.addSeparator()
    add_menu_item(
        menu, change_macroclass_menu,
        'raster_classification_enter.svg',
        QApplication.translate('semiautomaticclassificationplugin',
                               'Change MC ID')
    )
    add_menu_item(
        menu, change_color_menu, 'raster_classification_enter.svg',
        QApplication.translate('semiautomaticclassificationplugin',
                               'Change color')
    )
    menu.addSeparator()
    add_menu_item(
        menu, merge_signatures,
        'raster_classification_merge_sign_tool.svg',
        QApplication.translate('semiautomaticclassificationplugin',
                               'Merge items')
    )
    add_menu_item(
        menu, calculate_signatures,
        'raster_classification_add_sign_tool.svg',
        QApplication.translate('semiautomaticclassificationplugin',
                               'Calculate signatures')
    )
    add_menu_item(
        menu, remove_selected_signatures,
        'raster_classification_remove.svg',
        QApplication.translate('semiautomaticclassificationplugin',
                               'Delete items')
    )
    menu.addSeparator()
    add_menu_item(
        menu, add_signature_to_spectral_plot,
        'raster_classification_sign_tool.svg',
        QApplication.translate('semiautomaticclassificationplugin',
                               'Add to spectral plot')
    )
    add_menu_item(
        menu, properties_menu,
        'raster_classification_accuracy_tool.svg',
        QApplication.translate('semiautomaticclassificationplugin',
                               'Properties')
    )
    menu.addSeparator()
    add_menu_item(
        menu, cfg.input_interface.import_signatures_tab,
        'raster_classification_import_spectral_library.svg',
        QApplication.translate('semiautomaticclassificationplugin', 'Import')
    )
    add_menu_item(
        menu, cfg.input_interface.export_signatures_tab,
        'raster_classification_export_spectral_library.svg',
        QApplication.translate('semiautomaticclassificationplugin', 'Export')
    )
    table = cfg.dock_class_simpl_dlg.ui.signature_list_treeWidget
    menu.exec(table.mapToGlobal(event))
