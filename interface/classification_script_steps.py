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
"""Classification: steps of the command of the script (set script button)."""

import ast

cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])


# options common to every algorithm
def _read_common_options():
    input_normalization = load_classifier = None
    if cfg.dialog.ui.macroclass_radioButton.isChecked() is True:
        macroclass = True
    else:
        macroclass = False
    if cfg.dialog.ui.input_normalization_checkBox.isChecked() is True:
        if cfg.dialog.ui.z_score_radioButton.isChecked() is True:
            input_normalization = cfg.rs.configurations.z_score
        else:
            input_normalization = cfg.rs.configurations.linear_scaling
    if len(cfg.dialog.ui.label_classifier.text()) > 0:
        load_classifier = cfg.dialog.ui.label_classifier.text()
    classifier_index = cfg.dialog.ui.toolBox_classification.currentIndex()
    classifier_list = [
        cfg.rs.configurations.maximum_likelihood_a,
        cfg.rs.configurations.minimum_distance_a,
        cfg.rs.configurations.multi_layer_perceptron_a,
        cfg.rs.configurations.random_forest_a,
        cfg.rs.configurations.spectral_angle_mapping_a,
        cfg.rs.configurations.support_vector_machine_a,
        'pretrained'
    ]
    classifier_name = classifier_list[classifier_index]
    return macroclass, input_normalization, load_classifier, classifier_name


# options of the algorithm selected in the panel
def _read_algorithm_options(classifier_name):
    threshold = signature_raster = classification_confidence = None
    cross_validation = class_weight = find_best_estimator = None
    rf_max_features = rf_number_trees = rf_min_samples_split = None
    svm_c = svm_gamma = svm_kernel = mlp_training_portion = None
    mlp_alpha = mlp_learning_rate_init = mlp_max_iter = None
    mlp_batch_size = mlp_activation = mlp_hidden_layer_sizes = None
    # maximum likelihood
    if classifier_name == cfg.rs.configurations.maximum_likelihood_a:
        (threshold, signature_raster,
         classification_confidence) = _read_maximum_likelihood_options()
    # minimum distance
    elif classifier_name == cfg.rs.configurations.minimum_distance_a:
        (threshold, signature_raster,
         classification_confidence) = _read_minimum_distance_options()
    # multi layer perceptron
    elif classifier_name == cfg.rs.configurations.multi_layer_perceptron_a:
        (classifier_name, find_best_estimator, cross_validation,
         mlp_training_portion, mlp_learning_rate_init, mlp_alpha,
         mlp_max_iter, mlp_batch_size, mlp_activation,
         mlp_hidden_layer_sizes,
         classification_confidence) = _read_mlp_options(classifier_name)
    # random forest
    elif classifier_name == cfg.rs.configurations.random_forest_a:
        (classifier_name, find_best_estimator, class_weight,
         cross_validation, rf_number_trees, rf_min_samples_split,
         rf_max_features, classification_confidence
         ) = _read_random_forest_options(classifier_name)
    # spectral angle mapping
    elif classifier_name == cfg.rs.configurations.spectral_angle_mapping_a:
        (threshold, signature_raster,
         classification_confidence) = _read_spectral_angle_options()
    # SVM
    elif classifier_name == cfg.rs.configurations.support_vector_machine_a:
        (svm_c, svm_gamma, svm_kernel, find_best_estimator,
         cross_validation, class_weight,
         classification_confidence) = _read_svm_options()
    return (classifier_name, threshold, signature_raster, cross_validation,
            class_weight, find_best_estimator, rf_max_features,
            rf_number_trees, rf_min_samples_split, svm_c, svm_gamma,
            svm_kernel, mlp_training_portion, mlp_alpha,
            mlp_learning_rate_init, mlp_max_iter, mlp_batch_size,
            mlp_activation, mlp_hidden_layer_sizes, classification_confidence)


