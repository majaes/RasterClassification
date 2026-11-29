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


import multiprocessing
import sys
import re
from os import path

try:
    from .ui import resources_rc
    assert resources_rc
except Exception as error:
    print(error)

import qgis.utils as qgis_utils

global plugin_check

try:
    # import the PyQt libraries
    from qgis.PyQt.QtCore import Qt, QFileInfo, QSettings, QSize, QDir, QDate
    from qgis.PyQt.QtGui import QFont, QColor, QIcon
    from qgis.PyQt.QtWidgets import (
        QApplication, QHeaderView, QLineEdit, QComboBox, QPushButton, QMenu
    )
    qt_check = True
    plugin_check = True
except Exception as error:
    print(error)
    qt_check = False
    plugin_check = False

# import the QGIS libraries
# noinspection PyUnresolvedReferences
from qgis.core import Qgis, QgsProject

# import SemiAutomaticClassificationPlugin
from .core import config as cfg
try:
    from .core import util_qgis
except Exception as error:
    plugin_check = False
    qgis_utils.iface.messageBar().pushMessage(
        'Raster Classification', str(error), level=Qgis.Critical
    )
try:
    from .core import util_qt
except Exception as error:
    plugin_check = False
    qgis_utils.iface.messageBar().pushMessage(
        'Raster Classification', str(error), level=Qgis.Critical
    )
try:
    from .core import utils
except Exception as error:
    plugin_check = False
    qgis_utils.iface.messageBar().pushMessage(
        'Raster Classification', str(error), level=Qgis.Critical
    )
try:
    from .core import util_gdal
except Exception as error:
    plugin_check = False
    qgis_utils.iface.messageBar().pushMessage(
        'Raster Classification', str(error), level=Qgis.Critical
    )
try:
    from .core import messages
except Exception as error:
    plugin_check = False
    qgis_utils.iface.messageBar().pushMessage(
        'Raster Classification', str(error), level=Qgis.Critical
    )
try:
    # initialize Qt ui
    from .ui.raster_classification_dialog import (
        RasterClassificationDialog, SpectralSignatureDialog,
        DockClassSimplifiedDialog,
        WidgetDialog
    )
except Exception as error:
    plugin_check = False
    qgis_utils.iface.messageBar().pushMessage(
        'Raster Classification', str(error), level=Qgis.Critical
    )


# parts of the plugin (moved out of this file)
from .plugin_parts import (
    startup, panel, settings_restore, project, shutdown
)
from .plugin_parts.project import reset_scp
from .plugin_parts.registry import registry_keys, get_temporary_directory
from .plugin_parts.signals import connect_gui


# minimum remotior sensus version
rs_version = '0.8.0'
# Remotior Sensus is bundled with the plugin (offline use), in lib/ under the
# own name rc_remotior_sensus: it cannot clash with another copy of the
# library (for example the one of the Semi-Automatic Classification Plugin)
# and only the lib folder is added to the module path, never the whole plugin
lib_dir = bundled_dir = path.join(path.dirname(path.abspath(__file__)), 'lib')


def version_tuple(text):
    """ '0.10.2' -> (0, 10, 2): the versions are compared as numbers. """
    return tuple(int(n) for n in re.findall(r'\d+', str(text)))


try:
    if bundled_dir in sys.path:
        sys.path.remove(bundled_dir)
    sys.path.insert(0, bundled_dir)
    import rc_remotior_sensus as remotior_sensus
    if version_tuple(remotior_sensus.__version__) < version_tuple(rs_version):
        raise RuntimeError(
            'Remotior Sensus %s is older than %s'
            % (remotior_sensus.__version__, rs_version))
    cfg.rs_version = remotior_sensus.__version__
    plugin_check = True
except Exception as error:
    plugin_check = False
    qgis_utils.iface.messageBar().pushMessage(
        'Raster Classification',
        'Unable to load Remotior Sensus: %s' % error,
        level=Qgis.Critical
    )


