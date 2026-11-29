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
"""Classification: command of the script (set script button)."""

from .classification_script_steps import (
    _read_common_options,
    _read_algorithm_options,
    _read_band_paths,
    _read_training_path,
    _build_session_line,
    _build_command,
    _write_batch_text,
)

cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])


# set script button
def set_script():
    output_path = 'output_path'
    macroclass = classifier_name = threshold = signature_raster = None
    cross_validation = input_normalization = load_classifier = None
    class_weight = find_best_estimator = rf_max_features = None
    rf_number_trees = rf_min_samples_split = svm_c = svm_gamma = None
    svm_kernel = mlp_training_portion = mlp_alpha = None
    mlp_learning_rate_init = mlp_max_iter = mlp_batch_size = None
    mlp_activation = mlp_hidden_layer_sizes = classification_confidence = None
    bandset_number = cfg.dialog.ui.band_set_comb_spinBox_12.value()
    bandset_x = cfg.bandset_catalog.get_bandset_by_number(bandset_number)
    if bandset_x is not None:
        (macroclass, input_normalization, load_classifier,
         classifier_name) = _read_common_options()
        (classifier_name, threshold, signature_raster, cross_validation,
         class_weight, find_best_estimator, rf_max_features,
         rf_number_trees, rf_min_samples_split, svm_c, svm_gamma,
         svm_kernel, mlp_training_portion, mlp_alpha,
         mlp_learning_rate_init, mlp_max_iter, mlp_batch_size,
         mlp_activation, mlp_hidden_layer_sizes,
         classification_confidence) = _read_algorithm_options(classifier_name)
        paths = _read_band_paths(bandset_x)
    else:
        paths = '[]'
    training_path = _read_training_path()
    session = _build_session_line()
    command = _build_command(
        paths, output_path, training_path, macroclass, classifier_name,
        threshold, signature_raster, cross_validation, input_normalization,
        load_classifier, class_weight, find_best_estimator, rf_max_features,
        rf_number_trees, rf_min_samples_split, svm_c, svm_gamma, svm_kernel,
        mlp_training_portion, mlp_alpha, mlp_learning_rate_init,
        mlp_max_iter, mlp_batch_size, mlp_activation,
        mlp_hidden_layer_sizes, classification_confidence
    )
    _write_batch_text(session, command)
