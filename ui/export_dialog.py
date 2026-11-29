# Raster Classification
# Copyright (C) 2026 ANABA MANGA (https://anbmng.com).
# Derived from the Semi-Automatic Classification Plugin by Luca Congedo
# (GPL v3 or later). This file is part of Raster Classification and is
# distributed under the same license.

""" Window of the export of all the bands of the band set: file, format,
CRS, extent, resolution, bands to save and options, as in the export window
of QGIS. """

from osgeo import gdal
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QGridLayout, QGroupBox, QLabel,
    QLineEdit, QPushButton, QDoubleSpinBox, QListWidget, QListWidgetItem,
    QComboBox, QCheckBox, QDialogButtonBox, QFileDialog
)
from qgis.core import (
    QgsCoordinateReferenceSystem, QgsCoordinateTransform, QgsProject,
    QgsRectangle
)
from qgis.gui import QgsProjectionSelectionWidget

from ..core.language import tr

COMPRESSIONS = ('DEFLATE', 'LZW', 'NONE')
# (label, GDAL driver, creation options of the format)
FORMATS = (
    ('GeoTIFF', 'GTiff', ['TILED=YES', 'BIGTIFF=IF_SAFER']),
    ('GeoTIFF (BigTIFF, more than 4 GB)', 'GTiff',
     ['TILED=YES', 'BIGTIFF=YES']),
    ('Cloud Optimized GeoTIFF (COG)', 'COG', ['BIGTIFF=IF_SAFER']),
)
RESAMPLINGS = (('Nearest neighbour', 'near'), ('Bilinear', 'bilinear'),
               ('Cubic', 'cubic'))


def _spin(decimals=4, minimum=-1e12, maximum=1e12):
    spin = QDoubleSpinBox()
    spin.setDecimals(decimals)
    spin.setRange(minimum, maximum)
    spin.setButtonSymbols(QDoubleSpinBox.ButtonSymbols.NoButtons)
    return spin