try:
    multiprocessing.freeze_support()
    # force spawn
    multiprocessing.set_start_method('spawn', force=True)
except Exception as error:
    cfg.log_exception(error)


# noinspection PyPep8Naming
class RasterClassification:

    # noinspection PyArgumentList,PyTypeChecker
    def __init__(self, iface):
        if not qt_check:
            qgis_utils.iface.messageBar().pushMessage(
                'Raster Classification',
                'The installed version of Raster Classification '
                'requires Qt6. Please install a QGIS version with Qt6.',
                level=Qgis.Critical
            )
        if plugin_check:
            # import modules
            mods = startup.import_modules()
            # system information
            cfg.system_platform = sys.platform
            # QGIS version
            qgis_ver = Qgis.QGIS_VERSION_INT
            # set multiprocess path
            python_path = startup.set_multiprocess_executable()
            # interface references, language, dialogs
            locale_settings = startup.create_dialogs(iface, mods)
            try:
                cfg.utils = utils
                cfg.util_qgis = util_qgis
                cfg.util_qt = util_qt
                cfg.util_gdal = util_gdal
                # spectral signature plot dialog
                cfg.spectral_plot_dlg = SpectralSignatureDialog()
                cfg.settings = mods.settings
                cfg.bst = mods.bandset_tab
                cfg.signature_plot = mods.spectral_signature_plot
                cfg.signature_importer = mods.signature_importer
                cfg.usgs_spectral_lib = mods.signature_importer.USGSSpectralLib()
                cfg.composition_presets = mods.composition_presets
                cfg.image_conversion = mods.image_conversion_tab
                interface_check = True
            except Exception as err:
                cfg.log_exception(err)
                message = cfg.settings.test_all_dependencies()
                qgis_utils.iface.messageBar().pushMessage(
                    'Raster Classification', message,
                    level=Qgis.Critical
                )
                interface_check = False
            if interface_check:
                startup.create_map_objects(mods)
                startup.set_font()
                registry_keys()
                # the panel is the only interface
                cfg.simplified = True
                # temporary directory
                cfg.temp_dir = get_temporary_directory()
                cfg.mx = messages
                startup.create_session(remotior_sensus)
                if cfg.rs is not None:
                    startup.log_session_info(
                        remotior_sensus, qgis_ver, locale_settings,
                        python_path, lib_dir
                    )

    # init GUI
    # noinspection PyArgumentList,PyTypeChecker
    def initGui(self):
        if not qt_check:
            pass
        elif plugin_check is True and cfg.rs is not None:
            panel.add_panel_to_qgis()
            # bandset tab
            panel.fill_combos(remotior_sensus)
            panel.configure_widgets()
            settings_restore.restore_general_options()
            settings_restore.restore_window_and_accounts()
            settings_restore.fill_download_sources()
            settings_restore.set_names()
            # connect to project loaded
            QgsProject.instance().readProject.connect(
                self.project_loaded
            )
            # connect to project saved
            QgsProject.instance().projectSaved.connect(
                self.project_saved
            )
            cfg.iface.newProjectCreated.connect(self.new_project_loaded)
            cfg.dialog.ui.help_textBrowser.setSearchPaths([cfg.temp_dir])
            cfg.logger.log.debug('init GUI')
            connect_gui()

    # save tables when saving project
    # noinspection PyArgumentList
    @staticmethod
    def project_saved():
        project.project_saved()

    # new project
    @staticmethod
    def new_project_loaded():
        cfg.logger.log.debug('new_project_loaded')
        reset_scp()

    # read project variables
    @staticmethod
    def project_loaded():
        cfg.logger.log.debug('project_loaded')
        reset_scp()

    # remove plugin menu and icon
    # noinspection PyTypeChecker
    @staticmethod
    def unload():
        if qt_check:
            shutdown.unload_plugin(bundled_dir, plugin_check)
