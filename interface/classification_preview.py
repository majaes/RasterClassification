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
"""Classification: preview of the classification and its map pointer."""

from qgis.PyQt.QtGui import QPixmap, QCursor
from qgis.core import Qgis
from ..core.language import tr
from ..core import dock_progress
from .classification_common import apply_class_symbology
from .classification_run import run_classifier

cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])


# create classification preview
def create_preview(preview_point, classification_confidence=None):
    if _refuse_while_processing():
        return False
    if not _activate_bandset_with_bands():
        return False
    point = cfg.utils.check_point_in_image(point=preview_point)
    if point is False:
        _report_point_outside(preview_point)
        return False
    cfg.preview_point = point
    output = _run_preview_classifier(point, classification_confidence)
    if output is None or output is False:
        return False
    elif output.check:
        _add_preview_layer(output, classification_confidence)
        # enable Redo button
        return True
    else:
        cfg.mx.msg_err_1()
        return False


# warn and refuse when another processing is running
def _refuse_while_processing():
    if dock_progress.is_active():
        cfg.iface.messageBar().pushMessage(
            'Raster Classification',
            tr('Wait for the running processing to finish.'),
            level=Qgis.MessageLevel.Warning, duration=4
        )
        return True
    return False


# the active band set must hold bands; otherwise use the first one that does
def _activate_bandset_with_bands():
    number = cfg.project_registry[cfg.reg_active_bandset_number]
    current = cfg.bandset_catalog.get_bandset_by_number(number)
    if current is None or current.get_band_count() == 0:
        for other in range(1, cfg.bandset_catalog.get_bandset_count() + 1):
            candidate = cfg.bandset_catalog.get_bandset_by_number(other)
            if candidate is not None and candidate.get_band_count() > 0:
                cfg.project_registry[cfg.reg_active_bandset_number] = other
                break
        else:
            cfg.iface.messageBar().pushMessage(
                'Raster Classification',
                tr('Add bands to the band set first (Open file or '
                   'Add layer).'),
                level=Qgis.MessageLevel.Warning, duration=6
            )
            return False
    return True


# log and warn that the clicked point is not usable
def _report_point_outside(preview_point):
    try:
        band = cfg.bandset_catalog.get_bandset_by_number(
            cfg.project_registry[cfg.reg_active_bandset_number]).bands[0]
        cfg.logger.log.error(
            'preview point %s, band extent %s %s %s %s, crs %s' % (
                preview_point, band.left, band.bottom, band.right,
                band.top, str(band.crs)[:60]))
    except Exception as err:
        cfg.logger.log.error(str(err))
    text = tr('The clicked point is outside the first band of the band '
              'set, or its coordinates could not be converted. Click on '
              'the image.')
    if cfg.point_check_reason:
        text = '%s (%s)' % (text, cfg.point_check_reason)
    cfg.iface.messageBar().pushMessage(
        'Raster Classification', text,
        level=Qgis.MessageLevel.Warning, duration=10
    )


# the algorithm is the one chosen in the Algorithm list of the panel
# (False when the classification raised an error)
def _run_preview_classifier(point, classification_confidence):
    try:
        output = run_classifier(
            preview_point=point,
            classification_confidence=classification_confidence,
            simplified=True if cfg.simplified else None
        )
    except Exception as err:
        cfg.logger.log.error(str(err))
        cfg.ui_utils.remove_progress_bar(sound=False, failed=True)
        return False
    return output


# add the preview layer to the map, the previous one goes to the group
def _add_preview_layer(output, classification_confidence):
    if classification_confidence is None:
        output_raster = output.path
    else:
        if 'algorithm_raster' in output.extra:
            output_raster = output.extra['algorithm_raster']
        else:
            output_raster = None
    group = _move_previous_preview_to_group()
    # add preview
    cfg.classification_preview = cfg.util_qgis.add_raster_layer(
        output_raster
    )
    if cfg.dialog.ui.macroclass_radioButton.isChecked() is True:
        macroclass = True
    else:
        macroclass = False
    # apply symbology
    if (classification_confidence is None
            and cfg.classification_preview is not False):
        apply_class_symbology(cfg.classification_preview, macroclass)
    _show_preview_on_top(group)


# move previous preview to group
def _move_previous_preview_to_group():
    group = cfg.util_qgis.group_index(
        cfg.qgis_registry[cfg.reg_group_name]
    )
    if group is None:
        group = cfg.util_qgis.create_group(
            cfg.qgis_registry[cfg.reg_group_name]
        )
    if cfg.classification_preview is not None:
        cfg.util_qgis.move_layer(
            cfg.classification_preview,
            cfg.qgis_registry[cfg.reg_group_name]
        )
    return group


def _show_preview_on_top(group):
    # move to top
    cfg.util_qgis.move_layer_to_top(cfg.classification_preview)
    cfg.util_qgis.set_group_visible(group, False)
    cfg.util_qgis.set_group_expanded(group, False)
    # enable map canvas render
    cfg.map_canvas.setRenderFlag(True)


# Preview button: first click switches the preview on, the next one off
_previous_tool = [None]


def preview_button_clicked(checked=None):
    button = cfg.dock_class_simpl_dlg.ui.previewButton
    if button.isChecked():
        _previous_tool[0] = cfg.map_canvas.mapTool()
        pointer_classification_preview_active()
    else:
        previous = _previous_tool[0]
        _previous_tool[0] = None
        if (previous is not None
                and previous is not cfg.classification_preview_pointer):
            cfg.map_canvas.setMapTool(previous)
        else:
            cfg.iface.actionPan().trigger()
        cfg.iface.messageBar().pushMessage(
            'Raster Classification', tr('Preview switched off.'),
            level=Qgis.MessageLevel.Info, duration=3
        )


# release the Preview button when another map tool is activated
def map_tool_changed(tool, _old_tool=None):
    try:
        if tool is not cfg.classification_preview_pointer:
            button = cfg.dock_class_simpl_dlg.ui.previewButton
            if button.isChecked():
                button.blockSignals(True)
                button.setChecked(False)
                button.blockSignals(False)
    except Exception as err:
        cfg.logger.log.error(str(err))


# activate pointer for classification preview
def pointer_classification_preview_active():
    cfg.map_canvas.setMapTool(cfg.classification_preview_pointer)
    cursor = QCursor(QPixmap(':/pointer/icons/pointer/ROI_pointer.svg'))
    cfg.map_canvas.setCursor(cursor)
    cfg.iface.messageBar().pushMessage(
        'Raster Classification',
        tr('Preview: click on the map where you want to see the '
           'classification (a small area around the click is classified).'),
        level=Qgis.MessageLevel.Info, duration=8
    )


# left click pointer
def pointer_left_click(point):
    try:
        if create_preview(point):
            cfg.iface.messageBar().pushMessage(
                'Raster Classification',
                tr('Preview added to the map (layer at the top of the '
                   'list).'),
                level=Qgis.MessageLevel.Success, duration=5
            )
    except Exception as err:
        cfg.logger.log.error(str(err))
        cfg.iface.messageBar().pushMessage(
            'Raster Classification', tr('Preview failed: %s') % err,
            level=Qgis.MessageLevel.Critical, duration=10
        )


# right click pointer
def pointer_right_click(point):
    create_preview(point, classification_confidence=True)
