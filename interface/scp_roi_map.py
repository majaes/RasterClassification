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
"""Manual and circle ROI: drawing and clearing the ROI on the map."""

from qgis.PyQt.QtGui import QColor
from qgis.core import QgsGeometry, QgsFeature
from qgis.gui import QgsHighlight

cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])


""" Map functions """


# add roi polygon
def add_roi_polygon_to_map(source_layer, feature_id):
    color = QColor(cfg.qgis_registry[cfg.reg_roi_color])
    try:
        value = 255 - int(
            int(cfg.qgis_registry[cfg.reg_roi_transparency]) * 255 / 100
        )
        color.setAlpha(value)
    except Exception as err:
        cfg.log_exception(err)
        color.setAlpha(100)
    feature = cfg.util_qgis.get_feature_by_id(source_layer, feature_id)
    cfg.roi_map_polygon = QgsHighlight(
        cfg.map_canvas, feature.geometry(), source_layer
    )
    cfg.roi_map_polygon.setWidth(2)
    cfg.roi_map_polygon.setColor(QColor('#53d4e7'))
    try:
        cfg.roi_map_polygon.setFillColor(color)
    except Exception as err:
        cfg.log_exception(err)
    cfg.map_canvas.refresh()
    cfg.roi_map_polygon.show()
    cfg.ctrl_click = None


# clear scp dock rubber
def clear_scp_dock_rubber():
    for point in cfg.roi_points:
        try:
            cfg.map_canvas.scene().removeItem(point)
        except Exception as err:
            cfg.log_exception(err)
    cfg.roi_points = []
    cfg.scp_dock_rubber_roi.hide()
    cfg.scp_dock_rubber_roi.reset()
    if cfg.roi_map_polygon is not None:
        cfg.roi_map_polygon.hide()
    if cfg.roi_map_polygon is not None:
        cfg.map_canvas.scene().removeItem(cfg.roi_map_polygon)
        cfg.roi_map_polygon = None
    for point in cfg.qgis_vertex_item_list:
        cfg.map_canvas.scene().removeItem(point)
        del point
    if cfg.roi_center_vertex is not None:
        cfg.roi_center_vertex.hide()
    cfg.qgis_vertex_item_list = []
    cfg.map_canvas.refresh()


# add multipart ROI
def add_part_to_roi(part):
    if cfg.temporary_roi is not None and cfg.ctrl_click is True:
        features = cfg.temporary_roi.getFeatures()
        feature = QgsFeature()
        features.nextFeature(feature)
        geometry = QgsGeometry(feature.geometry())
        geometry.convertToMultiType()
        part.convertToMultiType()
        geometry.addPartGeometry(part)
        cfg.second_temporary_roi = cfg.temporary_roi
        return geometry
    else:
        return part


def delete_last_roi():
    cfg.temporary_roi = cfg.second_temporary_roi
    try:
        add_roi_polygon_to_map(cfg.temporary_roi, 1)
    except Exception as err:
        cfg.log_exception(err)
