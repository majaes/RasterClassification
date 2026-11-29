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
"""Band set.

This tool allows for band set definition.

The code is split in the modules bandset_common, bandset_table,
bandset_wavelength, bandset_files and bandset_edit; the names are re-exported
here because the rest of the plugin uses them as attributes of this module
(cfg.bst). The tools (virtual raster, stack) stay here.
"""

from qgis.PyQt.QtWidgets import QApplication

cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])
from .bandset_common import (
    RASTER_EXTENSIONS,
    RASTER_FILTER,
    bandset_uid,
    check_accepted
)
from .bandset_table import (
    add_band_set_tab,
    add_band_set_tab_simplified,
    retranslate_table,
    edited_bandset,
    filter_table,
    band_set_to_table,
    band_set_to_table_simplified,
    change_bandset_tab
)
from .bandset_wavelength import (
    add_satellite_to_combo,
    add_unit_to_combo,
    satellite_wavelength,
    set_satellite_wavelength,
    set_satellite_wavelength_simplified,
    auto_detect_satellite,
    suggest_satellite_by_band_count,
    satellite_unit,
    set_band_unit,
    set_bandset_date,
    edit_bandset_date,
    edit_bandset_root,
    set_custom_wavelength_action
)
from .bandset_files import (
    add_file_to_band_set_action,
    add_loaded_band_to_bandset,
    _create_bandset,
    _loading_cancelled,
    add_file_to_band_set,
    _file_band_count,
    _add_file_to_band_set,
    select_all_bands
)
from .bandset_edit import (
    change_bandset_table_action,
    change_bandset_tab_action,
    add_bandset_tab_action,
    clear_bandset_action,
    clear_bandset,
    remove_bandsets,
    delete_bandset_tab,
    export_bandset,
    import_bandset,
    move_down_bandset,
    move_up_bandset,
    move_down_band,
    move_up_band,
    sort_bands_by_name,
    remove_band,
    sort_bandsets_by_date,
    add_composite
)

__all__ = [
    'RASTER_EXTENSIONS',
    'RASTER_FILTER',
    'bandset_uid',
    'check_accepted',
    'add_band_set_tab',
    'add_band_set_tab_simplified',
    'retranslate_table',
    'edited_bandset',
    'filter_table',
    'band_set_to_table',
    'band_set_to_table_simplified',
    'change_bandset_tab',
    'add_satellite_to_combo',
    'add_unit_to_combo',
    'satellite_wavelength',
    'set_satellite_wavelength',
    'set_satellite_wavelength_simplified',
    'auto_detect_satellite',
    'suggest_satellite_by_band_count',
    'satellite_unit',
    'set_band_unit',
    'set_bandset_date',
    'edit_bandset_date',
    'edit_bandset_root',
    'set_custom_wavelength_action',
    'add_file_to_band_set_action',
    'add_loaded_band_to_bandset',
    '_create_bandset',
    '_loading_cancelled',
    'add_file_to_band_set',
    '_file_band_count',
    '_add_file_to_band_set',
    'select_all_bands',
    'change_bandset_table_action',
    'change_bandset_tab_action',
    'add_bandset_tab_action',
    'clear_bandset_action',
    'clear_bandset',
    'remove_bandsets',
    'delete_bandset_tab',
    'export_bandset',
    'import_bandset',
    'move_down_bandset',
    'move_up_bandset',
    'move_down_band',
    'move_up_band',
    'sort_bands_by_name',
    'remove_band',
    'sort_bandsets_by_date',
    'add_composite',
    'virtual_raster_bandset',
    'stack_bandset',
    'perform_bandset_tools',
    'bandset_tools'
]


""" Tools """


