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


from qgis.PyQt.QtCore import Qt, QPointF, QMetaType
from qgis.PyQt.QtGui import QCursor, QPolygonF
from qgis.core import QgsGeometry, QgsFeature, QgsField
from qgis.gui import QgsVertexMarker

cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])
from .scp_common import _roi_message
from .scp_roi_map import (
    add_roi_polygon_to_map, clear_scp_dock_rubber, add_part_to_roi,
    delete_last_roi
)
from .scp_roi_training import (
    save_roi_to_training, undo_saved_roi, redo_saved_roi, create_class,
    add_roi_to_class
)
from .scp_roi_circle import (
    _circle, pointer_circle_roi_active, cancel_circle_roi, left_click_circle,
    _circle_geometry, moved_circle, right_click_circle
)

__all__ = [
    'pointer_manual_roi_active', 'roi_macroclass_id_value',
    'roi_macroclass_name_info', 'add_roi_polygon_to_map',
    'clear_scp_dock_rubber', 'save_roi_to_training', 'undo_saved_roi',
    'redo_saved_roi', 'left_click_manual', 'right_click_manual',
    'create_class', 'add_roi_to_class', '_circle',
    'pointer_circle_roi_active', 'cancel_circle_roi', 'left_click_circle',
    '_circle_geometry', 'moved_circle', 'right_click_circle',
    'add_part_to_roi', 'delete_last_roi',
]


""" Toolbar functions """














# Activate pointer for ROI creation
def pointer_manual_roi_active():
    cfg.roi_points = []
    cfg.qgis_vertex_item_list = []
    cfg.map_canvas.setMapTool(cfg.manual_roi_pointer)
    cursor = QCursor()
    cursor.setShape(Qt.CursorShape.CrossCursor)
    cfg.map_canvas.setCursor(cursor)
    _roi_message(
        'Polygon: left click adds a vertex, right click closes the polygon '
        'and adds it to the class.'
    )
















# ROI macroclass ID
def roi_macroclass_id_value():
    value = cfg.dock_class_simpl_dlg.ui.ROI_Macroclass_ID_spin.value()
    cfg.project_registry[cfg.reg_roi_macroclass_id] = value
    # set macroclass name if existing
    if cfg.scp_training is not None:
        if value in cfg.scp_training.signature_catalog.macroclasses:
            macroclass = cfg.scp_training.signature_catalog.macroclasses[value]
            cfg.dock_class_simpl_dlg.ui.ROI_Macroclass_line.setText(
                macroclass
            )
            cfg.project_registry[cfg.reg_roi_macroclass_name] = macroclass


def roi_macroclass_name_info():
    cfg.project_registry[cfg.reg_roi_macroclass_name] = str(
        cfg.dock_class_simpl_dlg.ui.ROI_Macroclass_line.text()
    )







# left click
def left_click_manual(point):
    qgis_crs = cfg.util_qgis.get_qgis_crs()
    point = cfg.utils.check_point_in_image(point=point, output_crs=qgis_crs)
    if point is False:
        cfg.mx.msg_war_3()
        return False
    time = cfg.utils.get_time()
    name = '%s%s' % (cfg.temp_roi_name, time)
    # crs
    bandset_number = cfg.project_registry[cfg.reg_active_bandset_number]
    bandset_x = cfg.bandset_catalog.get(bandset_number)
    band_count = bandset_x.get_band_count()
    if band_count == 0:
        return False
    memory_layer = cfg.util_qgis.add_vector_layer(
        'MultiPolygon?crs=%s' % qgis_crs.toWkt(), name, 'memory'
    )
    memory_layer.setCrs(qgis_crs)
    cfg.roi_points.append(point)
    # rubber band polygon to store vertices
    cfg.scp_dock_rubber_roi.addPoint(point)
    geometry = cfg.scp_dock_rubber_roi.asGeometry()
    vertex = QgsVertexMarker(cfg.map_canvas)
    vertex.setCenter(point)
    cfg.qgis_vertex_item_list.append(vertex)
    cfg.scp_dock_rubber_roi.setToGeometry(geometry, qgis_crs)
    cfg.scp_dock_rubber_roi.show()
    return None


# right click
def right_click_manual(point):
    qgis_crs = cfg.util_qgis.get_qgis_crs()
    left_click_manual(point)
    feature = QgsFeature()
    time = cfg.utils.get_time()
    name = '%s%s' % (cfg.temp_roi_name, time)
    # crs
    bandset_number = cfg.project_registry[cfg.reg_active_bandset_number]
    bandset_x = cfg.bandset_catalog.get(bandset_number)
    band_count = bandset_x.get_band_count()
    if band_count == 0:
        return False
    memory_layer = cfg.util_qgis.add_vector_layer(
        'MultiPolygon?crs=%s' % qgis_crs.toWkt(), name, 'memory'
    )
    memory_layer.setCrs(qgis_crs)
    if not len(cfg.roi_points) >= 3:
        cfg.mx.msg_inf_2()
        clear_scp_dock_rubber()
        return None
    q_point = QPointF()
    f_polygon = QPolygonF()
    for v in cfg.roi_points:
        q_point.setX(v.x())
        q_point.setY(v.y())
        f_polygon.append(q_point)
    q_point.setX(cfg.roi_points[0].x())
    q_point.setY(cfg.roi_points[0].y())
    f_polygon.append(q_point)
    q_geometry = QgsGeometry().fromQPolygonF(f_polygon)
    memory_layer.addTopologicalPoints(q_geometry)
    data_provider = memory_layer.dataProvider()
    # create temp ROI
    memory_layer.startEditing()
    # add fields
    data_provider.addAttributes(
        [QgsField(cfg.empty_field_name, QMetaType.Type.Int)]
    )
    # add a feature
    if cfg.ctrl_click is not None:
        q_geometry = add_part_to_roi(q_geometry)
    feature.setGeometry(q_geometry)
    feature.setAttributes([1])
    data_provider.addFeatures([feature])
    memory_layer.commitChanges()
    memory_layer.updateExtents()
    cfg.temporary_roi = memory_layer
    clear_scp_dock_rubber()
    add_roi_polygon_to_map(cfg.temporary_roi, 1)
    add_roi_to_class()
    return None
