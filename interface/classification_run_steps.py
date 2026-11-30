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
"""Classification: the steps of the classifier run (helpers of run_classifier)."""

from copy import deepcopy
from qgis.PyQt.QtWidgets import QApplication
from qgis.core import Qgis
from ..core.language import tr
from ..core import dock_progress
from .classification_common import apply_class_symbology, _missing_package
from .classification_options import (
    order_bandset_pretrained_sentinel_2, order_bandset_pretrained_landsat89,
    order_bandset_pretrained_sentinel_2_rgb8,
    order_bandset_pretrained_sentinel_2_rgb
)

cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])


def _failure_message():
    """ Message of a failed run; a run stopped with Cancel is not an error. """
    if dock_progress.is_cancelled():
        cfg.mx.msg_bar_info(tr('Process cancelled'))
    else:
        cfg.mx.msg_err_1()


# if not preview ask for output file
def _choose_output_path(save_classifier, preview_point):
    if preview_point is None:
        if save_classifier is True:
            output_path = cfg.util_qt.get_save_file_name(
                None,
                QApplication.translate('semiautomaticclassificationplugin',
                                       'Save classifier'),
                '', 'Classifier file (*%s)' % cfg.rs.configurations.rsmo_suffix
            )
        else:
            output_path = cfg.util_qt.get_save_file_name(
                None,
                QApplication.translate('semiautomaticclassificationplugin',
                                       'Save classification'),
                '', 'TIF file (*.tif);;VRT file (*.vrt)'
            )
    else:
        # path for preview
        output_path = cfg.rs.configurations.temp.temporary_file_path(
            name_suffix='.vrt'
        )
    return output_path


def _complete_output_path(output_path):
    if (output_path.lower().endswith('.vrt')
            or output_path.lower().endswith(
                cfg.rs.configurations.rsmo_suffix)):
        pass
    elif not output_path.lower().endswith('.tif'):
        output_path += '.tif'
    return output_path


# load classifier
def _read_load_classifier(load_classifier):
    if len(cfg.dialog.ui.label_classifier.text()) > 0:
        load_classifier = cfg.dialog.ui.label_classifier.text()
    return load_classifier


def _read_classifier_name(simplified):
    if simplified:
        bandset_number = 1
        classifier_name = cfg.dock_class_simpl_dlg.ui.alg_combo.currentText()
    else:
        # get bandset
        bandset_number = 1
        cfg.logger.log.debug('bandset_number: %s' % bandset_number)
        classifier_index = cfg.dialog.ui.toolBox_classification.currentIndex()
        classifier_list = [
            cfg.rs.configurations.maximum_likelihood,
            cfg.rs.configurations.minimum_distance,
            cfg.rs.configurations.multi_layer_perceptron,
            cfg.rs.configurations.random_forest,
            cfg.rs.configurations.spectral_angle_mapping,
            cfg.rs.configurations.support_vector_machine,
            'pretrained'
        ]
        classifier_name = classifier_list[classifier_index]
    return bandset_number, classifier_name


def _read_macroclass_normalization(input_normalization):
    if cfg.dialog.ui.macroclass_radioButton.isChecked() is True:
        macroclass = True
    else:
        macroclass = False
    if cfg.dialog.ui.input_normalization_checkBox.isChecked() is True:
        if cfg.dialog.ui.z_score_radioButton.isChecked() is True:
            input_normalization = cfg.rs.configurations.z_score
        else:
            input_normalization = cfg.rs.configurations.linear_scaling
    return macroclass, input_normalization


# the first value is False when the run must stop and return False
def _read_signature_catalog(classifier_name, save_classifier):
    if cfg.scp_training is None:
        if classifier_name != 'pretrained':
            cfg.mx.msg_war_5()
            return False, None, save_classifier
    if classifier_name == 'pretrained':
        signature_catalog = None
        save_classifier = False
    else:
        if (cfg.scp_training.signature_catalog is None
                or cfg.scp_training.signature_catalog is False):
            cfg.mx.msg_war_5()
            return False, None, save_classifier
        else:
            signature_catalog = cfg.scp_training.signature_catalog
    return True, signature_catalog, save_classifier


def _resolve_pretrained(
        classifier_name, pretrained_model, pretrained_segmentation,
        additional_algorithm_name, pretrained_model_path
):
    # pretrained model
    if pretrained_model:
        additional_algorithm_name = classifier_name
        classifier_name = pretrained_model
        pretrained_model_path = f'{cfg.plugin_dir}/{classifier_name}.pth'
    # pretrained models
    if pretrained_segmentation:
        classifier_name = pretrained_segmentation
        pretrained_model_path = f'{cfg.plugin_dir}/{classifier_name}.pth'
    return additional_algorithm_name, classifier_name, pretrained_model_path


