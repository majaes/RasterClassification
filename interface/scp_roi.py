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
from qgis.PyQt.QtGui import QColor, QCursor, QPolygonF
from qgis.PyQt.QtWidgets import QApplication
from qgis.core import QgsGeometry, QgsFeature, QgsField, QgsPointXY, Qgis
from qgis.gui import QgsVertexMarker, QgsHighlight

cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])
from ..core.language import tr
from ..core import dock_progress
from .scp_common import update_create_button, _roi_message
from .scp_training_input import create_training_input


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


""" Training input functions """


# Save last ROI to training
def save_roi_to_training(bandset_number=None):
    # bandset_number is False when triggered by action
    if bandset_number is None or bandset_number is False:
        bandset_number = cfg.project_registry[cfg.reg_active_bandset_number]
    if cfg.scp_training is None or cfg.scp_training.signature_catalog is None:
        cfg.mx.msg_war_5()
        return False
    elif cfg.temporary_roi is None:
        cfg.mx.msg_war_4()
        return None
    else:
        cfg.ui_utils.add_progress_bar()
        # get vector from ROI
        roi_path = cfg.rs.configurations.temp.temporary_file_path(
            name_suffix='.gpkg'
        )
        cfg.util_qgis.save_memory_layer_to_geopackage(
            cfg.temporary_roi, roi_path
        )
        # calculate signature
        if cfg.project_registry[cfg.reg_signature_calculation_check] == 2:
            calculate_signature = True
        else:
            calculate_signature = False
        cfg.logger.log.debug(
            'bandset number: %s; bandset catalog: %s; '
            'bandset count: %s; bandset: %s'
            % (str(bandset_number), str(cfg.bandset_catalog),
               str(cfg.bandset_catalog.get_bandset_count()),
               str(cfg.bandset_catalog.get(bandset_number))
               )
        )
        # save previous catalog file
        cfg.scp_training.save_temporary_signature_catalog()
        signature_catalog = cfg.scp_training.signature_catalog_copy()
        class_name = cfg.project_registry[cfg.reg_roi_macroclass_name]
        macroclass_name = cfg.project_registry[cfg.reg_roi_macroclass_name]
        # save roi to new catalog
        try:
            signature_catalog.import_vector(
                file_path=roi_path, macroclass_value=int(
                    cfg.project_registry[cfg.reg_roi_macroclass_id]
                ),
                class_value=int(cfg.project_registry[cfg.reg_roi_class_id]),
                macroclass_name=macroclass_name, class_name=class_name,
                calculate_signature=calculate_signature
            )
            if cfg.rs.configurations.action:
                cfg.scp_training.set_signature_catalog(
                    signature_catalog=signature_catalog
                )
                clear_scp_dock_rubber()
                cfg.dock_class_simpl_dlg.ui.undo_save_Button.setEnabled(
                    True
                )
                cfg.dock_class_simpl_dlg.ui.redo_save_Button.setEnabled(
                    False
                )
                cfg.project_registry[cfg.reg_roi_class_id] = int(
                    cfg.project_registry[cfg.reg_roi_class_id]) + 1
                # create table tree
                cfg.scp_training.roi_signature_table_tree()
                # save training input
                if (cfg.project_registry[cfg.reg_save_training_input_check]
                        == 2):
                    cfg.scp_training.save_signature_catalog()
        except Exception as err:
            cfg.logger.log.error(str(err))
        cfg.ui_utils.remove_progress_bar(sound=False)
        return None


# undo training modifications
# noinspection PyTypeChecker
def undo_saved_roi():
    answer = cfg.util_qt.question_box(
        QApplication.translate('semiautomaticclassificationplugin',
                               'Undo save ROI'),
        QApplication.translate('semiautomaticclassificationplugin',
                               'Are you sure you want to undo?')
    )
    if answer is True:
        cfg.logger.log.debug('undo')
        # training input undo
        cfg.scp_training.undo()
        # save training input
        if cfg.project_registry[cfg.reg_save_training_input_check] == 2:
            cfg.scp_training.save_signature_catalog()


