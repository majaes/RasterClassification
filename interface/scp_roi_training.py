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
"""ROI: save to the training input, undo, redo, create a class."""

from qgis.PyQt.QtWidgets import QApplication
from qgis.core import Qgis

cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])
from ..core.language import tr
from ..core import dock_progress
from .scp_common import update_create_button, _roi_message
from .scp_training_input import create_training_input
from .scp_roi_map import clear_scp_dock_rubber


""" Training input functions """


# Save last ROI to training
def save_roi_to_training(bandset_number=None):
    # bandset_number is False when triggered by action
    if bandset_number is None or bandset_number is False:
        bandset_number = cfg.project_registry[cfg.reg_active_bandset_number]
    if cfg.scp_training is None or cfg.scp_training.signature_catalog is None:
        cfg.mx.msg_war_5()
        return False
    elif cfg.temporary_roi is None:
        cfg.mx.msg_war_4()
        return None
    else:
        cfg.ui_utils.add_progress_bar()
        # get vector from ROI
        roi_path = cfg.rs.configurations.temp.temporary_file_path(
            name_suffix='.gpkg'
        )
        cfg.util_qgis.save_memory_layer_to_geopackage(
            cfg.temporary_roi, roi_path
        )
        # calculate signature
        if cfg.project_registry[cfg.reg_signature_calculation_check] == 2:
            calculate_signature = True
        else:
            calculate_signature = False
        cfg.logger.log.debug(
            'bandset number: %s; bandset catalog: %s; '
            'bandset count: %s; bandset: %s'
            % (str(bandset_number), str(cfg.bandset_catalog),
               str(cfg.bandset_catalog.get_bandset_count()),
               str(cfg.bandset_catalog.get(bandset_number))
               )
        )
        # save previous catalog file
        cfg.scp_training.save_temporary_signature_catalog()
        signature_catalog = cfg.scp_training.signature_catalog_copy()
        class_name = cfg.project_registry[cfg.reg_roi_macroclass_name]
        macroclass_name = cfg.project_registry[cfg.reg_roi_macroclass_name]
        # save roi to new catalog
        try:
            signature_catalog.import_vector(
                file_path=roi_path, macroclass_value=int(
                    cfg.project_registry[cfg.reg_roi_macroclass_id]
                ),
                class_value=int(cfg.project_registry[cfg.reg_roi_class_id]),
                macroclass_name=macroclass_name, class_name=class_name,
                calculate_signature=calculate_signature
            )
            if cfg.rs.configurations.action:
                cfg.scp_training.set_signature_catalog(
                    signature_catalog=signature_catalog
                )
                clear_scp_dock_rubber()
                cfg.dock_class_simpl_dlg.ui.undo_save_Button.setEnabled(
                    True
                )
                cfg.dock_class_simpl_dlg.ui.redo_save_Button.setEnabled(
                    False
                )
                cfg.project_registry[cfg.reg_roi_class_id] = int(
                    cfg.project_registry[cfg.reg_roi_class_id]) + 1
                # create table tree
                cfg.scp_training.roi_signature_table_tree()
                # save training input
                if (cfg.project_registry[cfg.reg_save_training_input_check]
                        == 2):
                    cfg.scp_training.save_signature_catalog()
        except Exception as err:
            cfg.logger.log.error(str(err))
        cfg.ui_utils.remove_progress_bar(sound=False)
        return None


# undo training modifications
# noinspection PyTypeChecker
def undo_saved_roi():
    answer = cfg.util_qt.question_box(
        QApplication.translate('semiautomaticclassificationplugin',
                               'Undo save ROI'),
        QApplication.translate('semiautomaticclassificationplugin',
                               'Are you sure you want to undo?')
    )
    if answer is True:
        cfg.logger.log.debug('undo')
        # training input undo
        cfg.scp_training.undo()
        # save training input
        if cfg.project_registry[cfg.reg_save_training_input_check] == 2:
            cfg.scp_training.save_signature_catalog()


# restore training buffered
# noinspection PyTypeChecker
def redo_saved_roi():
    answer = cfg.util_qt.question_box(
        QApplication.translate('semiautomaticclassificationplugin',
                               'Redo save ROI'),
        QApplication.translate('semiautomaticclassificationplugin',
                               'Are you sure you want to redo?')
    )
    if answer is True:
        cfg.logger.log.debug('redo')
        # training input redo
        cfg.scp_training.redo()
        # save training input
        if cfg.project_registry[cfg.reg_save_training_input_check] == 2:
            cfg.scp_training.save_signature_catalog()

# create a class (Save button of the simplified panel): the class gets an ID
# and a name, the ROIs drawn afterwards are added to it
def create_class():
    if cfg.scp_training is None or cfg.scp_training.signature_catalog is None:
        # no training input yet: ask where to create it, then go on
        _roi_message('No training file yet: choose where to create it.')
        create_training_input()
        if (cfg.scp_training is None
                or cfg.scp_training.signature_catalog is None):
            return False
    ui = cfg.dock_class_simpl_dlg.ui
    class_id = int(ui.ROI_Macroclass_ID_spin.value())
    name = str(ui.ROI_Macroclass_line.text()).strip()
    if not name:
        _roi_message('Enter a name for the class.', Qgis.MessageLevel.Warning)
        return False
    catalog = cfg.scp_training.signature_catalog
    if class_id in catalog.macroclasses:
        _roi_message(tr('The class %s already exists: each class is '
                        'unique.') % class_id, Qgis.MessageLevel.Warning)
        update_create_button()
        return False
    if name.casefold() in [
            str(n).casefold() for n in catalog.macroclasses.values()]:
        _roi_message(tr('A class named "%s" already exists: each class '
                        'is unique.') % name, Qgis.MessageLevel.Warning)
        update_create_button()
        return False
    cfg.project_registry[cfg.reg_roi_macroclass_id] = class_id
    cfg.project_registry[cfg.reg_roi_macroclass_name] = name
    catalog.macroclasses[class_id] = name
    if class_id not in catalog.macroclasses_color_string:
        catalog.macroclasses_color_string[class_id] = (
            cfg.rs.shared_tools.random_color()
        )
    cfg.scp_training.roi_signature_table_tree()
    if cfg.project_registry[cfg.reg_save_training_input_check] == 2:
        cfg.scp_training.save_signature_catalog()
    _roi_message(
        tr('Class %s (%s) created: draw its ROIs with Polygon or Circle, the '
           'right click adds each ROI to it. For another class, change the '
           'number and the name, then Save.') % (class_id, name)
    )
    return True


# add the ROI just drawn to the class chosen in the panel
def add_roi_to_class():
    if dock_progress.is_active():
        clear_scp_dock_rubber()
        cfg.temporary_roi = None
        _roi_message('Wait for the running processing to finish.',
                     Qgis.MessageLevel.Warning)
        return False
    ui = cfg.dock_class_simpl_dlg.ui
    ok = cfg.scp_training is not None
    class_id = int(ui.ROI_Macroclass_ID_spin.value())
    catalog = None
    if ok:
        catalog = cfg.scp_training.signature_catalog
        ok = catalog is not None and class_id in catalog.macroclasses
    if not ok:
        clear_scp_dock_rubber()
        cfg.temporary_roi = None
        _roi_message(
            'Create the class first: enter its number and name, then click '
            'Save. The ROI was not added.', Qgis.MessageLevel.Warning
        )
        return False
    # use the registered name of the class
    cfg.project_registry[cfg.reg_roi_macroclass_id] = class_id
    cfg.project_registry[cfg.reg_roi_macroclass_name] = (
        catalog.macroclasses[class_id]
    )
    save_roi_to_training()
    return True
