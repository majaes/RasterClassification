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

# names moved to the scp_* modules are re-exported here: the rest of the
# plugin accesses them as attributes of this module
from .scp_signature_buffer import SignatureCatalogBuffer
from .scp_common import (
    zoom_to_roi_polygons, zoom_to_selected, macroclass_info_completer,
    update_create_button, select_class_from_tree, _roi_message
)
from .scp_signatures import (
    calculate_signatures, merge_signatures, remove_selected_signatures,
    export_signature_vector, export_signature_file, export_signature_as_csv,
    add_signature_to_spectral_plot, export_symbology
)
from .scp_menus import (
    properties_menu, collapse_menu, change_macroclass_menu, change_color_menu,
    clear_selection_menu, zoom_to_menu, select_all_menu, add_menu_item,
    context_menu
)
from .scp_training_layer import TrainingVectorLayer
from .scp_training_input import (
    reset_input, reset_input_dock, delete_selected_classes,
    create_training_input, import_library_file, open_training_input_file,
    open_signature_catalog_file, open_vector, import_vector
)
from .scp_roi import (
    pointer_manual_roi_active, roi_macroclass_id_value,
    roi_macroclass_name_info, add_roi_polygon_to_map, clear_scp_dock_rubber,
    save_roi_to_training, undo_saved_roi, redo_saved_roi, left_click_manual,
    right_click_manual, create_class, add_roi_to_class, _circle,
    pointer_circle_roi_active, cancel_circle_roi, left_click_circle,
    _circle_geometry, moved_circle, right_click_circle, add_part_to_roi,
    delete_last_roi
)

__all__ = [
    'SignatureCatalogBuffer',
    'TrainingVectorLayer',
    'reset_input',
    'reset_input_dock',
    'calculate_signatures',
    'merge_signatures',
    'remove_selected_signatures',
    'delete_selected_classes',
    'zoom_to_roi_polygons',
    'zoom_to_selected',
    'properties_menu',
    'collapse_menu',
    'change_macroclass_menu',
    'change_color_menu',
    'clear_selection_menu',
    'zoom_to_menu',
    'select_all_menu',
    'add_menu_item',
    'context_menu',
    'pointer_manual_roi_active',
    'roi_macroclass_id_value',
    'roi_macroclass_name_info',
    'macroclass_info_completer',
    'add_roi_polygon_to_map',
    'clear_scp_dock_rubber',
    'save_roi_to_training',
    'undo_saved_roi',
    'redo_saved_roi',
    'left_click_manual',
    'right_click_manual',
    'update_create_button',
    'select_class_from_tree',
    '_roi_message',
    'create_class',
    'add_roi_to_class',
    '_circle',
    'pointer_circle_roi_active',
    'cancel_circle_roi',
    'left_click_circle',
    '_circle_geometry',
    'moved_circle',
    'right_click_circle',
    'add_part_to_roi',
    'delete_last_roi',
    'create_training_input',
    'import_library_file',
    'open_training_input_file',
    'open_signature_catalog_file',
    'export_signature_vector',
    'export_signature_file',
    'export_signature_as_csv',
    'open_vector',
    'import_vector',
    'add_signature_to_spectral_plot',
    'export_symbology',
]
