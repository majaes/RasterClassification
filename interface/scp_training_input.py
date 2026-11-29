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



from qgis.PyQt.QtWidgets import QApplication
from qgis.core import Qgis

cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])
from .scp_training_layer import TrainingVectorLayer
from .scp_common import _roi_message



""" Interface functions """


# reset input
# noinspection PyTypeChecker
def reset_input():
    answer = cfg.util_qt.question_box(
        QApplication.translate('semiautomaticclassificationplugin',
                               'Remove training input'),
        QApplication.translate(
            'semiautomaticclassificationplugin',
            'Are you sure you want to remove training input?'
        )
    )
    if answer is True:
        reset_input_dock()


# reset input
def reset_input_dock():
    cfg.dock_class_simpl_dlg.ui.undo_save_Button.setEnabled(False)
    cfg.dock_class_simpl_dlg.ui.redo_save_Button.setEnabled(False)
    if cfg.scp_training is not None:
        cfg.scp_training.reset_signature_catalog()
    cfg.scp_training = None


# delete the selected classes with all their ROIs (Delete Class button)
# noinspection PyTypeChecker
def delete_selected_classes():
    if cfg.scp_training is None or cfg.scp_training.signature_catalog is None:
        cfg.mx.msg_war_5()
        return
    tree = cfg.dock_class_simpl_dlg.ui.signature_list_treeWidget
    class_ids = []
    for row in tree.selectedItems():
        # class item or ROI item: column 0 holds the class number
        value = row.text(0)
        try:
            value = int(value)
        except ValueError:
            continue
        if value not in class_ids:
            class_ids.append(value)
    if not class_ids:
        _roi_message('Select the class to delete in the list.',
                     Qgis.MessageLevel.Warning)
        return
    names = ', '.join(
        '%s (%s)' % (i, cfg.scp_training.signature_catalog.macroclasses.get(
            i, '')) for i in class_ids)
    answer = cfg.util_qt.question_box(
        QApplication.translate('semiautomaticclassificationplugin',
                               'Delete class'),
        QApplication.translate(
            'semiautomaticclassificationplugin',
            'Are you sure you want to delete the class %s and all its ROIs?'
        ) % names
    )
    if answer is not True:
        return
    cfg.ui_utils.add_progress_bar()
    # save previous catalog file
    cfg.scp_training.save_temporary_signature_catalog()
    signature_catalog = cfg.scp_training.signature_catalog_copy()
    cfg.scp_training.set_signature_catalog(signature_catalog=signature_catalog)
    catalog = cfg.scp_training.signature_catalog
    try:
        for class_id in class_ids:
            table = catalog.table
            if table is not None:
                ids = table.signature_id[
                    table['macroclass_id'] == class_id].tolist()
                for signature_id in ids:
                    catalog.remove_signature_by_id(signature_id=signature_id)
            # a class without ROIs is removed from the lists too
            catalog.macroclasses.pop(class_id, None)
            catalog.macroclasses_color_string.pop(class_id, None)
    except Exception as err:
        cfg.logger.log.error(str(err))
        cfg.mx.msg_err_6()
    cfg.dock_class_simpl_dlg.ui.undo_save_Button.setEnabled(True)
    cfg.dock_class_simpl_dlg.ui.redo_save_Button.setEnabled(False)
    cfg.scp_training.roi_signature_table_tree()
    if cfg.project_registry[cfg.reg_save_training_input_check] == 2:
        cfg.scp_training.save_signature_catalog()
    cfg.ui_utils.remove_progress_bar(sound=False)












""" Training input """


# Create new input
# noinspection PyTypeChecker
def create_training_input():
    output_path = cfg.util_qt.get_save_file_name(
        None, QApplication.translate('semiautomaticclassificationplugin',
                                     'Create training input'),
        '', '*.scpx', 'scpx'
    )
    if output_path is not False:
        if output_path.lower().endswith('.scpx'):
            pass
        elif not output_path.lower().endswith('.scpx'):
            output_path += '.scpx'
        reset_input_dock()
        bandset_number = cfg.project_registry[cfg.reg_active_bandset_number]
        cfg.project_registry[cfg.reg_training_bandset_number] = bandset_number
        bandset_x = cfg.bandset_catalog.get(bandset_number)
        band_count = bandset_x.get_band_count()
        cfg.logger.log.debug('bandset band count: %s' % (str(band_count)))
        if band_count == 0:
            cfg.mx.msg_war_6(bandset_number)
            return
        signature_catalog = cfg.rs.spectral_signatures_catalog(
            bandset=cfg.bandset_catalog.get(bandset_number)
        )
        # load vector in QGIS
        cfg.scp_training = TrainingVectorLayer(
            signature_catalog=signature_catalog, output_path=output_path
        )
        cfg.scp_training.save_signature_catalog()


# import training file
# noinspection PyTypeChecker
def import_library_file(path=None):
    if path is None or path is False:
        file_path = cfg.util_qt.get_open_file(
            None, QApplication.translate('semiautomaticclassificationplugin',
                                         'Select a training input'), '',
            'Signature catalog package (*.scpx);; '
            'Signature catalog package old version (*.scp);;'
            'USGS library (*.zip);;ASTER library (*.txt);;CSV file (*.csv)'
        )
    else:
        file_path = path
    if len(file_path) > 0:
        cfg.ui_utils.add_progress_bar()
        # save previous catalog file
        cfg.scp_training.save_temporary_signature_catalog()
        signature_catalog = cfg.scp_training.signature_catalog_copy()
        cfg.scp_training.set_signature_catalog(
            signature_catalog=signature_catalog
        )
        if file_path.endswith('.scpx'):
            cfg.scp_training.import_file(file_path)
        elif file_path.endswith('.scp'):
            cfg.scp_training.import_scp_file(file_path)
        elif file_path.endswith('.zip'):
            cfg.signature_importer.import_usgs_library(file_path)
        elif file_path.endswith('.csv'):
            cfg.scp_training.import_csv_file(file_path)
        elif file_path.endswith('.txt'):
            cfg.signature_importer.aster_library(file_path)
        cfg.dock_class_simpl_dlg.ui.undo_save_Button.setEnabled(True)
        cfg.dock_class_simpl_dlg.ui.redo_save_Button.setEnabled(False)
        cfg.ui_utils.remove_progress_bar(sound=False)