# create virtual raster
# noinspection PyTypeChecker
def virtual_raster_bandset(output_path=None, bandset_number=None):
    if bandset_number is None:
        bandset_number = cfg.project_registry[cfg.reg_active_bandset_number]
    if output_path is None:
        vrt_file = cfg.util_qt.get_save_file_name(
            None, QApplication.translate('semiautomaticclassificationplugin',
                                         'Save virtual raster'
                                         ), '', '*.vrt', 'vrt'
        )
    else:
        vrt_file = output_path
    if vrt_file is not False:
        if not vrt_file.lower().endswith('.vrt'):
            vrt_file += '.vrt'
        try:
            cfg.bandset_catalog.create_virtual_raster(
                bandset_number=bandset_number, output_path=vrt_file
            )
        except Exception as err:
            cfg.mx.msg_err_5()
            cfg.logger.log.error(str(err))
        return vrt_file
    else:
        return None


# stack bandset
# noinspection PyTypeChecker
def stack_bandset(output_path=None, bandset_number=None):
    if bandset_number is None:
        bandset_number = cfg.project_registry[cfg.reg_active_bandset_number]
    if output_path is None:
        tif_file = cfg.util_qt.get_save_file_name(
            None, QApplication.translate('semiautomaticclassificationplugin',
                                         'Save raster'), '', '*.tif', 'tif'
        )
    else:
        tif_file = output_path
    if tif_file is not False:
        if not tif_file.lower().endswith('.tif'):
            tif_file += '.tif'
        try:
            cfg.bandset_catalog.create_bandset_stack(
                bandset_number=bandset_number, output_path=tif_file
            )
        except Exception as err:
            cfg.mx.msg_err_5()
            cfg.logger.log.error(str(err))
        return tif_file
    else:
        return None


# button perform bandset tools
# noinspection PyTypeChecker
def perform_bandset_tools():
    if (cfg.dialog.ui.overview_raster_bandset_checkBox.isChecked() is False
            and cfg.dialog.ui.stack_raster_bandset_checkBox.isChecked() is
            False
            and cfg.dialog.ui.virtual_raster_bandset_checkBox.isChecked() is
            False):
        cfg.mx.msg_war_8()
    elif (cfg.dialog.ui.overview_raster_bandset_checkBox.isChecked() is True
          and cfg.dialog.ui.stack_raster_bandset_checkBox.isChecked() is False
          and cfg.dialog.ui.virtual_raster_bandset_checkBox.isChecked() is
          False):
        # build overview
        cfg.bandset_catalog.build_bandset_band_overview(
            bandset_number=cfg.project_registry[cfg.reg_active_bandset_number]
        )
    else:
        directory = cfg.util_qt.get_existing_directory()
        if directory is not False:
            cfg.ui_utils.add_progress_bar()
            bandset_tools(directory, batch=False)
            cfg.ui_utils.remove_progress_bar()


# perform bandset tools
def bandset_tools(output_directory, bandset_number=None, batch=True):
    if batch:
        cfg.ui_utils.add_progress_bar()
    cfg.logger.log.info('bandset_tools: %s' % output_directory)
    if bandset_number is None:
        bandset_number = cfg.project_registry[cfg.reg_active_bandset_number]
    name = cfg.bandset_catalog.get_name(bandset_number)
    if cfg.rs.configurations.action:
        if cfg.dialog.ui.virtual_raster_bandset_checkBox.isChecked() is True:
            virtual_raster_bandset(
                ''.join(
                    [output_directory, '/', name, '_', 'virtual_rast',
                     '.vrt']
                )
            )
    if cfg.rs.configurations.action:
        if cfg.dialog.ui.stack_raster_bandset_checkBox.isChecked() is True:
            stack_bandset(
                ''.join(
                    [output_directory, '/', name, '_', 'stack_raster',
                     '.tif']
                )
            )
    if cfg.rs.configurations.action:
        if cfg.dialog.ui.overview_raster_bandset_checkBox.isChecked() is True:
            # build overview
            cfg.bandset_catalog.build_bandset_band_overview(
                bandset_number=cfg.project_registry[
                    cfg.reg_active_bandset_number]
            )
    if not batch:
        cfg.ui_utils.remove_progress_bar(smtp=str(__name__))
        cfg.mx.msg_inf_6()
