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
"""Download products: preview and display of images.
"""

from re import sub

from qgis.PyQt.QtWidgets import QApplication

cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])

from .download_preview_thumbs import (
    preview_in_label, display_osm, onthefly_georef_image,
    download_nasa_thumbnail, download_mpc_thumbnail
)

__all__ = [
    'display_images', 'table_click', 'display_sentinel2',
    'display_nasa_images', 'display_mpc_images', 'preview_in_label',
    'display_osm', 'onthefly_georef_image', 'download_nasa_thumbnail',
    'download_mpc_thumbnail'
]

# display images
# noinspection PyTypeChecker
def display_images():
    table = cfg.dialog.ui.download_images_tableWidget
    ids = []
    for image_id in table.selectedIndexes():
        ids.append(image_id.row())
    image_ids = set(ids)
    if len(image_ids) > 0:
        progress_step = 100 / len(image_ids)
        cfg.ui_utils.add_progress_bar()
        # disable map canvas render for speed
        cfg.map_canvas.setRenderFlag(False)
        progress = 0
        for image_id in image_ids:
            sat = str(table.item(image_id, 0).text())
            if sat == cfg.rs.configurations.sentinel2:
                display_sentinel2(image_id)
            elif (sat == cfg.rs.configurations.landsat_hls
                  or sat == cfg.rs.configurations.sentinel2_hls):
                display_nasa_images(image_id)
            elif (sat in cfg.rs.configurations.custom_stac_sources
                  or sat == cfg.rs.configurations.landsat_mpc
                  or sat == cfg.rs.configurations.sentinel2_aws
                  or sat == cfg.rs.configurations.sentinel2_mpc
                  or sat == cfg.rs.configurations.modis_09q1_mpc
                  or sat == cfg.rs.configurations.modis_11a2_mpc
                  or sat == cfg.rs.configurations.aster_l1t_mpc
                  or sat == cfg.rs.configurations.cop_dem_glo_30_mpc):
                display_mpc_images(image_id)
            progress = progress + progress_step
            cfg.ui_utils.update_bar(
                progress, QApplication.translate(
                    'semiautomaticclassificationplugin', 'Downloading ...'
                )
            )
        cfg.ui_utils.remove_progress_bar(sound=False)
        cfg.map_canvas.setRenderFlag(True)
        cfg.map_canvas.refresh()


# table click
# noinspection PyTypeChecker
def table_click():
    table = cfg.dialog.ui.download_images_tableWidget
    row = table.currentRow()
    selected_ids = []
    for tI in table.selectedIndexes():
        selected_ids.append(tI.row())
    image_ids = set(selected_ids)
    if row >= 0 and not len(image_ids) > 1:
        cfg.ui_utils.add_progress_bar()
        cfg.ui_utils.update_bar(10, QApplication.translate(
            'semiautomaticclassificationplugin', 'Downloading ...'))
        sat = str(table.item(row, 0).text())
        if sat == cfg.rs.configurations.sentinel2:
            display_sentinel2(row, True)
        elif (sat == cfg.rs.configurations.landsat_hls
              or sat == cfg.rs.configurations.sentinel2_hls):
            display_nasa_images(row, True)
        elif (sat in cfg.rs.configurations.custom_stac_sources
              or sat == cfg.rs.configurations.landsat_mpc
              or sat == cfg.rs.configurations.sentinel2_aws
              or sat == cfg.rs.configurations.sentinel2_mpc
              or sat == cfg.rs.configurations.modis_09q1_mpc
              or sat == cfg.rs.configurations.modis_11a2_mpc
              or sat == cfg.rs.configurations.aster_l1t_mpc
              or sat == cfg.rs.configurations.cop_dem_glo_30_mpc):
            display_mpc_images(row, True)
        cfg.ui_utils.remove_progress_bar(sound=False)


""" Additional functions """


# proxy settings
def _proxy_settings():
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
    return proxy_host, proxy_port, proxy_user, proxy_password


