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

cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])


# calculate signatures
# noinspection PyTypeChecker
def calculate_signatures():
    ids = cfg.scp_training.get_highlighted_ids(select_all=False)
    if len(ids) == 0:
        return 0
    answer = cfg.util_qt.question_box(
        QApplication.translate('semiautomaticclassificationplugin',
                               'Calculate signatures'),
        QApplication.translate('semiautomaticclassificationplugin',
                               'Calculate signatures for highlighted items?')
    )
    if answer is True:
        # save previous catalog file
        cfg.scp_training.save_temporary_signature_catalog()
        signature_catalog = cfg.scp_training.signature_catalog_copy()
        cfg.scp_training.set_signature_catalog(
            signature_catalog=signature_catalog
        )
        cfg.ui_utils.add_progress_bar()
        cfg.scp_training.calculate_signature_of_selected_signatures()
        cfg.ui_utils.remove_progress_bar(sound=False)
        cfg.dock_class_simpl_dlg.ui.undo_save_Button.setEnabled(True)
        cfg.dock_class_simpl_dlg.ui.redo_save_Button.setEnabled(False)
        # create table tree
        cfg.scp_training.roi_signature_table_tree()
        # save training input
        if cfg.project_registry[cfg.reg_save_training_input_check] == 2:
            cfg.scp_training.save_signature_catalog()
    return None


# merge highlighted signatures
# noinspection PyTypeChecker
def merge_signatures():
    table = cfg.dock_class_simpl_dlg.ui.signature_list_treeWidget
    selected = table.selectedItems()
    if len(selected) > 0:
        answer = cfg.util_qt.question_box(
            QApplication.translate('semiautomaticclassificationplugin',
                                   'Merge signatures'),
            '%s MC ID: %s and C ID:%s?' % (
                QApplication.translate('semiautomaticclassificationplugin',
                                       'Merge highlighted signatures into'),
                cfg.project_registry[cfg.reg_roi_class_id],
                cfg.project_registry[cfg.reg_roi_macroclass_id],
            )
        )
        if answer is True:
            # save previous catalog file
            cfg.scp_training.save_temporary_signature_catalog()
            signature_catalog = cfg.scp_training.signature_catalog_copy()
            cfg.scp_training.set_signature_catalog(
                signature_catalog=signature_catalog
            )
            cfg.ui_utils.add_progress_bar()
            cfg.scp_training.merge_selected_signatures()
            cfg.ui_utils.remove_progress_bar(sound=False)
            cfg.dock_class_simpl_dlg.ui.undo_save_Button.setEnabled(True)
            cfg.dock_class_simpl_dlg.ui.redo_save_Button.setEnabled(False)
            # create table tree
            cfg.scp_training.roi_signature_table_tree()
            # save training input
            if cfg.project_registry[cfg.reg_save_training_input_check] == 2:
                cfg.scp_training.save_signature_catalog()


# remove selected signatures
# noinspection PyTypeChecker
def remove_selected_signatures():
    table = cfg.dock_class_simpl_dlg.ui.signature_list_treeWidget
    selected = table.selectedItems()
    if len(selected) > 0:
        answer = cfg.util_qt.question_box(
            QApplication.translate('semiautomaticclassificationplugin',
                                   'Delete signatures'),
            QApplication.translate(
                'semiautomaticclassificationplugin',
                'Are you sure you want to delete highlighted ROIs '
                'and signatures?'
            )
        )
        if answer is True:
            # save previous catalog file
            cfg.scp_training.save_temporary_signature_catalog()
            signature_catalog = cfg.scp_training.signature_catalog_copy()
            cfg.scp_training.set_signature_catalog(
                signature_catalog=signature_catalog
            )
            cfg.scp_training.delete_selected_signatures()
            cfg.dock_class_simpl_dlg.ui.undo_save_Button.setEnabled(True)
            cfg.dock_class_simpl_dlg.ui.redo_save_Button.setEnabled(False)
            # create table tree
            cfg.scp_training.roi_signature_table_tree()
            # save training input
            if cfg.project_registry[cfg.reg_save_training_input_check] == 2:
                cfg.scp_training.save_signature_catalog()


