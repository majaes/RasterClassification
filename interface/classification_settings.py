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
"""Classification: the algorithm options read from the panel."""

import ast

from ..core.language import tr

cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])


def read_algorithm_settings(classifier_name, classification_confidence):
    """Read the widgets of the chosen algorithm (same code as run_classifier).

    Returns the tuple (threshold, signature_raster, cross_validation,
    find_best_estimator, classification_confidence, class_weight,
    rf_max_features, rf_number_trees, rf_min_samples_split, svm_c, svm_gamma,
    svm_kernel, mlp_hidden_layer_sizes, mlp_training_portion, mlp_alpha,
    mlp_learning_rate_init, mlp_max_iter, mlp_batch_size, mlp_activation,
    pretrained_model, pretrained_segmentation, value_name_dictionary,
    value_color_dictionary, classifier_name).
    """
    threshold = False
    signature_raster = False
    cross_validation = True
    find_best_estimator = False
    class_weight = None
    rf_max_features = rf_number_trees = rf_min_samples_split = svm_c = None
    svm_gamma = svm_kernel = mlp_hidden_layer_sizes = None
    mlp_training_portion = mlp_alpha = mlp_learning_rate_init = None
    mlp_max_iter = mlp_batch_size = mlp_activation = None
    pretrained_model = pretrained_segmentation = None
    value_name_dictionary = value_color_dictionary = None
    # maximum likelihood
    if classifier_name == cfg.rs.configurations.maximum_likelihood:
        threshold, signature_raster, classification_confidence = (
            _read_maximum_likelihood(
                threshold, signature_raster, classification_confidence)
        )
    # minimum distance
    elif classifier_name == cfg.rs.configurations.minimum_distance:
        threshold, signature_raster, classification_confidence = (
            _read_minimum_distance(
                threshold, signature_raster, classification_confidence)
        )
    # multi layer perceptron
    elif classifier_name == cfg.rs.configurations.multi_layer_perceptron:
        (
            pretrained_model, classifier_name, find_best_estimator,
            cross_validation
        ) = _read_mlp_model(
            classifier_name, pretrained_model, find_best_estimator,
            cross_validation
        )
        (
            mlp_training_portion, mlp_learning_rate_init, mlp_alpha,
            mlp_max_iter, mlp_batch_size, mlp_activation,
            mlp_hidden_layer_sizes, classification_confidence
        ) = _read_mlp_training(classification_confidence)
    # random forest
    elif classifier_name == cfg.rs.configurations.random_forest:
        (
            pretrained_model, find_best_estimator, classifier_name,
            class_weight, cross_validation
        ) = _read_rf_model(
            classifier_name, pretrained_model, find_best_estimator,
            class_weight, cross_validation
        )
        (
            rf_number_trees, rf_min_samples_split, rf_max_features,
            classification_confidence
        ) = _read_rf_forest(rf_max_features, classification_confidence)
    # spectral angle mapping
    elif classifier_name == cfg.rs.configurations.spectral_angle_mapping:
        threshold, signature_raster, classification_confidence = (
            _read_spectral_angle_mapping(
                threshold, signature_raster, classification_confidence)
        )
    # SVM
    elif classifier_name == cfg.rs.configurations.support_vector_machine:
        (
            svm_c, svm_gamma, svm_kernel, find_best_estimator,
            cross_validation, class_weight, classification_confidence
        ) = _read_support_vector_machine(
            svm_gamma, svm_kernel, find_best_estimator, cross_validation,
            class_weight, classification_confidence
        )
    # pretrained models
    elif classifier_name == 'pretrained':
        (
            pretrained_segmentation, value_name_dictionary,
            value_color_dictionary
        ) = _read_pretrained_segmentation()
    return (
        threshold, signature_raster, cross_validation, find_best_estimator, classification_confidence,
        class_weight, rf_max_features, rf_number_trees, rf_min_samples_split, svm_c, svm_gamma,
        svm_kernel, mlp_hidden_layer_sizes, mlp_training_portion, mlp_alpha, mlp_learning_rate_init, mlp_max_iter, mlp_batch_size, mlp_activation,
        pretrained_model, pretrained_segmentation, value_name_dictionary, value_color_dictionary, classifier_name
    )


