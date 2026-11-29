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
"""Download products.

Allows for downloading products such as Landsat and Sentinel-2 datasets.
"""

from qgis.PyQt.QtWidgets import QApplication

from .download_login import (
    remember_user_earthdata,
    remember_user_earthdata_checkbox,
    remember_user_copernicus,
    remember_user_copernicus_checkbox
)
from .download_area import (
    add_rubber_polygon,
    clear_canvas_poly,
    pointer_active,
    pointer_left_click,
    pointer_right_click,
    pointer_click_lr,
    pointer_click_ul,
    show_area,
    show_hide_area
)
from .download_search import (
    check_all_bands,
    find_images,
    perform_query
)
from .download_table import (
    clear_table,
    filter_table,
    remove_image_from_table,
    import_table_text,
    export_table_to_text,
    save_download_table,
    open_download_table
)
from .download_preview import (
    display_images,
    table_click,
    display_sentinel2,
    display_nasa_images,
    display_mpc_images,
    preview_in_label,
    display_osm,
    onthefly_georef_image,
    download_nasa_thumbnail,
    download_mpc_thumbnail
)

cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])

__all__ = [
    'remember_user_earthdata',
    'remember_user_earthdata_checkbox',
    'remember_user_copernicus',
    'remember_user_copernicus_checkbox',
    'add_rubber_polygon',
    'clear_canvas_poly',
    'pointer_active',
    'pointer_left_click',
    'pointer_right_click',
    'pointer_click_lr',
    'pointer_click_ul',
    'show_area',
    'show_hide_area',
    'check_all_bands',
    'find_images',
    'perform_query',
    'clear_table',
    'filter_table',
    'remove_image_from_table',
    'import_table_text',
    'export_table_to_text',
    'save_download_table',
    'open_download_table',
    'display_images',
    'table_click',
    'display_sentinel2',
    'display_nasa_images',
    'display_mpc_images',
    'preview_in_label',
    'display_osm',
    'onthefly_georef_image',
    'download_nasa_thumbnail',
    'download_mpc_thumbnail',
    'download_images_action',
    'export_links',
    'download_images',
]


""" Download """


# download images in table
def download_images_action():
    download_images(exporter=False)


# export links
def export_links():
    download_images(exporter=True)


