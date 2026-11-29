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
"""Download products: band selection and product search.
"""

from qgis.PyQt.QtWidgets import QApplication
# noinspection PyUnresolvedReferences
from qgis.core import QgsRectangle

from .download_area import clear_canvas_poly

cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])

# check all bands
def check_all_bands():
    if cfg.dialog.ui.checkBoxs_band_1.isChecked():
        state = 0
    else:
        state = 2
    for band in range(1, 13):
        name = f'checkBoxs_band_{band}'
        checkbox = getattr(cfg.dialog.ui, name)
        checkbox.setCheckState(cfg.util_qt.check_state_from_value(state))
    cfg.dialog.ui.ancillary_data_checkBox.setCheckState(
        cfg.util_qt.check_state_from_value(state))
    cfg.dialog.ui.checkBoxs_band_8A.setCheckState(
        cfg.util_qt.check_state_from_value(state))


""" Table """


# find images
def find_images():
    perform_query()


# read the query form
def _read_query_form():
    product_name = cfg.dialog.ui.landsat_satellite_combo.currentText()
    date_from_qt = cfg.dialog.ui.dateEdit_from.date()
    date_to_qt = cfg.dialog.ui.dateEdit_to.date()
    date_from = date_from_qt.toPyDate().strftime('%Y-%m-%d')
    date_to = date_to_qt.toPyDate().strftime('%Y-%m-%d')
    max_cloud_cover = int(cfg.dialog.ui.cloud_cover_spinBox.value())
    result_number = int(cfg.dialog.ui.result_number_spinBox_2.value())
    copernicus_user = cfg.dialog.ui.user_copernicus_lineEdit.text()
    if len(copernicus_user) == 0:
        copernicus_user = None
    copernicus_password = cfg.dialog.ui.password_copernicus_lineEdit.text()
    if len(copernicus_password) == 0:
        copernicus_password = None
    return (product_name, date_from, date_to, max_cloud_cover, result_number,
            copernicus_user, copernicus_password)


# check the search extent
def _check_search_extent():
    try:
        QgsRectangle(
            float(cfg.dialog.ui.UX_lineEdit_3.text()),
            float(cfg.dialog.ui.UY_lineEdit_3.text()),
            float(cfg.dialog.ui.LX_lineEdit_3.text()),
            float(cfg.dialog.ui.LY_lineEdit_3.text())
        )
    except Exception as err:
        cfg.log_exception(err)
        cfg.mx.msg_err_3()
        return False
    return True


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


# search the products, returns (failed, output)
def _search_products(
        product_name, date_from, date_to, max_cloud_cover, result_number,
        name_filter, proxy_host, proxy_port, proxy_user, proxy_password,
        copernicus_user, copernicus_password
):
    try:
        if name_filter:
            output = cfg.rs.download_products.search(
                product=product_name, date_from=date_from, date_to=date_to,
                max_cloud_cover=max_cloud_cover, result_number=result_number,
                name_filter=name_filter,
                proxy_host=proxy_host, proxy_port=proxy_port,
                proxy_user=proxy_user, proxy_password=proxy_password,
                copernicus_user=copernicus_user,
                copernicus_password=copernicus_password
            )
        else:
            output = cfg.rs.download_products.search(
                product=product_name, date_from=date_from, date_to=date_to,
                max_cloud_cover=max_cloud_cover, result_number=result_number,
                coordinate_list=[float(cfg.dialog.ui.UX_lineEdit_3.text()),
                                 float(cfg.dialog.ui.UY_lineEdit_3.text()),
                                 float(cfg.dialog.ui.LX_lineEdit_3.text()),
                                 float(cfg.dialog.ui.LY_lineEdit_3.text())],
                proxy_host=proxy_host, proxy_port=proxy_port,
                proxy_user=proxy_user, proxy_password=proxy_password,
                copernicus_user=copernicus_user,
                copernicus_password=copernicus_password
            )
    except Exception as err:
        cfg.mx.msg_box_error(
            QApplication.translate('semiautomaticclassificationplugin',
                                   'ERROR'), str(err)
        )
        cfg.logger.log.error(str(err))
        cfg.ui_utils.remove_progress_bar(sound=False)
        return True, None
    return False, output


# store the found products, None when there is no product
def _store_found_products(output):
    if output.check:
        product_table = output.extra['product_table']
        if cfg.download_table is None:
            cfg.download_table = product_table
        else:
            cfg.download_table = cfg.rs.table_manager.stack_product_table(
                product_list=[cfg.download_table, product_table]
            )
    else:
        return None
    return product_table


# add the products to the table
def _add_products_to_table(product_table):
    table = cfg.dialog.ui.download_images_tableWidget
    table.blockSignals(True)
    table.setSortingEnabled(False)
    total_products = product_table.shape[0]
    for product in range(total_products):
        # add rows
        count = table.rowCount()
        table.setRowCount(count + 1)
        n = 0
        for field in product_table.dtype.names:
            if str(product_table[field][product]) != 'None':
                cfg.util_qt.add_table_item(
                    table, str(product_table[field][product]), count, n
                )
            n += 1
    table.setSortingEnabled(True)
    table.blockSignals(False)


# download image metadata
# noinspection PyTypeChecker
def perform_query():
    (product_name, date_from, date_to, max_cloud_cover, result_number,
     copernicus_user, copernicus_password) = _read_query_form()
    cfg.logger.log.info('perform_query product_name: %s' % product_name)
    name_filter = cfg.dialog.ui.imageID_lineEdit.text()
    if len(name_filter) == 0:
        name_filter = None
    if not name_filter:
        if not _check_search_extent():
            return False
    cfg.ui_utils.add_progress_bar()
    proxy_host, proxy_port, proxy_user, proxy_password = _proxy_settings()
    failed, output = _search_products(
        product_name, date_from, date_to, max_cloud_cover, result_number,
        name_filter, proxy_host, proxy_port, proxy_user, proxy_password,
        copernicus_user, copernicus_password
    )
    if failed:
        return False
    cfg.ui_utils.remove_progress_bar(sound=False)
    product_table = _store_found_products(output)
    if product_table is None:
        return False
    _add_products_to_table(product_table)
    clear_canvas_poly()
    return True