def _read_maximum_likelihood_options():
    threshold = signature_raster = classification_confidence = None
    if cfg.dialog.ui.single_threshold_checkBox.isChecked() is True:
        threshold = cfg.dialog.ui.alg_threshold_SpinBox_2.value()
    if cfg.dialog.ui.single_threshold_checkBox_2.isChecked() is True:
        threshold = True
    if cfg.dialog.ui.signature_raster_checkBox_3.isChecked() is True:
        signature_raster = True
    if cfg.dialog.ui.confidence_raster_checkBox.isChecked() is True:
        classification_confidence = True
    return threshold, signature_raster, classification_confidence


def _read_minimum_distance_options():
    threshold = signature_raster = classification_confidence = None
    if cfg.dialog.ui.single_threshold_checkBox_4.isChecked() is True:
        threshold = cfg.dialog.ui.alg_threshold_SpinBox_4.value()
    if cfg.dialog.ui.single_threshold_checkBox_3.isChecked() is True:
        threshold = True
    if cfg.dialog.ui.signature_raster_checkBox_2.isChecked() is True:
        signature_raster = True
    if cfg.dialog.ui.confidence_raster_checkBox_2.isChecked() is True:
        classification_confidence = True
    return threshold, signature_raster, classification_confidence


def _read_spectral_angle_options():
    threshold = signature_raster = classification_confidence = None
    if cfg.dialog.ui.single_threshold_checkBox_6.isChecked() is True:
        threshold = cfg.dialog.ui.alg_threshold_SpinBox_3.value()
    if cfg.dialog.ui.single_threshold_checkBox_5.isChecked() is True:
        threshold = True
    if cfg.dialog.ui.signature_raster_checkBox.isChecked() is True:
        signature_raster = True
    if cfg.dialog.ui.confidence_raster_checkBox_5.isChecked() is True:
        classification_confidence = True
    return threshold, signature_raster, classification_confidence


def _read_mlp_options(classifier_name):
    find_best_estimator = classification_confidence = None
    if cfg.dialog.ui.pytorch_radioButton.isChecked() is True:
        classifier_name = (
            cfg.rs.configurations.pytorch_multi_layer_perceptron_a
        )
    if cfg.dialog.ui.best_estimator_checkBox_2.isChecked() is True:
        find_best_estimator = int(
            cfg.dialog.ui.steps_SpinBox_2.value()
        )
    if cfg.dialog.ui.cross_validation_checkBox_3.isChecked() is True:
        cross_validation = True
    else:
        cross_validation = False
    mlp_training_portion = (
        cfg.dialog.ui.training_proportion_SpinBox.value())
    mlp_learning_rate_init = (
        cfg.dialog.ui.learning_rate_SpinBox.value()
    )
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
    return (classifier_name, find_best_estimator, cross_validation,
            mlp_training_portion, mlp_learning_rate_init, mlp_alpha,
            mlp_max_iter, mlp_batch_size, mlp_activation,
            mlp_hidden_layer_sizes, classification_confidence)


def _read_random_forest_options(classifier_name):
    find_best_estimator = class_weight = rf_max_features = None
    classification_confidence = None
    if cfg.dialog.ui.best_estimator_checkBox.isChecked() is True:
        find_best_estimator = int(cfg.dialog.ui.steps_SpinBox.value())
    if cfg.dialog.ui.ovr_checkBox.isChecked() is True:
        classifier_name = cfg.rs.configurations.random_forest_a_ovr
    if cfg.dialog.ui.class_weight_checkBox.isChecked() is True:
        class_weight = 'balanced'
    if cfg.dialog.ui.cross_validation_checkBox_2.isChecked() is True:
        cross_validation = True
    else:
        cross_validation = False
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
    return (classifier_name, find_best_estimator, class_weight,
            cross_validation, rf_number_trees, rf_min_samples_split,
            rf_max_features, classification_confidence)


