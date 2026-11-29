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



from qgis.PyQt.QtWidgets import QCompleter
from qgis.core import Qgis

cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])
from ..core.language import tr


# zoom to clicked ROI
def zoom_to_roi_polygons(expression):
    if cfg.scp_training is not None:
        cfg.map_canvas.setRenderFlag(False)
        zoom_to_selected(cfg.scp_training.layer, expression)
        cfg.util_qgis.set_layer_visible(cfg.scp_training.layer, True)
        cfg.util_qgis.move_layer_to_top(cfg.scp_training.layer)
        cfg.map_canvas.setRenderFlag(True)


# Zoom to selected feature of layer
def zoom_to_selected(layer, expression):
    layer.removeSelection()
    layer.selectByExpression(expression)
    cfg.map_canvas.zoomToSelected(layer)
    layer.removeSelection()








# macroclass info completer
def macroclass_info_completer(macroclass_list):
    # class names
    completer_macroclass_name = QCompleter(macroclass_list)
    cfg.dock_class_simpl_dlg.ui.ROI_Macroclass_line.setCompleter(
        completer_macroclass_name
    )


# Create button: available only when the class does not exist yet; the
# classes are unique (by number and by name)
def update_create_button(*_args):
    try:
        ui = cfg.dock_class_simpl_dlg.ui
        name = str(ui.ROI_Macroclass_line.text()).strip()
        class_id = int(ui.ROI_Macroclass_ID_spin.value())
        enabled = bool(name)
        tip = 'Create the class (number and name) that receives the ROIs'
        catalog = None
        if cfg.scp_training is not None:
            catalog = cfg.scp_training.signature_catalog
        if catalog is not None and catalog.macroclasses:
            if class_id in catalog.macroclasses:
                enabled = False
                tip = ('The class %s already exists: change the number to '
                       'create another class' % class_id)
            elif name.casefold() in [
                    str(n).casefold() for n in catalog.macroclasses.values()]:
                enabled = False
                tip = 'This class name is already used: choose another name'
        ui.button_Save_ROI.setEnabled(enabled)
        ui.button_Save_ROI.setToolTip(tip)
    except Exception as err:
        cfg.logger.log.error(str(err))


# a class or a ROI selected in the list becomes the class of the new ROIs
def select_class_from_tree():
    try:
        tree = cfg.dock_class_simpl_dlg.ui.signature_list_treeWidget
        item = tree.currentItem()
        if item is None or not item.isSelected():
            return
        class_id = int(item.text(0))
        spin = cfg.dock_class_simpl_dlg.ui.ROI_Macroclass_ID_spin
        if spin.value() != class_id:
            spin.setValue(class_id)
        else:
            update_create_button()
    except Exception as err:
        cfg.logger.log.error(str(err))


# message of the ROI tools
def _roi_message(text, level=None):
    cfg.iface.messageBar().pushMessage(
        'Raster Classification', tr(text),
        level=Qgis.MessageLevel.Info if level is None else level, duration=8
    )