# open training file
# noinspection PyTypeChecker
def open_training_input_file(path=None):
    if path is None or path is False:
        file_path = cfg.util_qt.get_open_file(
            None, QApplication.translate('semiautomaticclassificationplugin',
                                         'Select a training input'), '',
            'Signature catalog package (*.scpx)'
        )
    else:
        file_path = path
    if len(file_path) > 0:
        open_signature_catalog_file(file_path)


# open signature file
# noinspection PyTypeChecker
def open_signature_catalog_file(file_path=None, bandset_number=None):
    cfg.logger.log.info('open_signature_catalog_file: %s' % (str(file_path)))
    if bandset_number is None:
        bandset_number = cfg.project_registry[cfg.reg_active_bandset_number]
    bandset_x = cfg.bandset_catalog.get(bandset_number)
    if bandset_x is None:
        cfg.mx.msg_war_6(bandset_number)
        return
    band_count = bandset_x.get_band_count()
    cfg.project_registry[cfg.reg_training_bandset_number] = bandset_number
    cfg.logger.log.debug('bandset band count: %s' % (str(band_count)))
    if band_count == 0:
        cfg.mx.msg_war_6(bandset_number)
    # copy file to temporary file
    temp_path = cfg.rs.configurations.temp.temporary_file_path(
        name_suffix='.scpx'
    )
    cfg.rs.files_directories.copy_file(file_path, temp_path)
    signature_catalog = cfg.rs.spectral_signatures_catalog(
        bandset=cfg.bandset_catalog.get(bandset_number)
    )
    signature_catalog.load(file_path=temp_path)
    # remove training input
    project = cfg.util_qgis.get_qgis_project()
    if cfg.scp_training is not None:
        try:
            project.removeMapLayer(cfg.scp_training.layer)
        except Exception as err:
            cfg.log_exception(err)
    # load vector in QGIS
    cfg.scp_training = TrainingVectorLayer(
        signature_catalog=signature_catalog, output_path=file_path
    )


# open a vector
# noinspection PyTypeChecker
def open_vector():
    vector = cfg.util_qt.get_open_file(
        None, QApplication.translate('semiautomaticclassificationplugin',
                                     'Select a vector'),
        '', 'SHP file (*.shp);;GPKG file (*.gpkg)'
    )
    if len(vector) > 0:
        cfg.dialog.ui.select_shapefile_label.setText(vector)
        fields = cfg.util_gdal.vector_fields(vector)
        cfg.dialog.ui.MC_ID_combo.clear()
        cfg.dialog.ui.MC_ID_combo.addItems(fields)
        cfg.dialog.ui.MC_Info_combo.clear()
        cfg.dialog.ui.MC_Info_combo.addItems(fields)
        cfg.dialog.ui.C_ID_combo.clear()
        cfg.dialog.ui.C_ID_combo.addItems(fields)
        cfg.dialog.ui.C_Info_combo.clear()
        cfg.dialog.ui.C_Info_combo.addItems(fields)
    else:
        cfg.dialog.ui.select_shapefile_label.setText('')
        cfg.dialog.ui.MC_ID_combo.clear()
        cfg.dialog.ui.MC_Info_combo.clear()
        cfg.dialog.ui.C_ID_combo.clear()
        cfg.dialog.ui.C_Info_combo.clear()


# import vector file from selected path in cfg.dialog.ui.select_shapefile_label
def import_vector():
    if len(cfg.dialog.ui.select_shapefile_label.text()) > 0:
        macroclass_field = cfg.dialog.ui.MC_ID_combo.currentText()
        macroclass_name_field = cfg.dialog.ui.MC_Info_combo.currentText()
        class_field = cfg.dialog.ui.C_ID_combo.currentText()
        class_name_field = cfg.dialog.ui.C_Info_combo.currentText()
        if cfg.dialog.ui.signature_checkBox_2.isChecked() is True:
            calculate_signature = True
        else:
            calculate_signature = False
        if cfg.scp_training is None:
            cfg.mx.msg_war_5()
        else:
            cfg.ui_utils.add_progress_bar()
            cfg.scp_training.save_temporary_signature_catalog()
            signature_catalog = cfg.scp_training.signature_catalog_copy()
            cfg.scp_training.set_signature_catalog(
                signature_catalog=signature_catalog
            )
            cfg.scp_training.import_vector(
                file_path=cfg.dialog.ui.select_shapefile_label.text(),
                macroclass_field=macroclass_field,
                macroclass_name_field=macroclass_name_field,
                class_field=class_field, class_name_field=class_name_field,
                calculate_signature=calculate_signature
            )
            cfg.dock_class_simpl_dlg.ui.undo_save_Button.setEnabled(True)
            cfg.dock_class_simpl_dlg.ui.redo_save_Button.setEnabled(False)
            cfg.ui_utils.remove_progress_bar(sound=False)