def _log_run_settings(
        bandset_number, output_path, signature_catalog, macroclass,
        classifier_name, threshold, cross_validation, signature_raster,
        input_normalization, load_classifier, class_weight,
        find_best_estimator, rf_max_features, rf_number_trees,
        rf_min_samples_split, svm_c, svm_gamma, svm_kernel,
        mlp_training_portion, mlp_alpha, mlp_learning_rate_init, mlp_max_iter,
        mlp_batch_size, mlp_activation, mlp_hidden_layer_sizes,
        additional_algorithm_name, classification_confidence, only_fit,
        save_classifier
):
    cfg.logger.log.debug(
        'input_bands: %s; output_path: %s; spectral_signatures: %s;'
        'macroclass: %s; algorithm_name: %s; threshold: %s; '
        'cross_validation: %s; signature_raster: %s; input_normalization: %s; '
        'load_classifier: %s; class_weight_ %s; find_best_estimator: %s; '
        'rf_max_features: %s; rf_number_trees: %s; rf_min_samples_split: %s; '
        'svm_c: %s; svm_gamma: %s; svm_kernel: %s; mlp_training_portion: %s;'
        'mlp_alpha: %s; mlp_learning_rate_init: %s; mlp_max_iter: %s;'
        ' mlp_batch_size: %s; mlp_activation: %s; mlp_hidden_layer_sizes: %s; '
        'additional_algorithm_name %s: classification_confidence: %s; '
        'only_fit: %s; save_classifier: %s' %
        (bandset_number, output_path, signature_catalog, macroclass,
         classifier_name, threshold, cross_validation, signature_raster,
         input_normalization, load_classifier, class_weight,
         find_best_estimator, rf_max_features, rf_number_trees,
         rf_min_samples_split, svm_c, svm_gamma, svm_kernel,
         mlp_training_portion, mlp_alpha, mlp_learning_rate_init, mlp_max_iter,
         mlp_batch_size, mlp_activation, mlp_hidden_layer_sizes,
         additional_algorithm_name, classification_confidence,
         only_fit, save_classifier)
    )


# get bandset (None when the run must stop and return None)
def _get_bandset(bandset_number):
    bandset_x = cfg.bandset_catalog.get(bandset_number)
    if bandset_x is None:
        cfg.mx.msg_war_6(bandset_number)
        return None
    band_count = bandset_x.get_band_count()
    cfg.logger.log.debug('bandset band count: %s' % (str(band_count)))
    if band_count == 0:
        cfg.mx.msg_war_6(bandset_number)
        return None
    return bandset_x


# True when the run must stop and return None
def _refuse_missing_package(classifier_name):
    missing_package = _missing_package(classifier_name)
    if missing_package is not None:
        cfg.iface.messageBar().pushMessage(
            'Raster Classification',
            tr('This algorithm needs the Python package %s, which is not '
               'installed in this QGIS. Choose another algorithm, for '
               'example maximum likelihood.') % missing_package,
            level=Qgis.MessageLevel.Warning, duration=12
        )
        return True
    return False


def _order_pretrained_bandset(
        bandset_x, classifier_name, pretrained_model, pretrained_segmentation
):
    if pretrained_model is not None:
        if (classifier_name ==
                cfg.rs.configurations.pytorch_pretrained_s2_swin_v2_base
                or classifier_name ==
                cfg.rs.configurations.pytorch_pretrained_s2_swin_v2_tiny):
            bandset_x = order_bandset_pretrained_sentinel_2(bandset_x)
        elif (classifier_name ==
              cfg.rs.configurations.pytorch_pretrained_l89_swin_v2_base):
            bandset_x = order_bandset_pretrained_landsat89(bandset_x)
    if pretrained_segmentation is not None:
        if (classifier_name ==
                cfg.rs.configurations.pytorch_pretrained_s2_swin_v2_base_seg):
            bandset_x = order_bandset_pretrained_sentinel_2_rgb8(bandset_x)
        elif (classifier_name ==
              cfg.rs.configurations.pytorch_pretrained_s2_swin_v2_base_rgb_seg
        ):
            bandset_x = order_bandset_pretrained_sentinel_2_rgb(bandset_x)
    return bandset_x


