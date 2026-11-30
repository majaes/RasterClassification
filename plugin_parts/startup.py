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


# parts of RasterClassification.__init__: modules, multiprocessing, dialogs
# and Remotior Sensus session

import multiprocessing
import sys
from os import path
from types import SimpleNamespace

import qgis.utils as qgis_utils
from qgis.PyQt.QtCore import QFileInfo, QSettings
from qgis.PyQt.QtGui import QColor, QFont
from qgis.PyQt.QtWidgets import QApplication
from qgis.core import (
    Qgis, QgsWkbTypes, QgsApplication, QgsSettings
)
from qgis.gui import QgsRubberBand

from ..__init__ import version as semiautomatic_class_version
from ..core import config as cfg
from ..core import language
from .project import dialog_deleted


def import_modules():
    """ Import the modules of the plugin: returned as one object. """
    from ..core.ui_utils import UiUtils
    from ..interface import (
        input_interface, scp_dock, bandset_tab, settings,
        download_products_tab, image_conversion_tab,
        classification_tab, composition_presets
    )
    from ..map_pointers.classification_preview_pointer import (
        ClassificationPreview)
    from ..map_pointers.download_products_pointer import (
        DownloadProductsPointer)
    from ..map_pointers.manual_roi_pointer import ManualROIPointer
    from ..map_pointers.circle_roi_pointer import CircleROIPointer
    try:
        from ..spectral_signature import (
            spectral_signature_plot, signature_importer
        )
    except Exception as err:
        cfg.log_exception(err)
        spectral_signature_plot = None
        signature_importer = None
    return SimpleNamespace(
        UiUtils=UiUtils, input_interface=input_interface,
        scp_dock=scp_dock, bandset_tab=bandset_tab,
        settings=settings,
        download_products_tab=download_products_tab,
        image_conversion_tab=image_conversion_tab,
        classification_tab=classification_tab,
        composition_presets=composition_presets,
        ClassificationPreview=ClassificationPreview,
        DownloadProductsPointer=DownloadProductsPointer,
        ManualROIPointer=ManualROIPointer,
        CircleROIPointer=CircleROIPointer,
        spectral_signature_plot=spectral_signature_plot,
        signature_importer=signature_importer
    )


def set_multiprocess_executable():
    """ Set the python executable of the processes; returns its path. """
    # set multiprocess path
    python_path = None
    if cfg.system_platform.startswith('win'):
        try:
            python_path = path.abspath(
                path.join(sys.exec_prefix, 'pythonw.exe')
            )
            if path.isfile(python_path):
                multiprocessing.set_executable(python_path)
            else:
                # from https://trac.osgeo.org/osgeo4w/ticket/392
                python_path = path.abspath(
                    path.join(sys.exec_prefix, '../../bin/pythonw.exe')
                )
                if path.isfile(python_path):
                    multiprocessing.set_executable(python_path)
                else:
                    qgis_utils.iface.messageBar().pushMessage(
                        'Raster Classification',
                        QApplication.translate(
                            'semiautomaticclassificationplugin',
                            'Error. Python library not found'
                        ),
                        level=Qgis.Info
                    )
        except Exception as err:
            cfg.log_exception(err)
    elif cfg.system_platform.startswith('darwin'):
        try:
            python_path = path.abspath(
                path.join(sys.exec_prefix, 'bin', 'python3')
            )
            if path.isfile(python_path):
                multiprocessing.set_executable(python_path)
            else:
                python_path = path.abspath(
                    path.join(
                        sys.exec_prefix, '../Resources/bin/python3'
                    )
                )
                if path.isfile(python_path):
                    multiprocessing.set_executable(python_path)
                else:
                    qgis_utils.iface.messageBar().pushMessage(
                        'Raster Classification',
                        QApplication.translate(
                            'semiautomaticclassificationplugin',
                            'Error. Python library not found'
                        ),
                        level=Qgis.Info
                    )
        except Exception as err:
            cfg.log_exception(err)
    return python_path


