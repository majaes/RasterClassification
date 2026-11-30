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


from .utils_composite import (
    set_rgb_color_composite, remove_rgb_color_composite,
    create_rgb_color_composite
)
from .utils_files import (
    remove_file, check_file, directory_name, base_name, absolute_to_relative,
    get_gdal_path_for_mac
)
from .utils_point import check_point_in_image, project_qgis_point_coordinates
from .utils_qgis_ui import (
    refresh_vector_layer, refresh_vector_fields,
    refresh_edit_raster_vector_fields,
    refresh_raster_zonal_stats_vector_fields, classification_raster_symbol
)
from .utils_system import (
    get_time, get_date, find_available_ram, find_available_processors,
    random_integer, random_color, total_memory_mb, limit_ram,
    default_ram
)

cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])

__all__ = [
    'get_time', 'get_date', 'refresh_vector_layer', 'refresh_vector_fields',
    'refresh_edit_raster_vector_fields',
    'refresh_raster_zonal_stats_vector_fields',
    'classification_raster_symbol', 'check_point_in_image',
    'project_qgis_point_coordinates', 'set_rgb_color_composite',
    'remove_rgb_color_composite', 'create_rgb_color_composite',
    'read_project_variables', 'find_available_ram',
    'find_available_processors', 'random_integer', 'random_color',
    'total_memory_mb', 'limit_ram', 'default_ram',
    'remove_file', 'check_file', 'directory_name', 'base_name',
    'absolute_to_relative', 'get_gdal_path_for_mac'
]


# read variables from project instance
def read_project_variables():
    for r in cfg.project_registry:
        try:
            cfg.project_registry[r] = cfg.util_qgis.read_project_variable(
                r, cfg.project_registry[r]
            )
        except Exception as err:
            cfg.logger.log.debug('error: %s' % str(err))
    cfg.logger.log.debug('project_registry: %s' % str(cfg.project_registry))
    # set RGB list
    cfg.util_qt.set_combobox_items(
        cfg.rgb_combo, cfg.project_registry[cfg.reg_rgb_list]
    )
    cfg.dock_class_simpl_dlg.ui.ROI_Macroclass_ID_spin.setValue(
        int(cfg.project_registry[cfg.reg_roi_macroclass_id])
    )
    cfg.project_registry[cfg.reg_roi_macroclass_name] = (
        cfg.project_registry)[cfg.reg_roi_class_name]
    # ROI macroclass info field
    cfg.dock_class_simpl_dlg.ui.ROI_Macroclass_line.setText(
        cfg.project_registry[cfg.reg_roi_macroclass_name]
    )
    # restore active bandset number
    active_bandset_number = cfg.project_registry[cfg.reg_active_bandset_number]
    # bandset restore
    for bandset_number in range(
            1, cfg.project_registry[cfg.reg_bandset_count] + 1
    ):
        cfg.logger.log.debug('bandset restore: %s' % str(bandset_number))
        bandset_key = '%s%s' % (cfg.reg_bandset, bandset_number)
        # import xml
        xml_file = cfg.rs.configurations.temp.temporary_file_path(
            name_suffix='.xml'
        )
        xml = cfg.util_qgis.read_project_variable(bandset_key, '')
        with open(xml_file, 'w', encoding='utf-8') as output_file:
            output_file.write(xml)
        # add empty bandset
        cfg.bst.add_band_set_tab(position=bandset_number)
        try:
            cfg.bandset_catalog.import_bandset_from_xml(
                bandset_number=bandset_number, xml_path=xml_file
            )
        except Exception as err:
            cfg.log_exception(err)
        cfg.bst.band_set_to_table(bandset_number)
    active_bandset_number = 1
    cfg.project_registry[cfg.reg_active_bandset_number] = 1
    cfg.logger.log.debug('bandset restore simplified')
    # add empty bandset
    cfg.bst.add_band_set_tab_simplified()
    cfg.bst.band_set_to_table_simplified()
    cfg.dialog.ui.bandset_number_spinBox.setValue(active_bandset_number)
    # training path restore
    if len(cfg.project_registry[cfg.reg_training_input_path]) > 0:
        cfg.scp_dock.open_signature_catalog_file(
            cfg.project_registry[cfg.reg_training_input_path],
            cfg.project_registry[cfg.reg_training_bandset_number]
        )
    # download table restore
    cfg.download_products.open_download_table()