def _read_maximum_likelihood(
        threshold, signature_raster, classification_confidence
):
    if cfg.dialog.ui.single_threshold_checkBox.isChecked() is True:
        threshold = cfg.dialog.ui.alg_threshold_SpinBox_2.value()
    if cfg.dialog.ui.single_threshold_checkBox_2.isChecked() is True:
        threshold = True
    if cfg.dialog.ui.signature_raster_checkBox_3.isChecked() is True:
        signature_raster = True
    if cfg.dialog.ui.confidence_raster_checkBox.isChecked() is True:
        classification_confidence = True
    return threshold, signature_raster, classification_confidence


def _read_minimum_distance(
        threshold, signature_raster, classification_confidence
):
    if cfg.dialog.ui.single_threshold_checkBox_4.isChecked() is True:
        threshold = cfg.dialog.ui.alg_threshold_SpinBox_4.value()
    if cfg.dialog.ui.single_threshold_checkBox_3.isChecked() is True:
        threshold = True
    if cfg.dialog.ui.signature_raster_checkBox_2.isChecked() is True:
        signature_raster = True
    if cfg.dialog.ui.confidence_raster_checkBox_2.isChecked() is True:
        classification_confidence = True
    return threshold, signature_raster, classification_confidence


def _read_spectral_angle_mapping(
        threshold, signature_raster, classification_confidence
):
    if cfg.dialog.ui.single_threshold_checkBox_6.isChecked() is True:
        threshold = cfg.dialog.ui.alg_threshold_SpinBox_3.value()
    if cfg.dialog.ui.single_threshold_checkBox_5.isChecked() is True:
        threshold = True
    if cfg.dialog.ui.signature_raster_checkBox.isChecked() is True:
        signature_raster = True
    if cfg.dialog.ui.confidence_raster_checkBox_5.isChecked() is True:
        classification_confidence = True
    return threshold, signature_raster, classification_confidence


def _read_mlp_model(
        classifier_name, pretrained_model, find_best_estimator,
        cross_validation
):
    if cfg.dialog.ui.pretrained_model_checkBox.isChecked() is True:
        pretrained_model = (
            cfg.dialog.ui.pretrained_model_combo.currentText())
        # exclude first element of combo that is empty
        if len(pretrained_model) == 1:
            pretrained_model = None
    if cfg.dialog.ui.pytorch_radioButton.isChecked() is True:
        classifier_name = (
            cfg.rs.configurations.pytorch_multi_layer_perceptron
        )
    if cfg.dialog.ui.best_estimator_checkBox_2.isChecked() is True:
        find_best_estimator = int(cfg.dialog.ui.steps_SpinBox_2.value())
    if cfg.dialog.ui.cross_validation_checkBox_3.isChecked() is True:
        cross_validation = True
    else:
        cross_validation = False
    return (
        pretrained_model, classifier_name, find_best_estimator,
        cross_validation
    )


def _read_mlp_training(classification_confidence):
    mlp_training_portion = (
        cfg.dialog.ui.training_proportion_SpinBox.value())
    mlp_learning_rate_init = cfg.dialog.ui.learning_rate_SpinBox.value()
    mlp_alpha = cfg.dialog.ui.alpha_SpinBox.value()
    mlp_max_iter = int(cfg.dialog.ui.max_iterations_SpinBox.value())
    try:
        mlp_batch_size = int(cfg.dialog.ui.batch_size_lineEdit.text())
    except Exception as err:
        cfg.log_exception(err)
        mlp_batch_size = 'auto'
    mlp_activation = cfg.dialog.ui.activation_lineEdit.text()
    hidden_layers = cfg.dialog.ui.hidden_layers_lineEdit.text()
    try:
        mlp_hidden_layer_sizes = ast.literal_eval(f'[{hidden_layers}]')
    except Exception as err:
        mlp_hidden_layer_sizes = [100]
        cfg.mx.msg_war_2()
        cfg.log_exception(err)
    if cfg.dialog.ui.confidence_raster_checkBox_3.isChecked() is True:
        classification_confidence = True
    return (
        mlp_training_portion, mlp_learning_rate_init, mlp_alpha, mlp_max_iter,
        mlp_batch_size, mlp_activation, mlp_hidden_layer_sizes,
        classification_confidence
    )