# export signature to vector
# noinspection PyTypeChecker
def export_signature_vector():
    output_path = cfg.util_qt.get_save_file_name(
        None, QApplication.translate('semiautomaticclassificationplugin',
                                     'Export training input'),
        '', 'SHP file (*.shp);;GPKG file (*.gpkg)'
    )
    if output_path is not False:
        if str(output_path).endswith('.shp'):
            vector_format = 'ESRI Shapefile'
        elif str(output_path).endswith('.gpkg'):
            vector_format = 'GPKG'
        else:
            output_path += '.gpkg'
            vector_format = 'GPKG'
        ids = cfg.scp_training.get_highlighted_ids()
        if len(ids) > 0:
            cfg.ui_utils.add_progress_bar()
            cfg.scp_training.signature_catalog.export_vector(
                signature_id_list=ids, output_path=output_path,
                vector_format=vector_format
            )
            cfg.ui_utils.remove_progress_bar(sound=False)
            cfg.mx.msg_inf_4()
        else:
            ids = cfg.scp_training.get_highlighted_ids(select_all=True)
            if len(ids) > 0:
                cfg.ui_utils.add_progress_bar()
                cfg.scp_training.signature_catalog.export_vector(
                    signature_id_list=ids, output_path=output_path,
                    vector_format=vector_format
                )
                cfg.ui_utils.remove_progress_bar(sound=False)
                cfg.mx.msg_inf_4()


# export signature file
# noinspection PyTypeChecker
def export_signature_file():
    output_path = cfg.util_qt.get_save_file_name(
        None, QApplication.translate('semiautomaticclassificationplugin',
                                     'Export training input'),
        '', 'Training file (*.scpx)'
    )
    if output_path is not False:
        if output_path.lower().endswith('.scpx'):
            pass
        elif not output_path.lower().endswith('.scpx'):
            output_path += '.scpx'
        ids = cfg.scp_training.get_highlighted_ids()
        if len(ids) > 0:
            cfg.ui_utils.add_progress_bar()
            cfg.scp_training.save_signature_catalog(
                path=output_path, signature_id_list=ids
            )
            cfg.ui_utils.remove_progress_bar(sound=False)
            cfg.mx.msg_inf_4()
        else:
            ids = cfg.scp_training.get_highlighted_ids(select_all=True)
            if len(ids) > 0:
                cfg.ui_utils.add_progress_bar()
                cfg.scp_training.save_signature_catalog(
                    path=output_path, signature_id_list=ids
                )
                cfg.ui_utils.remove_progress_bar(sound=False)
                cfg.mx.msg_inf_4()


# export signature file
def export_signature_as_csv():
    output_path = cfg.util_qt.get_existing_directory()
    if output_path is not False:
        ids = cfg.scp_training.get_highlighted_ids()
        if len(ids) > 0:
            cfg.ui_utils.add_progress_bar()
            cfg.scp_training.signature_catalog.export_signatures_as_csv(
                signature_id_list=ids, output_directory=output_path
            )
            cfg.ui_utils.remove_progress_bar(sound=False)
            cfg.mx.msg_inf_4()
        else:
            ids = cfg.scp_training.get_highlighted_ids(select_all=True)
            if len(ids) > 0:
                cfg.ui_utils.add_progress_bar()
                cfg.scp_training.signature_catalog.export_signatures_as_csv(
                    signature_id_list=ids, output_directory=output_path
                )
                cfg.ui_utils.remove_progress_bar(sound=False)
                cfg.mx.msg_inf_4()


""" Plot """


# add signatures to spectral plot
def add_signature_to_spectral_plot(tab_index=0):
    if cfg.scp_training is not None:
        ids = cfg.scp_training.get_highlighted_ids(
            select_all=False, signatures=True
        )
        if len(ids) > 0:
            plot_catalog = cfg.spectral_signature_plotter.plot_catalog
            signature_catalog = cfg.scp_training.signature_catalog
            cfg.ui_utils.add_progress_bar()
            for _id in ids:
                if cfg.rs.configurations.action:
                    signature_catalog.export_signature_values_for_plot(
                        signature_id=_id, plot_catalog=plot_catalog
                    )
            cfg.ui_utils.remove_progress_bar(sound=False)
            cfg.spectral_signature_plotter.signature_list_plot_table()
            cfg.input_interface.spectral_plot_tab()
            cfg.input_interface.select_spectral_plot_settings_tab(tab_index)
        else:
            cfg.input_interface.spectral_plot_tab()
            cfg.input_interface.select_spectral_plot_settings_tab(tab_index)




# export symbology
def export_symbology(macroclass=True):
    if macroclass:
        value_color_dictionary = (
            cfg.scp_training.signature_catalog.macroclasses_color_string
        )
        value_name_dictionary = (
            cfg.scp_training.signature_catalog.macroclasses
        )
    else:
        classes = cfg.scp_training.signature_catalog.table.class_id.tolist()
        names = cfg.scp_training.signature_catalog.table.class_name.tolist()
        colors = cfg.scp_training.signature_catalog.table.color.tolist()
        value_name_dictionary = {}
        value_color_dictionary = {}
        for class_i in range(len(classes)):
            value_name_dictionary[classes[class_i]] = names[class_i]
            value_color_dictionary[classes[class_i]] = colors[class_i]
    return value_name_dictionary, value_color_dictionary