# download images in table
# noinspection PyTypeChecker
def download_images(exporter=False):
    band_list = []
    if cfg.dialog.ui.checkBoxs_band_1.isChecked():
        band_list.append('01')
    if cfg.dialog.ui.checkBoxs_band_2.isChecked():
        band_list.append('02')
    if cfg.dialog.ui.checkBoxs_band_3.isChecked():
        band_list.append('03')
    if cfg.dialog.ui.checkBoxs_band_4.isChecked():
        band_list.append('04')
    if cfg.dialog.ui.checkBoxs_band_5.isChecked():
        band_list.append('05')
    if cfg.dialog.ui.checkBoxs_band_6.isChecked():
        band_list.append('06')
    if cfg.dialog.ui.checkBoxs_band_7.isChecked():
        band_list.append('07')
    if cfg.dialog.ui.checkBoxs_band_8.isChecked():
        band_list.append('08')
    if cfg.dialog.ui.checkBoxs_band_8A.isChecked():
        band_list.append('8A')
    if cfg.dialog.ui.checkBoxs_band_9.isChecked():
        band_list.append('09')
    if cfg.dialog.ui.checkBoxs_band_10.isChecked():
        band_list.append('10')
    if cfg.dialog.ui.checkBoxs_band_11.isChecked():
        band_list.append('11')
    if cfg.dialog.ui.checkBoxs_band_12.isChecked():
        band_list.append('12')
    if cfg.dialog.ui.virtual_download_checkBox.isChecked():
        virtual_download = True
        try:
            left = float(cfg.dialog.ui.UX_lineEdit_3.text())
            top = float(cfg.dialog.ui.UY_lineEdit_3.text())
            right = float(cfg.dialog.ui.LX_lineEdit_3.text())
            bottom = float(cfg.dialog.ui.LY_lineEdit_3.text())
            _extent_coordinate_list = [left, top, right, bottom]
            # TODO implement coordinate projection
            _extent_coordinate_list = None
        except Exception as err:
            cfg.log_exception(err)
            _extent_coordinate_list = None
    else:
        virtual_download = False
        _extent_coordinate_list = None
    proxy_host = None
    proxy_port = None
    proxy_user = None
    proxy_password = None
    cfg.util_qgis.get_qgis_proxy_settings()
    if str(cfg.proxy_enabled) == 'true' and len(cfg.proxy_host) > 0:
        if len(cfg.proxy_user) > 0:
            proxy_user = cfg.proxy_user
            proxy_password = cfg.proxy_password
            proxy_host = cfg.proxy_host
            proxy_port = cfg.proxy_port
        else:
            proxy_host = cfg.proxy_host
            proxy_port = cfg.proxy_port
    nasa_user = cfg.dialog.ui.user_earthdata_lineEdit.text()
    if len(nasa_user) == 0:
        nasa_user = None
    nasa_password = cfg.dialog.ui.password_earthdata_lineEdit.text()
    if len(nasa_password) == 0:
        nasa_password = None
    copernicus_user = cfg.dialog.ui.user_copernicus_lineEdit.text()
    if len(copernicus_user) == 0:
        copernicus_user = None
    copernicus_password = cfg.dialog.ui.password_copernicus_lineEdit.text()
    if len(copernicus_password) == 0:
        copernicus_password = None
    table = cfg.dialog.ui.download_images_tableWidget
    count = table.rowCount()
    if count > 0:
        output_path = cfg.util_qt.get_existing_directory(
            None, QApplication.translate(
                'semiautomaticclassificationplugin',
                'Download the images in the table '
                '(requires internet connection)'
            )
        )
        if output_path is not False:
            preview_box = cfg.dialog.ui.download_if_preview_in_legend_checkBox
            if preview_box.isChecked():
                uid_list = []
                for row in range(count):
                    image_id = str(table.item(row, 1).text())
                    if cfg.util_qgis.select_layer_by_name(
                            image_id, True
                    ) is not None:
                        uid_list.append(str(table.item(row, 14).text()))
                enum_list = []
                for n, uid in enumerate(cfg.download_table.uid):
                    if str(uid) in uid_list:
                        enum_list.append(n)
                filtered = cfg.download_table[enum_list]
            else:
                filtered = cfg.download_table
            cfg.ui_utils.add_progress_bar()
            output = cfg.rs.download_products.download(
                product_table=filtered, output_path=output_path,
                exporter=exporter, band_list=band_list,
                virtual_download=virtual_download,
                extent_coordinate_list=_extent_coordinate_list,
                proxy_host=proxy_host, proxy_port=proxy_port,
                proxy_user=proxy_user, proxy_password=proxy_password,
                nasa_user=nasa_user, nasa_password=nasa_password,
                copernicus_user=copernicus_user,
                copernicus_password=copernicus_password
            )
            if not cfg.rs.configurations.action:
                cfg.ui_utils.remove_progress_bar(smtp=str(__name__))
            if output.check:
                if cfg.dialog.ui.preprocess_checkBox.isChecked():
                    preprocess = True
                else:
                    preprocess = False
                if cfg.dialog.ui.load_in_QGIS_checkBox.isChecked():
                    load_in_qgis = True
                else:
                    load_in_qgis = False
                if preprocess:
                    if output.extra is not None:
                        # preprocess
                        directories = output.extra['directory_paths']
                        for directory in directories:
                            cfg.image_conversion.populate_table(directory)
                            base_directory = cfg.utils.directory_name(
                                directory
                            )
                            process_directory = '%s/RT_%s' % (
                                base_directory, cfg.utils.base_name(directory)
                            )
                            cfg.image_conversion.perform_conversion(
                                output_path=process_directory,
                                load_in_qgis=load_in_qgis
                            )
                            cfg.util_qt.clear_table(
                                cfg.dialog.ui.bands_tableWidget
                            )
                else:
                    if cfg.dialog.ui.create_bandset_checkBox_2.isChecked():
                        if output.extra is not None:
                            # preprocess
                            output_raster_lists = output.extra[
                                'output_raster_lists']
                            directories = output.extra['directory_paths']
                            for n, output_raster_dic in enumerate(
                                    output_raster_lists):
                                satellite, output_raster_list = next(
                                    iter(output_raster_dic.items()))
                                bandset_number = cfg.project_registry[
                                    cfg.reg_bandset_count]
                                # check empty bandset
                                bandset_x = (
                                    cfg.bandset_catalog.get_bandset_by_number(
                                        bandset_number
                                    )
                                )
                                if bandset_x is None:
                                    try:
                                        # create bandset
                                        cfg.bandset_catalog.create_bandset(
                                            paths=output_raster_list,
                                            bandset_number=bandset_number,
                                            insert=False,
                                            wavelengths=satellite
                                        )
                                    except Exception as err:
                                        cfg.mx.msg_err_5()
                                        cfg.logger.log.error(str(err))
                                else:
                                    bands = bandset_x.bands
                                    if bands is None or bands.shape[0] == 0:
                                        try:
                                            # create bandset
                                            cfg.bandset_catalog.create_bandset(
                                                paths=output_raster_list,
                                                bandset_number=bandset_number,
                                                insert=False,
                                                wavelengths=satellite
                                            )
                                        except Exception as err:
                                            cfg.mx.msg_err_5()
                                            cfg.logger.log.error(str(err))
                                    else:
                                        bandset_number += 1
                                        try:
                                            # create bandset
                                            cfg.bandset_catalog.create_bandset(
                                                paths=output_raster_list,
                                                bandset_number=bandset_number,
                                                insert=False,
                                                wavelengths=satellite
                                            )
                                        except Exception as err:
                                            cfg.mx.msg_err_5()
                                            cfg.logger.log.error(str(err))
                                # create table
                                cfg.project_registry[
                                    cfg.reg_active_bandset_number] = (
                                    bandset_number)
                                cfg.bst.band_set_to_table(bandset_number)
                    if load_in_qgis:
                        if output.paths is not None:
                            for x_path in output.paths:
                                cfg.util_qgis.add_raster_layer(x_path)
            cfg.ui_utils.remove_progress_bar(
                smtp=str(__name__), failed=not output.check
            )

