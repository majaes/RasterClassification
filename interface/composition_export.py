# Raster Classification
# Copyright (C) 2026 ANABA MANGA (https://anbmng.com).
# Derived from the Semi-Automatic Classification Plugin by Luca Congedo
# (GPL v3 or later). This file is part of Raster Classification and is
# distributed under the same license.

""" Export of the displayed composition (its three bands) with the export
window of QGIS. """

import os

from qgis.core import QgsProject

from ..core import config as cfg
from .composition_bands import _message


__all__ = [
    'export_composition_native',
]


def build_composition_vrt(source, bands, names, path):
    """ Virtual raster with only the bands of the composition, in the order
    red, green, blue, named as in the band set. """
    from osgeo import gdal
    gdal.UseExceptions()
    dataset = gdal.Translate(path, source, format='VRT', bandList=bands)
    for index, band in enumerate(bands):
        dataset.GetRasterBand(index + 1).SetDescription(names[band - 1])
    dataset.FlushCache()
    dataset = None
    return path


def _composition_three_band_layer(layer, number):
    """ Temporary layer (not shown) that holds only the three bands used by
    the displayed composition, shown like it; None if it cannot be made. """
    try:
        renderer = layer.renderer()
        bands = [renderer.redBand(), renderer.greenBand(),
                 renderer.blueBand()]
        bandset_x = cfg.bandset_catalog.get_bandset_by_number(number)
        names = [str(n) for n in bandset_x.bands['name'].tolist()]
        path = cfg.rs.configurations.temp.temporary_file_path(
            name_suffix='.vrt')
        build_composition_vrt(layer.source().split('|')[0], bands, names,
                              path)
        temporary = cfg.iface.addRasterLayer(path, layer.name())
        if temporary is None or not temporary.isValid():
            return None, path
        cfg.util_qgis.set_raster_contrast_enhancement(
            temporary, cfg.default_contrast)
        node = QgsProject.instance().layerTreeRoot().findLayer(
            temporary.id())
        if node is not None:
            node.setItemVisibilityChecked(False)
        return temporary, path
    except Exception as err:
        cfg.log_exception(err)
        return None, None


def export_composition_native():
    """ Open the export window of QGIS (Save raster layer as) for the
    displayed composition: format, extent, resolution and options as in
    QGIS. Only the three bands used by the composition are offered to the
    export (a temporary layer holds them); the mode "Image" saves the colours
    as displayed. """
    number = cfg.project_registry[cfg.reg_active_bandset_number]
    layer = cfg.virtual_bandset_dict.get(number)
    try:
        valid = (layer is not None and cfg.util_qgis.get_qgis_project()
                 .mapLayer(layer.id()) is not None)
    except RuntimeError:
        valid = False
    if not valid:
        _message('Display a color composition first.')
        return False
    temporary, _path = _composition_three_band_layer(layer, number)
    try:
        cfg.iface.setActiveLayer(temporary if temporary is not None
                                 else layer)
        cfg.iface.actionLayerSaveAs().trigger()
    finally:
        # the file of the temporary layer stays in the temporary folder of
        # the session: the export of QGIS runs in a task that may still read
        # it when the window is closed
        if temporary is not None:
            QgsProject.instance().removeMapLayer(temporary.id())
    return True
