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



cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])


""" Class to manage signature catalog buffer """


class SignatureCatalogBuffer:

    def __init__(self, signature_catalog, max_size):
        cfg.logger.log.debug(
            'SignatureCatalogBuffer max_size: %s' % str(max_size)
        )
        self.max_size = max_size
        self.buffer = {}
        for key in range(-max_size, max_size + 1):
            self.buffer[key] = None
        self.buffer[0] = signature_catalog

    def set_catalog(self, signature_catalog):
        # delete files of undo max size that will be replaced
        if -self.max_size in self.buffer:
            if self.buffer[-self.max_size] is not None:
                try:
                    cfg.utils.remove_file(
                        self.buffer[-self.max_size].geometry_file
                    )
                    cfg.utils.remove_file(
                        self.buffer[-self.max_size].temporary_file
                    )
                except Exception as err:
                    cfg.log_exception(err)
                self.buffer[-self.max_size] = None
        # remove redo keys
        for i in range(1, self.max_size + 1):
            if i in self.buffer:
                if self.buffer[i] is not None:
                    # delete temporary signature file
                    try:
                        cfg.utils.remove_file(
                            self.buffer[i].geometry_file
                        )
                        cfg.utils.remove_file(
                            self.buffer[i].temporary_file
                        )
                    except Exception as err:
                        cfg.log_exception(err)
                # remove redo keys
                self.buffer[i] = None
                cfg.dock_class_simpl_dlg.ui.redo_save_Button.setEnabled(
                    False
                )
        # replace undo keys
        for key in sorted(self.buffer):
            if key < 0:
                self.buffer[key] = self.buffer[key + 1]
        self.buffer[0] = signature_catalog

    def undo(self):
        for key in reversed(range(-self.max_size, self.max_size)):
            self.buffer[key + 1] = self.buffer[key]
            if self.buffer[key + 1] is not None:
                cfg.logger.log.debug(
                    'self.buffer[%s].geometry_file: %s'
                    % ((key + 1), str(self.buffer[key + 1].geometry_file))
                )
        cfg.logger.log.debug('self.buffer: %s' % self.buffer)
        cfg.dock_class_simpl_dlg.ui.redo_save_Button.setEnabled(True)
        cfg.dock_class_simpl_dlg.ui.undo_save_Button.setEnabled(False)
        if self.buffer[-1] is not None:
            cfg.logger.log.debug('self.buffer[-1]: %s' % self.buffer[-1])
            cfg.dock_class_simpl_dlg.ui.undo_save_Button.setEnabled(True)
        return self.buffer[0]

    def redo(self):
        for key in range(-self.max_size + 1, self.max_size + 1):
            self.buffer[key - 1] = self.buffer[key]
            if self.buffer[key - 1] is not None:
                cfg.logger.log.debug(
                    'self.buffer[%s].geometry_file: %s'
                    % ((key - 1), str(self.buffer[key - 1].geometry_file))
                )
        cfg.logger.log.debug('self.buffer: %s' % self.buffer)
        cfg.dock_class_simpl_dlg.ui.undo_save_Button.setEnabled(True)
        cfg.dock_class_simpl_dlg.ui.redo_save_Button.setEnabled(False)
        if self.buffer[1] is not None:
            cfg.logger.log.debug('self.buffer[1]: %s' % self.buffer[1])
            cfg.dock_class_simpl_dlg.ui.redo_save_Button.setEnabled(True)
        return self.buffer[0]
