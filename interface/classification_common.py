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
"""Classification: helpers shared by the classification modules."""


cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])


def reset_preview():
    # reset classifier
    cfg.classifier_preview = None

# apply symbology to classification
def apply_class_symbology(classification_raster, macroclass):
    value_name, value_color = cfg.scp_dock.export_symbology(macroclass)
    cfg.utils.classification_raster_symbol(
        classification_layer=classification_raster,
        value_name_dictionary=value_name, value_color_dictionary=value_color
    )

def _missing_package(classifier_name):
    """ Name of the optional Python package that the algorithm needs and that
    is not installed (scikit-learn for random forest, SVM and neural network,
    PyTorch for the pytorch and pretrained models), or None. """
    frameworks = cfg.rs.configurations.class_framework_dict
    configurations = cfg.rs.configurations
    needs = None
    if classifier_name in frameworks[configurations.scikit_framework]:
        needs = ('scikit-learn', 'sklearn')
    elif (classifier_name in frameworks[configurations.pytorch_framework]
          or classifier_name in frameworks[configurations.pretrained_framework]
          or classifier_name in frameworks[
              configurations.segmentation_framework]):
        needs = ('PyTorch', 'torch')
    if needs is None:
        return None
    try:
        __import__(needs[1])
    except Exception as err:
        cfg.log_exception(err)
        return needs[0]
    return None