# georeference the downloaded preview and add it to the project
def _georef_preview(table, row, image_output, image_name):
    min_lat = str(table.item(row, 7).text())
    min_lon = str(table.item(row, 8).text())
    max_lat = str(table.item(row, 9).text())
    max_lon = str(table.item(row, 10).text())
    onthefly_georef_image(
        image_output, '%s.vrt' % image_output, min_lon, max_lon,
        min_lat, max_lat
    )
    if cfg.utils.check_file('%s.vrt' % image_output):
        cfg.util_qgis.add_raster_layer(
            '%s.vrt' % image_output, image_name
        )


# preview from google storage
def _preview_google_storage(
        table, row, url, image_output, image_name, preview,
        proxy_host, proxy_port, proxy_user, proxy_password
):
    check = cfg.rs.configurations.multiprocess.multi_download_file(
        url_list=[url], output_path_list=[image_output], timeout=2,
        proxy_host=proxy_host, proxy_port=proxy_port,
        proxy_user=proxy_user, proxy_password=proxy_password
    )
    if check is not False:
        if preview:
            preview_in_label(image_output)
            return image_output
        _georef_preview(table, row, image_output, image_name)
    return None


# preview from copernicus
def _preview_copernicus(
        table, row, url, image_output, image_name, preview,
        proxy_host, proxy_port, proxy_user, proxy_password
):
    copernicus_user = cfg.dialog.ui.user_copernicus_lineEdit.text()
    if len(copernicus_user) == 0:
        copernicus_user = None
    copernicus_password = (
        cfg.dialog.ui.password_copernicus_lineEdit.text()
    )
    if len(copernicus_password) == 0:
        copernicus_password = None
    (access_token,
     session_state) = cfg.rs.download_products.get_copernicus_token(
        user=copernicus_user, password=copernicus_password
    )
    check = cfg.rs.configurations.multiprocess.multi_download_file(
        url_list=[url], output_path_list=[image_output],
        access_token=access_token, copernicus=True, timeout=2,
        proxy_host=proxy_host, proxy_port=proxy_port,
        proxy_user=proxy_user, proxy_password=proxy_password
    )
    result = None
    if check is not False:
        if preview:
            preview_in_label(image_output)
            result = image_output
        else:
            _georef_preview(table, row, image_output, image_name)
    # the token of the session is released also for a preview
    if access_token is not None:
        cfg.rs.download_products.delete_copernicus_token(
            access_token, session_state, proxy_host=proxy_host,
            proxy_port=proxy_port, proxy_user=proxy_user,
            proxy_password=proxy_password
        )
    return result


# display granule preview
def display_sentinel2(row, preview=False):
    proxy_host, proxy_port, proxy_user, proxy_password = _proxy_settings()
    table = cfg.dialog.ui.download_images_tableWidget
    image_name = str(table.item(row, 1).text())
    if image_name[0:4] == 'L1C_' or image_name[0:4] == 'L2A_':
        image_id = '%s_p.jp2' % image_name
    else:
        image_id = '%s_p.jp2' % image_name
    url = str(table.item(row, 13).text())
    # image preview
    image_output = '%s/%s' % (cfg.rs.configurations.temp.dir, image_id)
    if preview is True and cfg.utils.check_file(image_output):
        preview_in_label(image_output)
        return image_output
    if cfg.utils.check_file('%s.vrt' % image_output) or cfg.utils.check_file(
            '%s.vrt' % sub(r'\.jp2$', '.png', str(image_output))
    ):
        layer = cfg.util_qgis.select_layer_by_name(image_name)
        if layer is not None:
            cfg.util_qgis.set_layer_visible(layer, True)
            cfg.util_qgis.move_layer_to_top(layer)
            return None
        else:
            cfg.util_qgis.add_raster_layer('%s.vrt' % image_output, image_name)
            return None
    else:
        if 'storage.googleapis.com' in url:
            return _preview_google_storage(
                table, row, url, image_output, image_name, preview,
                proxy_host, proxy_port, proxy_user, proxy_password
            )
        elif 'copernicus' in url:
            return _preview_copernicus(
                table, row, url, image_output, image_name, preview,
                proxy_host, proxy_port, proxy_user, proxy_password
            )
        return None


