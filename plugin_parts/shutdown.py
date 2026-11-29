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


# unload of the plugin: registry keys, tasks, menu entry, panel and dialog

import sys

import qgis.utils as qgis_utils
from qgis.PyQt.QtWidgets import QApplication
from qgis.core import Qgis

from ..core import config as cfg
from ..core import language, dock_progress


def unload_plugin(bundled_dir, plugin_check):
    """ Cleanup of the plugin (remove menu entry, panel, dialog). """
    # write registry keys
    try:
        for r in cfg.qgis_registry:
            cfg.util_qt.write_registry_keys(r, cfg.qgis_registry[r])
    except Exception as err:
        try:
            cfg.logger.log.error(str(err))
        except Exception as err:
            cfg.log_exception(err)
    try:
        language.uninstall()
    except Exception as err:
        cfg.log_exception(err)
    try:
        # running tasks, event filters and the map tool signal
        for task in list(cfg.composition_presets.TASKS):
            task.cancel()
        dock_progress.reset()
        cfg.map_canvas.mapToolSet.disconnect(
            cfg.classification.map_tool_changed)
    except Exception as err:
        cfg.log_exception(err)
    try:
        cfg.logger.log.debug('unload')
        cfg.rs.close()
    except Exception as err:
        cfg.log_exception(err)
    try:
        while bundled_dir in sys.path:
            sys.path.remove(bundled_dir)
    except Exception as err:
        cfg.log_exception(err)
    try:
        if cfg.show_action is not None:
            qgis_utils.iface.removePluginMenu(
                'Raster Classification', cfg.show_action)
            qgis_utils.iface.removeToolBarIcon(cfg.show_action)
            cfg.show_action = None
    except Exception as err:
        cfg.log_exception(err)
    try:
        if cfg.dock_class_simpl_dlg is not None:
            qgis_utils.iface.removeDockWidget(cfg.dock_class_simpl_dlg)
        cfg.dialog.deleteLater()
        """
        if cfg.dialog is not None:
            qgis_utils.iface.removeDockWidget(cfg.dialog)
        """
    # remove temp files
    except Exception as err:
        cfg.log_exception(err)
        if plugin_check:
            qgis_utils.iface.messageBar().pushMessage(
                'Raster Classification',
                QApplication.translate(
                    'semiautomaticclassificationplugin',
                    'Please, restart QGIS for executing the '
                    'Raster Classification'
                ),
                level=Qgis.Info
            )