def _read_rf_model(
        classifier_name, pretrained_model, find_best_estimator, class_weight,
        cross_validation
):
    if cfg.dialog.ui.pretrained_model_checkBox_2.isChecked() is True:
        pretrained_model = (
            cfg.dialog.ui.pretrained_model_combo_2.currentText())
        # exclude first element of combo that is empty
        if len(pretrained_model) == 1:
            pretrained_model = None
    if cfg.dialog.ui.best_estimator_checkBox.isChecked() is True:
        find_best_estimator = int(cfg.dialog.ui.steps_SpinBox.value())
    if cfg.dialog.ui.ovr_checkBox.isChecked() is True:
        classifier_name = cfg.rs.configurations.random_forest_ovr
    if cfg.dialog.ui.class_weight_checkBox.isChecked() is True:
        class_weight = 'balanced'
    if cfg.dialog.ui.cross_validation_checkBox_2.isChecked() is True:
        cross_validation = True
    else:
        cross_validation = False
    return (
        pretrained_model, find_best_estimator, classifier_name, class_weight,
        cross_validation
    )


def _read_rf_forest(rf_max_features, classification_confidence):
    rf_number_trees = int(cfg.dialog.ui.number_trees_SpinBox.value())
    rf_min_samples_split = int(cfg.dialog.ui.min_split_SpinBox.value())
    if len(cfg.dialog.ui.max_features_lineEdit.text()) > 0:
        if cfg.dialog.ui.max_features_lineEdit.text() == 'sqrt':
            rf_max_features = 'sqrt'
        else:
            try:
                if int(cfg.dialog.ui.max_features_lineEdit.text()) > 1:
                    rf_max_features = int(
                        cfg.dialog.ui.max_features_lineEdit.text())
                else:
                    rf_max_features = float(
                        cfg.dialog.ui.max_features_lineEdit.text()
                    )
            except Exception as err:
                cfg.log_exception(err)
    if cfg.dialog.ui.confidence_raster_checkBox_4.isChecked() is True:
        classification_confidence = True
    return (
        rf_number_trees, rf_min_samples_split, rf_max_features,
        classification_confidence
    )


def _read_support_vector_machine(
        svm_gamma, svm_kernel, find_best_estimator, cross_validation,
        class_weight, classification_confidence
):
    svm_c = cfg.dialog.ui.param_c_SpinBox.value()
    svm_gamma = _read_svm_gamma(svm_gamma)
    if len(cfg.dialog.ui.kernel_lineEdit.text()) > 0:
        svm_kernel = cfg.dialog.ui.kernel_lineEdit.text()
    if cfg.dialog.ui.best_estimator_checkBox_3.isChecked() is True:
        find_best_estimator = int(cfg.dialog.ui.steps_SpinBox_3.value())
    if cfg.dialog.ui.cross_validation_checkBox.isChecked() is True:
        cross_validation = True
    else:
        cross_validation = False
    if cfg.dialog.ui.class_weight_checkBox_2.isChecked() is True:
        class_weight = 'balanced'
    if cfg.dialog.ui.confidence_raster_checkBox_6.isChecked() is True:
        classification_confidence = True
    return (
        svm_c, svm_gamma, svm_kernel, find_best_estimator, cross_validation,
        class_weight, classification_confidence
    )


def _read_svm_gamma(svm_gamma):
    if len(cfg.dialog.ui.gamma_lineEdit.text()) > 0:
        if cfg.dialog.ui.gamma_lineEdit.text() == 'scale':
            svm_gamma = 'scale'
        elif cfg.dialog.ui.gamma_lineEdit.text() == 'auto':
            svm_gamma = 'auto'
        else:
            try:
                svm_gamma = float(cfg.dialog.ui.gamma_lineEdit.text())
            except Exception as err:
                cfg.log_exception(err)
    return svm_gamma


def _read_pretrained_segmentation():
    pretrained_segmentation = (
        cfg.dialog.ui.pretrained_model_combo_3.currentText())
    # exclude first element of combo that is empty
    if len(pretrained_segmentation) == 1:
        pretrained_segmentation = None
        raise ValueError(tr('Choose a pretrained segmentation model.'))
    model_class_names = (
        cfg.rs.configurations.segmentation_model_class_dict[
            pretrained_segmentation]
    )
    model_class_colors = (
        cfg.rs.configurations.segmentation_model_color_dict[
            pretrained_segmentation]
    )
    value_name_dictionary = {}
    value_color_dictionary = {}
    for m, name in enumerate(model_class_names):
        value_name_dictionary[m] = name
    for m, color in enumerate(model_class_colors):
        value_color_dictionary[m] = color
    return (
        pretrained_segmentation, value_name_dictionary,
        value_color_dictionary
    )