class ExportBandsDialog(QDialog):
    """ Settings of the export; the values are read with values(). """

    def __init__(self, virtual_path, band_names, map_canvas, nodata=None,
                 directory='', parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr('Export all the bands'))
        self.canvas = map_canvas
        dataset = gdal.Open(virtual_path)
        geo = dataset.GetGeoTransform()
        self.size = (dataset.RasterXSize, dataset.RasterYSize)
        self.full_extent = QgsRectangle(
            geo[0], geo[3] + geo[5] * dataset.RasterYSize,
            geo[0] + geo[1] * dataset.RasterXSize, geo[3])
        self.full_resolution = (geo[1], abs(geo[5]))
        self.crs = QgsCoordinateReferenceSystem()
        self.crs.createFromWkt(dataset.GetProjection())
        self.target_crs = self.crs
        band = dataset.GetRasterBand(1)
        self.bytes = max(1, gdal.GetDataTypeSize(band.DataType) // 8)
        self.data_type = gdal.GetDataTypeName(band.DataType)
        self.directory = directory
        layout = QVBoxLayout(self)
        layout.addLayout(self._file_row())
        layout.addWidget(self._extent_group())
        layout.addWidget(self._resolution_group())
        layout.addWidget(self._bands_group(band_names))
        layout.addWidget(self._options_group(nodata))
        self.buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok
            | QDialogButtonBox.StandardButton.Cancel)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        # as in the export window of QGIS: the check box beside the buttons
        self.add_to_map = QCheckBox(tr('Add the saved files to the map'))
        self.add_to_map.setChecked(True)
        bottom = QHBoxLayout()
        bottom.addWidget(self.add_to_map)
        bottom.addStretch(1)
        bottom.addWidget(self.buttons)
        layout.addLayout(bottom)
        self._set_full_extent()
        self._set_full_resolution()
        self._update_info()
        self.resize(580, 760)

    # ---- widgets
    def _file_row(self):
        grid = QGridLayout()
        grid.addWidget(QLabel(tr('File name')), 0, 0)
        self.path_edit = QLineEdit()
        self.path_edit.textChanged.connect(self._update_info)
        grid.addWidget(self.path_edit, 0, 1)
        browse = QPushButton('...')
        browse.setToolTip(tr('Choose the file'))
        browse.clicked.connect(self._browse)
        grid.addWidget(browse, 0, 2)
        grid.addWidget(QLabel(tr('Format')), 1, 0)
        self.format_combo = QComboBox()
        for label, _driver, _options in FORMATS:
            self.format_combo.addItem(tr(label))
        grid.addWidget(self.format_combo, 1, 1, 1, 2)
        grid.addWidget(QLabel(tr('CRS')), 2, 0)
        self.crs_widget = QgsProjectionSelectionWidget()
        self.crs_widget.setCrs(self.crs)
        self.crs_widget.crsChanged.connect(self._crs_changed)
        grid.addWidget(self.crs_widget, 2, 1, 1, 2)
        grid.setColumnStretch(1, 1)
        return grid

    def _extent_group(self):
        box = QGroupBox(tr('Extent'))
        grid = QGridLayout(box)
        self.north, self.west = _spin(), _spin()
        self.east, self.south = _spin(), _spin()
        for spin in (self.north, self.west, self.east, self.south):
            spin.valueChanged.connect(self._update_info)
        grid.addWidget(QLabel(tr('North')), 0, 1, Qt.AlignmentFlag.AlignRight)
        grid.addWidget(self.north, 0, 2)
        grid.addWidget(QLabel(tr('West')), 1, 0, Qt.AlignmentFlag.AlignRight)
        grid.addWidget(self.west, 1, 1)
        grid.addWidget(self.east, 1, 3)
        grid.addWidget(QLabel(tr('East')), 1, 2, Qt.AlignmentFlag.AlignRight)
        grid.addWidget(QLabel(tr('South')), 2, 1, Qt.AlignmentFlag.AlignRight)
        grid.addWidget(self.south, 2, 2)
        full = QPushButton(tr('Band set extent'))
        full.clicked.connect(self._set_full_extent)
        canvas = QPushButton(tr('Map canvas extent'))
        canvas.clicked.connect(self._set_canvas_extent)
        row = QHBoxLayout()
        row.addWidget(full)
        row.addWidget(canvas)
        grid.addLayout(row, 3, 0, 1, 4)
        return box

    def _resolution_group(self):
        box = QGroupBox(tr('Resolution'))
        grid = QGridLayout(box)
        self.x_res, self.y_res = _spin(6, 1e-9), _spin(6, 1e-9)
        self.x_res.valueChanged.connect(self._update_info)
        self.y_res.valueChanged.connect(self._update_info)
        grid.addWidget(QLabel(tr('Horizontal')), 0, 0)
        grid.addWidget(self.x_res, 0, 1)
        grid.addWidget(QLabel(tr('Vertical')), 0, 2)
        grid.addWidget(self.y_res, 0, 3)
        reset = QPushButton(tr('Band set resolution'))
        reset.clicked.connect(self._set_full_resolution)
        grid.addWidget(reset, 0, 4)
        grid.addWidget(QLabel(tr('Resampling')), 1, 0)
        self.resampling = QComboBox()
        for label, _method in RESAMPLINGS:
            self.resampling.addItem(tr(label))
        self.resampling.setToolTip(tr(
            'Used when the CRS or the resolution changes; nearest neighbour '
            'keeps the original values'))
        grid.addWidget(self.resampling, 1, 1, 1, 2)
        self.info = QLabel()
        grid.addWidget(self.info, 2, 0, 1, 5)
        grid.setColumnStretch(1, 1)
        grid.setColumnStretch(3, 1)
        return box

    def _bands_group(self, names):
        box = QGroupBox(tr('Bands to save'))
        layout = QVBoxLayout(box)
        self.band_list = QListWidget()
        self.band_list.setMinimumHeight(120)
        for index, name in enumerate(names):
            item = QListWidgetItem('%s  %s' % (index + 1, name))
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Checked)
            self.band_list.addItem(item)
        self.band_list.itemChanged.connect(self._update_info)
        layout.addWidget(self.band_list)
        row = QHBoxLayout()
        select = QPushButton(tr('Select all'))
        select.clicked.connect(lambda: self._check_all(True))
        clear = QPushButton(tr('Deselect all'))
        clear.clicked.connect(lambda: self._check_all(False))
        row.addWidget(select)
        row.addWidget(clear)
        row.addStretch(1)
        layout.addLayout(row)
        return box

    def _options_group(self, nodata):
        box = QGroupBox(tr('Options'))
        grid = QGridLayout(box)
        grid.addWidget(QLabel(tr('Compression')), 0, 0)
        self.compression = QComboBox()
        self.compression.addItems(
            [tr('Deflate'), tr('LZW'), tr('None')])
        grid.addWidget(self.compression, 0, 1)
        grid.addWidget(QLabel(tr('Data type')), 1, 0)
        grid.addWidget(QLabel(tr('%s (the original values are kept)')
                              % self.data_type), 1, 1)
        self.use_nodata = QCheckBox(tr('NoData value'))
        self.nodata = _spin(0)
        if nodata is not None:
            self.use_nodata.setChecked(True)
            self.nodata.setValue(float(nodata))
        self.nodata.setEnabled(self.use_nodata.isChecked())
        self.use_nodata.toggled.connect(self.nodata.setEnabled)
        grid.addWidget(self.use_nodata, 2, 0)
        grid.addWidget(self.nodata, 2, 1)
        grid.setColumnStretch(1, 1)
        return box

    # ---- coordinates
    def _transform(self, rectangle, source, destination):
        if (not source.isValid() or not destination.isValid()
                or source == destination):
            return rectangle
        return QgsCoordinateTransform(
            source, destination,
            QgsProject.instance()).transformBoundingBox(rectangle)

    def _current_extent(self):
        return QgsRectangle(self.west.value(), self.south.value(),
                            self.east.value(), self.north.value())

    def _show_extent(self, rectangle):
        self.west.setValue(rectangle.xMinimum())
        self.east.setValue(rectangle.xMaximum())
        self.south.setValue(rectangle.yMinimum())
        self.north.setValue(rectangle.yMaximum())

    def _scale(self):
        """ Size of the band set extent in the target CRS compared with the
        size in its own CRS (to express the resolution in the new units). """
        full = self._transform(self.full_extent, self.crs, self.target_crs)
        return (full.width() / self.full_extent.width(),
                full.height() / self.full_extent.height())

    # ---- actions
    def _browse(self):
        path, _filter = QFileDialog.getSaveFileName(
            self, tr('Export all the bands'), self.directory, '*.tif')
        if path:
            self.path_edit.setText(path)

    def _check_all(self, state):
        for index in range(self.band_list.count()):
            self.band_list.item(index).setCheckState(
                Qt.CheckState.Checked if state else Qt.CheckState.Unchecked)

    def _crs_changed(self, crs):
        """ The extent and the resolution follow the new CRS. """
        previous = self.target_crs
        if not crs.isValid() or crs == previous:
            return
        extent = self._transform(self._current_extent(), previous, crs)
        factor_x = (extent.width() / (self.east.value() - self.west.value())
                    if self.east.value() > self.west.value() else 1)
        factor_y = (extent.height() / (self.north.value()
                                       - self.south.value())
                    if self.north.value() > self.south.value() else 1)
        x_res, y_res = self.x_res.value(), self.y_res.value()
        self.target_crs = crs
        self._show_extent(extent)
        self.x_res.setValue(x_res * factor_x)
        self.y_res.setValue(y_res * factor_y)
        self._update_info()

    def _set_full_extent(self):
        self._show_extent(self._transform(
            self.full_extent, self.crs, self.target_crs))

    def _set_canvas_extent(self):
        canvas_crs = self.canvas.mapSettings().destinationCrs()
        self._show_extent(self._transform(
            self.canvas.extent(), canvas_crs, self.target_crs))

    def _set_full_resolution(self):
        scale_x, scale_y = self._scale()
        self.x_res.setValue(self.full_resolution[0] * scale_x)
        self.y_res.setValue(self.full_resolution[1] * scale_y)

    def checked_bands(self):
        return [i + 1 for i in range(self.band_list.count())
                if self.band_list.item(i).checkState()
                == Qt.CheckState.Checked]

    def _update_info(self, *_args):
        if not hasattr(self, 'buttons'):
            return
        width = self.east.value() - self.west.value()
        height = self.north.value() - self.south.value()
        valid = (width > 0 and height > 0 and self.x_res.value() > 0
                 and self.y_res.value() > 0)
        count = len(self.checked_bands())
        if valid:
            columns = max(1, round(width / self.x_res.value()))
            rows = max(1, round(height / self.y_res.value()))
            size = columns * rows * count * self.bytes / 1048576.0
            self.info.setText(tr(
                '%s columns x %s rows, %s bands, about %s MB before '
                'compression') % (columns, rows, count, int(size)))
        else:
            self.info.setText(tr('The extent or the resolution is not '
                                 'valid.'))
        ok = self.buttons.button(QDialogButtonBox.StandardButton.Ok)
        ok.setEnabled(valid and count > 0
                      and len(self.path_edit.text().strip()) > 0)

    def values(self):
        path = self.path_edit.text().strip()
        if not path.lower().endswith('.tif'):
            path += '.tif'
        _label, driver, format_options = FORMATS[
            self.format_combo.currentIndex()]
        return {
            'path': path,
            'driver': driver,
            'format_options': list(format_options),
            'crs': self.target_crs.toWkt(),
            'reproject': self.target_crs != self.crs,
            'window': (self.west.value(), self.north.value(),
                       self.east.value(), self.south.value()),
            'resolution': (self.x_res.value(), self.y_res.value()),
            'resampling': RESAMPLINGS[self.resampling.currentIndex()][1],
            'bands': self.checked_bands(),
            'compression': COMPRESSIONS[self.compression.currentIndex()],
            'nodata': (self.nodata.value() if self.use_nodata.isChecked()
                       else None),
            'add_to_map': self.add_to_map.isChecked(),
        }