# display images
def display_nasa_images(row, preview=False):
    table = cfg.dialog.ui.download_images_tableWidget
    sat = str(table.item(row, 0).text())
    image_id = str(table.item(row, 1).text())
    min_lat = str(table.item(row, 7).text())
    min_lon = str(table.item(row, 8).text())
    max_lat = str(table.item(row, 9).text())
    max_lon = str(table.item(row, 10).text())
    url = str(table.item(row, 13).text())
    # image preview
    image_output = '%s/%s_thumb.jpg' % (
        cfg.rs.configurations.temp.dir, image_id
    )
    if preview is True and cfg.utils.check_file(image_output):
        preview_in_label(image_output)
        return image_output
    elif cfg.utils.check_file(
            '%s/%s.vrt' % (cfg.rs.configurations.temp.dir, image_id)
    ):
        layer = cfg.util_qgis.select_layer_by_name(image_id)
        if layer is not None:
            cfg.util_qgis.set_layer_visible(layer, True)
            cfg.util_qgis.move_layer_to_top(layer)
            return None
        else:
            r = cfg.util_qgis.add_raster_layer(
                '%s/%s.vrt' % (cfg.rs.configurations.temp.dir, image_id)
            )
            cfg.util_qgis.set_raster_color_composite(r, 1, 2, 3)
            return None
    else:
        download_nasa_thumbnail(
            image_id, min_lat, min_lon, max_lat, max_lon, url, sat, preview
        )
        if cfg.utils.check_file(
                '%s/%s.vrt' % (cfg.rs.configurations.temp.dir, image_id)
        ):
            r = cfg.util_qgis.add_raster_layer(
                '%s/%s.vrt' % (cfg.rs.configurations.temp.dir, image_id)
            )
            cfg.util_qgis.set_raster_color_composite(r, 1, 2, 3)
        return None


# display images
def display_mpc_images(row, preview=False):
    table = cfg.dialog.ui.download_images_tableWidget
    sat = str(table.item(row, 0).text())
    image_id = str(table.item(row, 1).text())
    min_lat = str(table.item(row, 7).text())
    min_lon = str(table.item(row, 8).text())
    max_lat = str(table.item(row, 9).text())
    max_lon = str(table.item(row, 10).text())
    url = str(table.item(row, 13).text())
    # image preview
    image_output = '%s/%s_thumb.jpg' % (
        cfg.rs.configurations.temp.dir, image_id
    )
    if preview is True and cfg.utils.check_file(image_output):
        preview_in_label(image_output)
        return image_output
    elif cfg.utils.check_file(
            '%s/%s.vrt' % (cfg.rs.configurations.temp.dir, image_id)
    ):
        layer = cfg.util_qgis.select_layer_by_name(image_id)
        if layer is not None:
            cfg.util_qgis.set_layer_visible(layer, True)
            cfg.util_qgis.move_layer_to_top(layer)
            return None
        else:
            r = cfg.util_qgis.add_raster_layer(
                '%s/%s.vrt' % (cfg.rs.configurations.temp.dir, image_id)
            )
            cfg.util_qgis.set_raster_color_composite(r, 1, 2, 3)
            return None
    else:
        download_mpc_thumbnail(
            image_id, min_lat, min_lon, max_lat, max_lon, url, sat, preview
        )
        if cfg.utils.check_file(
                '%s/%s.vrt' % (cfg.rs.configurations.temp.dir, image_id)
        ):
            r = cfg.util_qgis.add_raster_layer(
                '%s/%s.vrt' % (cfg.rs.configurations.temp.dir, image_id)
            )
            cfg.util_qgis.set_raster_color_composite(r, 1, 2, 3)
        return None