# restore training buffered
# noinspection PyTypeChecker
def redo_saved_roi():
    answer = cfg.util_qt.question_box(
        QApplication.translate('semiautomaticclassificationplugin',
                               'Redo save ROI'),
        QApplication.translate('semiautomaticclassificationplugin',
                               'Are you sure you want to redo?')
    )
    if answer is True:
        cfg.logger.log.debug('redo')
        # training input redo
        cfg.scp_training.redo()
        # save training input
        if cfg.project_registry[cfg.reg_save_training_input_check] == 2:
            cfg.scp_training.save_signature_catalog()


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


# create a class (Save button of the simplified panel): the class gets an ID
# and a name, the ROIs drawn afterwards are added to it
def create_class():
    if cfg.scp_training is None or cfg.scp_training.signature_catalog is None:
        # no training input yet: ask where to create it, then go on
        _roi_message('No training file yet: choose where to create it.')
        create_training_input()
        if (cfg.scp_training is None
                or cfg.scp_training.signature_catalog is None):
            return False
    ui = cfg.dock_class_simpl_dlg.ui
    class_id = int(ui.ROI_Macroclass_ID_spin.value())
    name = str(ui.ROI_Macroclass_line.text()).strip()
    if not name:
        _roi_message('Enter a name for the class.', Qgis.MessageLevel.Warning)
        return False
    catalog = cfg.scp_training.signature_catalog
    if class_id in catalog.macroclasses:
        _roi_message(tr('The class %s already exists: each class is '
                        'unique.') % class_id, Qgis.MessageLevel.Warning)
        update_create_button()
        return False
    if name.casefold() in [
            str(n).casefold() for n in catalog.macroclasses.values()]:
        _roi_message(tr('A class named "%s" already exists: each class '
                        'is unique.') % name, Qgis.MessageLevel.Warning)
        update_create_button()
        return False
    cfg.project_registry[cfg.reg_roi_macroclass_id] = class_id
    cfg.project_registry[cfg.reg_roi_macroclass_name] = name
    catalog.macroclasses[class_id] = name
    if class_id not in catalog.macroclasses_color_string:
        catalog.macroclasses_color_string[class_id] = (
            cfg.rs.shared_tools.random_color()
        )
    cfg.scp_training.roi_signature_table_tree()
    if cfg.project_registry[cfg.reg_save_training_input_check] == 2:
        cfg.scp_training.save_signature_catalog()
    _roi_message(
        tr('Class %s (%s) created: draw its ROIs with Polygon or Circle, the '
           'right click adds each ROI to it. For another class, change the '
           'number and the name, then Save.') % (class_id, name)
    )
    return True


# add the ROI just drawn to the class chosen in the panel
def add_roi_to_class():
    if dock_progress.is_active():
        clear_scp_dock_rubber()
        cfg.temporary_roi = None
        _roi_message('Wait for the running processing to finish.',
                     Qgis.MessageLevel.Warning)
        return False
    ui = cfg.dock_class_simpl_dlg.ui
    ok = cfg.scp_training is not None
    class_id = int(ui.ROI_Macroclass_ID_spin.value())
    catalog = None
    if ok:
        catalog = cfg.scp_training.signature_catalog
        ok = catalog is not None and class_id in catalog.macroclasses
    if not ok:
        clear_scp_dock_rubber()
        cfg.temporary_roi = None
        _roi_message(
            'Create the class first: enter its number and name, then click '
            'Save. The ROI was not added.', Qgis.MessageLevel.Warning
        )
        return False
    # use the registered name of the class
    cfg.project_registry[cfg.reg_roi_macroclass_id] = class_id
    cfg.project_registry[cfg.reg_roi_macroclass_name] = (
        catalog.macroclasses[class_id]
    )
    save_roi_to_training()
    return True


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
