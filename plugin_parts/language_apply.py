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


# application of the language to the whole panel

from ..core import config as cfg
from ..core import dock_progress


# apply the language to the whole panel
def apply_language():
    """ Apply the language to the whole panel; each step is independent, so
    one failure does not stop the others. """
    def step(function, *args):
        try:
            function(*args)
        except Exception as err:
            cfg.logger.log.error('apply_language %s: %s'
                                 % (getattr(function, '__name__', ''), err))
    dock = cfg.dock_class_simpl_dlg
    step(dock.ui.retranslateUi, dock)
    step(cfg.dialog.ui.retranslateUi, cfg.dialog)
    step(dock.retranslate_custom)
    step(dock.apply_theme)
    step(cfg.composition_presets.retranslate)
    step(dock_progress.retranslate)
    step(cfg.bst.retranslate_table)
    if cfg.scp_training is not None and (
            cfg.scp_training.signature_catalog):
        step(cfg.scp_training.roi_signature_table_tree)
