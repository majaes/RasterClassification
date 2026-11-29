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
"""Classification: the classifier run."""

from .classification_settings import read_algorithm_settings
from .classification_run_steps import (
    _choose_output_path, _complete_output_path, _read_load_classifier,
    _read_classifier_name, _read_macroclass_normalization,
    _read_signature_catalog, _resolve_pretrained, _log_run_settings,
    _get_bandset, _refuse_missing_package, _order_pretrained_bandset,
    _build_preview_bandset, _prepare_preview_classifier,
    _run_band_classification, _load_output
)

cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])


# perform classification
# noinspection PyTypeChecker
def run_classifier(
        save_classifier=None, preview_point=None,
        classification_confidence=None, simplified=None
):
    threshold = False
    signature_raster = False
    cross_validation = True
    find_best_estimator = False
    if classification_confidence is None:
        classification_confidence = False
    input_normalization = load_classifier = class_weight = None
    rf_max_features = rf_number_trees = rf_min_samples_split = svm_c = None
    svm_gamma = svm_kernel = mlp_hidden_layer_sizes = None
    mlp_training_portion = mlp_alpha = mlp_learning_rate_init = None
    mlp_max_iter = mlp_batch_size = mlp_activation = None
    additional_algorithm_name = pretrained_model_path = pretrained_model = None
    pretrained_segmentation = None
    value_name_dictionary = value_color_dictionary = None
    cfg.rs.configurations.action = True
    # if not preview ask for output file
    output_path = _choose_output_path(save_classifier, preview_point)
    if output_path is False:
        return None
    else:
        output_path = _complete_output_path(output_path)
    cfg.logger.log.info('run_classifier: %s' % output_path)
    # load classifier
    load_classifier = _read_load_classifier(load_classifier)
    bandset_number, classifier_name = _read_classifier_name(simplified)
    macroclass, input_normalization = _read_macroclass_normalization(
        input_normalization
    )
    ok, signature_catalog, save_classifier = _read_signature_catalog(
        classifier_name, save_classifier
    )
    if not ok:
        return False
    if save_classifier is True:
        only_fit = True
    else:
        only_fit = False
    (
        threshold, signature_raster, cross_validation, find_best_estimator,
        classification_confidence, class_weight, rf_max_features,
        rf_number_trees, rf_min_samples_split, svm_c, svm_gamma, svm_kernel,
        mlp_hidden_layer_sizes, mlp_training_portion, mlp_alpha,
        mlp_learning_rate_init, mlp_max_iter, mlp_batch_size, mlp_activation,
        pretrained_model, pretrained_segmentation, value_name_dictionary,
        value_color_dictionary, classifier_name
    ) = read_algorithm_settings(classifier_name, classification_confidence)
    additional_algorithm_name, classifier_name, pretrained_model_path = (
        _resolve_pretrained(
            classifier_name, pretrained_model, pretrained_segmentation,
            additional_algorithm_name, pretrained_model_path
        )
    )
    _log_run_settings(
        bandset_number, output_path, signature_catalog, macroclass,
        classifier_name, threshold, cross_validation, signature_raster,
        input_normalization, load_classifier, class_weight,
        find_best_estimator, rf_max_features, rf_number_trees,
        rf_min_samples_split, svm_c, svm_gamma, svm_kernel,
        mlp_training_portion, mlp_alpha, mlp_learning_rate_init, mlp_max_iter,
        mlp_batch_size, mlp_activation, mlp_hidden_layer_sizes,
        additional_algorithm_name, classification_confidence, only_fit,
        save_classifier
    )
    # get bandset
    bandset_x = _get_bandset(bandset_number)
    if bandset_x is None:
        return None
    if _refuse_missing_package(classifier_name):
        return None
    cfg.ui_utils.add_progress_bar()
    bandset_x = _order_pretrained_bandset(
        bandset_x, classifier_name, pretrained_model, pretrained_segmentation
    )
    # classification
    if preview_point is None:
        bandset = bandset_x
        finish_sound = True
        smtp = str(__name__)
    # classification preview
    else:
        finish_sound = False
        smtp = None
        bandset = _build_preview_bandset(
            preview_point, bandset_number, bandset_x
        )
        stop, load_classifier, only_fit, save_classifier = (
            _prepare_preview_classifier(
                load_classifier, only_fit, save_classifier, bandset_x,
                signature_catalog, macroclass, classifier_name, threshold,
                signature_raster, cross_validation, input_normalization,
                class_weight, find_best_estimator, rf_max_features,
                rf_number_trees, rf_min_samples_split, svm_c, svm_gamma,
                svm_kernel, mlp_training_portion, mlp_alpha,
                mlp_learning_rate_init, mlp_max_iter, mlp_batch_size,
                mlp_activation, mlp_hidden_layer_sizes,
                classification_confidence, additional_algorithm_name,
                pretrained_model_path, smtp, finish_sound
            )
        )
        if stop:
            return None
    # run classification
    output = _run_band_classification(
        bandset, output_path, signature_catalog, macroclass, classifier_name,
        threshold, signature_raster, cross_validation, input_normalization,
        load_classifier, class_weight, find_best_estimator, rf_max_features,
        rf_number_trees, rf_min_samples_split, svm_c, svm_gamma, svm_kernel,
        mlp_training_portion, mlp_alpha, mlp_learning_rate_init, mlp_max_iter,
        mlp_batch_size, mlp_activation, mlp_hidden_layer_sizes,
        classification_confidence, additional_algorithm_name,
        pretrained_model_path, only_fit, save_classifier
    )
    failed = _load_output(
        output, save_classifier, preview_point, pretrained_segmentation,
        value_name_dictionary, value_color_dictionary, macroclass
    )
    cfg.ui_utils.remove_progress_bar(smtp=smtp, sound=finish_sound,
                                     failed=failed)
    return output
