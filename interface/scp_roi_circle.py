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
"""Circle ROI map tool."""

from qgis.PyQt.QtCore import Qt, QMetaType
from qgis.PyQt.QtGui import QCursor
from qgis.core import QgsGeometry, QgsFeature, QgsField, QgsPointXY, Qgis
from qgis.gui import QgsVertexMarker

cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])
from .scp_common import _roi_message
from .scp_roi_map import clear_scp_dock_rubber, add_roi_polygon_to_map
from .scp_roi_training import add_roi_to_class


_circle = {'center': None}


# Activate pointer for circular ROI creation
def pointer_circle_roi_active():
    _circle['center'] = None
    cfg.roi_points = []
    cfg.qgis_vertex_item_list = []
    cfg.map_canvas.setMapTool(cfg.circle_roi_pointer)
    cursor = QCursor()
    cursor.setShape(Qt.CursorShape.CrossCursor)
    cfg.map_canvas.setCursor(cursor)
    _roi_message(
        'Circle: left click sets the center, move the cursor, right click '
        'sets the radius and adds the circle to the class (Esc cancels).'
    )


def cancel_circle_roi():
    _circle['center'] = None
    clear_scp_dock_rubber()


# circle: left click = center
def left_click_circle(point):
    qgis_crs = cfg.util_qgis.get_qgis_crs()
    point = cfg.utils.check_point_in_image(point=point, output_crs=qgis_crs)
    if point is False:
        cfg.mx.msg_war_3()
        return False
    clear_scp_dock_rubber()
    _circle['center'] = QgsPointXY(point)
    vertex = QgsVertexMarker(cfg.map_canvas)
    vertex.setCenter(point)
    cfg.qgis_vertex_item_list.append(vertex)
    return None


def _circle_geometry(center, point):
    radius = center.distance(QgsPointXY(point))
    if radius <= 0:
        return None
    return QgsGeometry.fromPointXY(center).buffer(radius, 48)


# circle: the cursor moves = radius
def moved_circle(point):
    center = _circle['center']
    if center is None:
        return
    geometry = _circle_geometry(center, point)
    if geometry is None:
        return
    ring = geometry.asPolygon()[0]
    cfg.scp_dock_rubber_roi.setToGeometry(
        QgsGeometry.fromPolylineXY(ring), cfg.util_qgis.get_qgis_crs()
    )
    cfg.scp_dock_rubber_roi.show()


# circle: right click = radius, the circle is closed and added to the class
def right_click_circle(point):
    center = _circle['center']
    if center is None:
        _roi_message('Left click first to set the center of the circle.',
                     Qgis.MessageLevel.Warning)
        return None
    geometry = _circle_geometry(center, point)
    if geometry is None:
        return None
    qgis_crs = cfg.util_qgis.get_qgis_crs()
    bandset_number = cfg.project_registry[cfg.reg_active_bandset_number]
    bandset_x = cfg.bandset_catalog.get(bandset_number)
    if bandset_x is None or bandset_x.get_band_count() == 0:
        return False
    name = '%s%s' % (cfg.temp_roi_name, cfg.utils.get_time())
    memory_layer = cfg.util_qgis.add_vector_layer(
        'MultiPolygon?crs=%s' % qgis_crs.toWkt(), name, 'memory'
    )
    memory_layer.setCrs(qgis_crs)
    geometry.convertToMultiType()
    data_provider = memory_layer.dataProvider()
    memory_layer.startEditing()
    data_provider.addAttributes(
        [QgsField(cfg.empty_field_name, QMetaType.Type.Int)]
    )
    feature = QgsFeature()
    feature.setGeometry(geometry)
    feature.setAttributes([1])
    data_provider.addFeatures([feature])
    memory_layer.commitChanges()
    memory_layer.updateExtents()
    cfg.temporary_roi = memory_layer
    _circle['center'] = None
    clear_scp_dock_rubber()
    add_roi_polygon_to_map(cfg.temporary_roi, 1)
    add_roi_to_class()
    return None