def _read_svm_options():
    svm_gamma = svm_kernel = find_best_estimator = class_weight = None
    classification_confidence = None
    svm_c = cfg.dialog.ui.param_c_SpinBox.value()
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
    if len(cfg.dialog.ui.kernel_lineEdit.text()) > 0:
        svm_kernel = cfg.dialog.ui.kernel_lineEdit.text()
    if cfg.dialog.ui.best_estimator_checkBox_3.isChecked() is True:
        find_best_estimator = int(
            cfg.dialog.ui.steps_SpinBox_3.value()
        )
    if cfg.dialog.ui.cross_validation_checkBox.isChecked() is True:
        cross_validation = True
    else:
        cross_validation = False
    if cfg.dialog.ui.class_weight_checkBox_2.isChecked() is True:
        class_weight = 'balanced'
    if cfg.dialog.ui.confidence_raster_checkBox_6.isChecked() is True:
        classification_confidence = True
    return (svm_c, svm_gamma, svm_kernel, find_best_estimator,
            cross_validation, class_weight, classification_confidence)


# get input band paths
def _read_band_paths(bandset_x):
    files = bandset_x.get_absolute_paths()
    paths = '['
    for file in files:
        paths += '"%s", ' % file
    paths = paths[:-2] + ']'
    if paths == ']':
        paths = '[]'
    return paths


def _read_training_path():
    if cfg.scp_training is None:
        training_path = 'training_path'
    else:
        training_path = cfg.scp_training.output_path
    return training_path


def _build_session_line():
    session = ('rs = remotior_sensus.Session(n_processes=%s, available_ram=%s)'
               % (cfg.qgis_registry[cfg.reg_threads_value],
                  cfg.qgis_registry[cfg.reg_ram_value]))
    return session


def _build_command(
        paths, output_path, training_path, macroclass, classifier_name,
        threshold, signature_raster, cross_validation, input_normalization,
        load_classifier, class_weight, find_best_estimator, rf_max_features,
        rf_number_trees, rf_min_samples_split, svm_c, svm_gamma, svm_kernel,
        mlp_training_portion, mlp_alpha, mlp_learning_rate_init,
        mlp_max_iter, mlp_batch_size, mlp_activation,
        mlp_hidden_layer_sizes, classification_confidence
):
    command = ('# classification (input files from bandset)\n'
               'rs.band_classification(input_bands=%s, output_path="%s", '
               'spectral_signatures="%s", macroclass=%s, algorithm_name="%s", '
               'threshold="%s", signature_raster=%s, cross_validation=%s,'
               'input_normalization="%s", load_classifier="%s", '
               'class_weight="%s", find_best_estimator=%s, '
               'rf_max_features=%s, rf_number_trees=%s, '
               'rf_min_samples_split=%s, svm_c=%s, svm_gamma="%s", '
               'svm_kernel="%s", mlp_training_portion="%s", '
               'mlp_alpha=%s, mlp_learning_rate_init=%s, mlp_max_iter=%s, '
               'mlp_batch_size="%s", mlp_activation="%s", '
               'mlp_hidden_layer_sizes=%s, classification_confidence=%s)'
               % (str(paths), str(output_path),
                  str(training_path), macroclass,
                  str(classifier_name), str(threshold),
                  str(signature_raster), str(cross_validation),
                  str(input_normalization), str(load_classifier),
                  str(class_weight), str(find_best_estimator),
                  str(rf_max_features), str(rf_number_trees),
                  str(rf_min_samples_split), str(svm_c), str(svm_gamma),
                  str(svm_kernel), str(mlp_training_portion), str(mlp_alpha),
                  str(mlp_learning_rate_init), str(mlp_max_iter),
                  str(mlp_batch_size), str(mlp_activation),
                  str(mlp_hidden_layer_sizes), str(classification_confidence)
                  ))
    return command


# copy the command
def _write_batch_text(session, command):
    previous = cfg.dialog.ui.plainTextEdit_batch.toPlainText()
    if 'import remotior_sensus' in previous:
        text = '\n'.join([previous, command])
    else:
        text = '\n'.join(
            ['import remotior_sensus', session, previous, command]
        )
    cfg.dialog.ui.plainTextEdit_batch.setPlainText(
        text.replace('"None"', 'None').replace('"False"', 'False').replace(
            '"True"', 'True'
        )
    )