# classification preview: the subset of the bandset around the point
def _build_preview_bandset(preview_point, bandset_number, bandset_x):
    cfg.logger.log.debug(
        'preview_point x: %s; y: %s'
        % (str(preview_point.x()), str(preview_point.y()))
    )
    # subset bandset
    preview_size = cfg.project_registry[cfg.reg_preview_size]
    # prepare virtual raster of input
    dummy_path = cfg.rs.configurations.temp.temporary_file_path(
        name_suffix='.vrt'
    )
    prepared = cfg.rs.shared_tools.prepare_process_files(
        input_bands=bandset_number, output_path=dummy_path,
        bandset_catalog=cfg.bandset_catalog, overwrite=True
    )
    temporary_virtual_raster = prepared['temporary_virtual_raster']
    if type(temporary_virtual_raster) is list:
        temporary_virtual_raster = temporary_virtual_raster[0]
    # get pixel size
    x_size, y_size = cfg.util_gdal.get_pixel_size(temporary_virtual_raster)
    # calculate preview window
    left = preview_point.x() - (x_size * preview_size) / 2
    top = preview_point.y() + (y_size * preview_size) / 2
    right = preview_point.x() + (x_size * preview_size) / 2
    bottom = preview_point.y() - (y_size * preview_size) / 2
    # copy bandset and subset
    bandset = deepcopy(bandset_x)
    bandset.box_coordinate_list = [left, top, right, bottom]
    cfg.logger.log.debug(
        'bandset.box_coordinate_list: %s'
        % str([left, top, right, bottom])
    )
    return bandset


# the first value is True when the run must stop and return None
def _prepare_preview_classifier(
        load_classifier, only_fit, save_classifier, bandset_x,
        signature_catalog, macroclass, classifier_name, threshold,
        signature_raster, cross_validation, input_normalization, class_weight,
        find_best_estimator, rf_max_features, rf_number_trees,
        rf_min_samples_split, svm_c, svm_gamma, svm_kernel,
        mlp_training_portion, mlp_alpha, mlp_learning_rate_init, mlp_max_iter,
        mlp_batch_size, mlp_activation, mlp_hidden_layer_sizes,
        classification_confidence, additional_algorithm_name,
        pretrained_model_path, smtp, finish_sound
):
    # load classifier
    if load_classifier is None:
        # classifier path
        classifier_path = cfg.rs.configurations.temp.temporary_file_path(
            name_suffix=cfg.rs.configurations.rsmo_suffix
        )
        # calculate from training on the whole bandset
        if cfg.classifier_preview is None:
            # run classification
            fit_ok, fit_classifier = _fit_preview_classifier(
                bandset_x, classifier_path, signature_catalog, macroclass,
                classifier_name, threshold, signature_raster,
                cross_validation, input_normalization, load_classifier,
                class_weight, find_best_estimator, rf_max_features,
                rf_number_trees, rf_min_samples_split, svm_c, svm_gamma,
                svm_kernel, mlp_training_portion, mlp_alpha,
                mlp_learning_rate_init, mlp_max_iter, mlp_batch_size,
                mlp_activation, mlp_hidden_layer_sizes,
                classification_confidence, additional_algorithm_name,
                pretrained_model_path, smtp, finish_sound
            )
            if not fit_ok:
                return True, load_classifier, only_fit, save_classifier
            if fit_classifier.check:
                only_fit = False
                save_classifier = False
                cfg.classifier_preview = fit_classifier.extra['model_path']
                cfg.logger.log.debug(
                    'cfg.classifier_preview: %s' % cfg.classifier_preview
                )
            else:
                _failure_message()
                cfg.ui_utils.remove_progress_bar(
                    smtp=smtp, sound=finish_sound, failed=True
                    )
                return True, load_classifier, only_fit, save_classifier
        # load classifier
        load_classifier = cfg.classifier_preview
    return False, load_classifier, only_fit, save_classifier


# the first value is False when the fit failed (progress bar already removed)
def _fit_preview_classifier(
        bandset_x, classifier_path, signature_catalog, macroclass,
        classifier_name, threshold, signature_raster, cross_validation,
        input_normalization, load_classifier, class_weight,
        find_best_estimator, rf_max_features, rf_number_trees,
        rf_min_samples_split, svm_c, svm_gamma, svm_kernel,
        mlp_training_portion, mlp_alpha, mlp_learning_rate_init, mlp_max_iter,
        mlp_batch_size, mlp_activation, mlp_hidden_layer_sizes,
        classification_confidence, additional_algorithm_name,
        pretrained_model_path, smtp, finish_sound
):
    try:
        fit_classifier = cfg.rs.band_classification(
            only_fit=True, save_classifier=True,
            input_bands=bandset_x,
            output_path=classifier_path,
            spectral_signatures=signature_catalog,
            macroclass=macroclass, algorithm_name=classifier_name,
            #bandset_catalog=cfg.bandset_catalog,
            threshold=threshold, signature_raster=signature_raster,
            cross_validation=cross_validation,
            input_normalization=input_normalization,
            load_classifier=load_classifier,
            class_weight=class_weight,
            find_best_estimator=find_best_estimator,
            rf_max_features=rf_max_features,
            rf_number_trees=rf_number_trees,
            rf_min_samples_split=rf_min_samples_split,
            svm_c=svm_c, svm_gamma=svm_gamma,
            svm_kernel=svm_kernel,
            mlp_training_portion=mlp_training_portion,
            mlp_alpha=mlp_alpha,
            mlp_learning_rate_init=mlp_learning_rate_init,
            mlp_max_iter=mlp_max_iter,
            mlp_batch_size=mlp_batch_size,
            mlp_activation=mlp_activation,
            mlp_hidden_layer_sizes=mlp_hidden_layer_sizes,
            classification_confidence=classification_confidence,
            additional_algorithm_name=additional_algorithm_name,
            pretrained_model_path=pretrained_model_path
        )
    except Exception as err:
        cfg.logger.log.error(str(err))
        _failure_message()
        cfg.ui_utils.remove_progress_bar(
            smtp=smtp, sound=finish_sound, failed=True
            )
        return False, None
    return True, fit_classifier


