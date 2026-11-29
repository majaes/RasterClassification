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
"""Classification.

This tool allows for classification of band set.

The code is split in the classification_* modules; the names are re-exported
here because the rest of the plugin uses them as attributes of this module.
"""

from copy import deepcopy
import ast

# import the PyQt libraries
from qgis.PyQt.QtGui import QIcon, QPixmap, QCursor
from qgis.PyQt.QtWidgets import QApplication
from qgis.core import Qgis
from ..core.language import tr
from ..core import dock_progress
from .classification_common import (
    reset_preview,
    apply_class_symbology,
    _missing_package,
)
from .classification_options import (
    macroclass_radio,
    class_radio,
    z_scaling_radio,
    linear_scaling_radio,
    changed_tab,
    open_classifier,
    pretrained_model_info,
    pretrained_model_info_2,
    pretrained_model_info_3,
    add_pretrained_model_info_to_combo,
    add_pretrained_segmentation_info_to_combo,
    order_bandset_pretrained_sentinel_2,
    order_bandset_pretrained_sentinel_2_rgb8,
    order_bandset_pretrained_sentinel_2_rgb,
    order_bandset_pretrained_landsat89,
)
from .classification_actions import (
    run_classification_action,
    run_classification_action_simplified,
    save_classifier_action,
)
from .classification_run import (
    run_classifier,
)
from .classification_preview import (
    create_preview,
    _previous_tool,
    preview_button_clicked,
    map_tool_changed,
    pointer_classification_preview_active,
    pointer_left_click,
    pointer_right_click,
)
from .classification_script import (
    set_script,
)

cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])

__all__ = [
    'deepcopy',
    'ast',
    'QIcon',
    'QPixmap',
    'QCursor',
    'QApplication',
    'Qgis',
    'tr',
    'dock_progress',
    'cfg',
    'reset_preview',
    'apply_class_symbology',
    '_missing_package',
    'macroclass_radio',
    'class_radio',
    'z_scaling_radio',
    'linear_scaling_radio',
    'changed_tab',
    'open_classifier',
    'pretrained_model_info',
    'pretrained_model_info_2',
    'pretrained_model_info_3',
    'add_pretrained_model_info_to_combo',
    'add_pretrained_segmentation_info_to_combo',
    'order_bandset_pretrained_sentinel_2',
    'order_bandset_pretrained_sentinel_2_rgb8',
    'order_bandset_pretrained_sentinel_2_rgb',
    'order_bandset_pretrained_landsat89',
    'run_classification_action',
    'run_classification_action_simplified',
    'save_classifier_action',
    'run_classifier',
    'create_preview',
    '_previous_tool',
    'preview_button_clicked',
    'map_tool_changed',
    'pointer_classification_preview_active',
    'pointer_left_click',
    'pointer_right_click',
    'set_script',
]