def create_dialogs(iface, mods):
    """ Interface references, language and dialogs; returns the language. """
    # imported here: a failed import of the dialogs is already handled by the
    # plugin check of raster_classification
    from ..ui.raster_classification_dialog import (
        RasterClassificationDialog, DockClassSimplifiedDialog,
        WidgetDialog
    )
    # reference to QGIS interface
    cfg.iface = iface
    # reference to map canvas
    cfg.map_canvas = iface.mapCanvas()
    # language of the plugin: English (default) or French
    plugin_language = str(QSettings().value(
        language.SETTING_KEY, 'en'
    ))
    if plugin_language not in language.LANGUAGES:
        plugin_language = 'en'
    locale_settings = plugin_language
    language.set_language(plugin_language, remember=False)
    # plugin directory
    cfg.plugin_dir = ('%s/python/plugins/%s' % (
        QFileInfo(QgsApplication.qgisUserDatabaseFilePath()).path(),
        str(__name__).split('.')[0])
    )
    cfg.ui_utils = mods.UiUtils()
    # create the dialog
    cfg.dialog = RasterClassificationDialog()
    cfg.dialog.destroyed.connect(dialog_deleted)
    try:
        # class dock dialog
        cfg.dock_class_simpl_dlg = DockClassSimplifiedDialog(
            cfg.iface.mainWindow(), cfg.iface
        )
        cfg.input_interface = mods.input_interface
        # welcome dialog
        cfg.widget_dialog = WidgetDialog()
    except Exception as err:
        cfg.log_exception(err)
        qgis_utils.iface.messageBar().pushMessage(
            'Raster Classification',
            QApplication.translate(
                'semiautomaticclassificationplugin',
                'Please, restart QGIS for executing the '
                'Raster Classification'
            ),
            level=Qgis.Info
        )
    return locale_settings


def create_map_objects(mods):
    """ Pointers and ROI rubber band of the map canvas. """
    cfg.classification_preview_pointer = mods.ClassificationPreview(
        cfg.map_canvas
    )
    cfg.download_products = mods.download_products_tab
    cfg.download_products_pointer = mods.DownloadProductsPointer(
        cfg.map_canvas
    )
    cfg.manual_roi_pointer = mods.ManualROIPointer(cfg.map_canvas)
    cfg.circle_roi_pointer = mods.CircleROIPointer(cfg.map_canvas)
    cfg.classification = mods.classification_tab
    cfg.scp_dock = mods.scp_dock
    # roi rubber band
    cfg.scp_dock_rubber_roi = QgsRubberBand(
        cfg.map_canvas, QgsWkbTypes.LineGeometry
    )
    cfg.scp_dock_rubber_roi.setColor(QColor(0, 255, 255))
    cfg.scp_dock_rubber_roi.setWidth(2)


def set_font():
    """ Font of the QGIS interface for the dialogs. """
    # set font
    try:
        q_set = QgsSettings()
        f = q_set.value('qgis/stylesheet/fontFamily')
        s = q_set.value('qgis/stylesheet/fontPointSize')
        font = QFont()
        font.setFamily(f)
        font.setPointSize(int(s))
        cfg.dialog.setFont(font)
        cfg.dialog.ui.menu_treeWidget.setFont(font)
    except Exception as err:
        cfg.log_exception(err)


def create_session(remotior_sensus):
    """ Start the Remotior Sensus session. """
    log_level = (10 if cfg.qgis_registry[cfg.reg_log_key] == 2
                 else 20)
    try:
        cfg.rs = remotior_sensus.Session(
            n_processes=cfg.qgis_registry[cfg.reg_threads_value],
            log_level=log_level, temporary_directory=cfg.temp_dir,
            available_ram=cfg.utils.limit_ram(
                cfg.qgis_registry[cfg.reg_ram_value]),
            multiprocess_module=multiprocessing,
            progress_callback=cfg.ui_utils.update_bar,
            messages_callback=cfg.mx, log_stream_handler=False
        )
    except Exception as err:
        cfg.log_exception(err)
        qgis_utils.iface.messageBar().pushMessage(
            'Raster Classification',
            QApplication.translate(
                'semiautomaticclassificationplugin',
                'Error starting Remotior Sensus'
            ),
            level=Qgis.Info
        )


def log_session_info(remotior_sensus, qgis_ver, locale_settings, python_path, lib_dir):
    """ Logger, band set catalog, plotter and system information. """
    # logger
    cfg.logger = cfg.rs.configurations.logger
    # create BandSet Catalog
    cfg.bandset_catalog = cfg.rs.bandset_catalog()
    cfg.dialog.ui.temp_directory_label.setText(cfg.temp_dir)
    cfg.spectral_signature_plotter = (
        cfg.signature_plot.SpectralSignaturePlot()
    )
    # info
    sys_info = str(
        'Raster Classification %s; QGIS v. %s; L: %s; OS: %s; python: %s; '
        'remotior sensus: %s; environment: %s'
        % (semiautomatic_class_version(), str(qgis_ver),
           locale_settings, cfg.system_platform,
           str(python_path),
           str(remotior_sensus.__version__), str(lib_dir))
    )
    cfg.logger.log.info(sys_info)