# run classification
def _run_band_classification(
        bandset, output_path, signature_catalog, macroclass, classifier_name,
        threshold, signature_raster, cross_validation, input_normalization,
        load_classifier, class_weight, find_best_estimator, rf_max_features,
        rf_number_trees, rf_min_samples_split, svm_c, svm_gamma, svm_kernel,
        mlp_training_portion, mlp_alpha, mlp_learning_rate_init, mlp_max_iter,
        mlp_batch_size, mlp_activation, mlp_hidden_layer_sizes,
        classification_confidence, additional_algorithm_name,
        pretrained_model_path, only_fit, save_classifier
):
    try:
        output = cfg.rs.band_classification(
            input_bands=bandset, output_path=output_path,
            spectral_signatures=signature_catalog,
            macroclass=macroclass, algorithm_name=classifier_name,
            #bandset_catalog=cfg.bandset_catalog,
            threshold=threshold,
            signature_raster=signature_raster,
            cross_validation=cross_validation,
            input_normalization=input_normalization,
            load_classifier=load_classifier, class_weight=class_weight,
            find_best_estimator=find_best_estimator,
            rf_max_features=rf_max_features, rf_number_trees=rf_number_trees,
            rf_min_samples_split=rf_min_samples_split,
            svm_c=svm_c, svm_gamma=svm_gamma, svm_kernel=svm_kernel,
            mlp_training_portion=mlp_training_portion,
            mlp_alpha=mlp_alpha, mlp_learning_rate_init=mlp_learning_rate_init,
            mlp_max_iter=mlp_max_iter, mlp_batch_size=mlp_batch_size,
            mlp_activation=mlp_activation,
            mlp_hidden_layer_sizes=mlp_hidden_layer_sizes,
            classification_confidence=classification_confidence,
            additional_algorithm_name=additional_algorithm_name,
            pretrained_model_path=pretrained_model_path,
            only_fit=only_fit, save_classifier=save_classifier
        )
    except Exception as err:
        cfg.logger.log.error(str(err))
        output = None
    return output


# returns failed
def _load_output(
        output, save_classifier, preview_point, pretrained_segmentation,
        value_name_dictionary, value_color_dictionary, macroclass
):
    if output is None:
        _failure_message()
        failed = True
    elif output.check:
        failed = False
        if save_classifier is not True and preview_point is None:
            failed = _add_output_raster(
                output, pretrained_segmentation, value_name_dictionary,
                value_color_dictionary, macroclass, failed
            )
            _add_extra_rasters(output)
    else:
        _failure_message()
        failed = True
    return failed


def _add_output_raster(
        output, pretrained_segmentation, value_name_dictionary,
        value_color_dictionary, macroclass, failed
):
    output_raster = output.path
    # add raster to layers
    raster = cfg.util_qgis.add_raster_layer(output_raster)
    if raster is False:
        cfg.logger.log.error('raster output not found')
        _failure_message()
        failed = True
    else:
        cfg.util_qgis.move_layer_to_top(raster)
        # apply symbology
        if pretrained_segmentation:
            cfg.utils.classification_raster_symbol(
                classification_layer=raster,
                value_name_dictionary=value_name_dictionary,
                value_color_dictionary=value_color_dictionary
            )
        else:
            apply_class_symbology(raster, macroclass)
        name = cfg.rs.files_directories.file_name(output_raster)
        directory = cfg.rs.files_directories.parent_directory(
            output_raster
        )
        cfg.util_qgis.save_qml_style(
            raster, '%s/%s.qml' % (directory, name)
        )
    return failed


def _add_extra_rasters(output):
    if 'algorithm_raster' in output.extra:
        if output.extra['algorithm_raster'] is not None:
            # add raster to layers
            cfg.util_qgis.add_raster_layer(
                output.extra['algorithm_raster']
            )
    if 'signature_rasters' in output.extra:
        # add raster to layers
        try:
            for s in output.extra['signature_rasters']:
                if s is not None:
                    cfg.util_qgis.add_raster_layer(s)
        except Exception as err:
            cfg.log_exception(err)
