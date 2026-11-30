# Raster Classification
# Copyright (C) 2026 ANABA MANGA (https://anbmng.com).
# Derived from the Semi-Automatic Classification Plugin by Luca Congedo
# (GPL v3 or later). This file is part of Raster Classification and is
# distributed under the same license.

""" Display of the predefined color compositions. """

from ..core import config as cfg
from ..core.language import tr
from .composition_data import COMPOSITES, COMBOS
from .composition_bands import _message, _active_bandset, missing_roles, _missing_message, find_band
from .composition_index import hide_index_layers
from .composition_custom import hide_custom_widgets


__all__ = [
    'apply_composite',
    'apply_default',
]


def apply_composite(roles, name='This composition', quiet=False):
    bandset_x, number = _active_bandset(quiet)
    if bandset_x is None:
        return False
    missing = missing_roles(bandset_x, roles)
    if missing:
        if not quiet:
            _message(_missing_message(name, missing))
        return False
    numbers = [find_band(bandset_x, r) for r in roles]
    cfg.composition_layer_name = tr(name) if name != 'This composition' else None
    try:
        result = bool(cfg.utils.set_rgb_color_composite(
            '%s-%s-%s' % tuple(numbers), number
        ))
    finally:
        cfg.composition_layer_name = None
    if result:
        hide_index_layers()
    return result


def apply_default():
    """ Display the natural color composite of a new band set; when the
    bands are not recognized, the first three bands are used. """
    if not apply_composite(COMPOSITES[0][1], COMPOSITES[0][0], quiet=True):
        number = cfg.project_registry[cfg.reg_active_bandset_number]
        cfg.composition_layer_name = tr(COMPOSITES[0][0])
        # a raster already composed (R, G, B in this order) is shown as it
        # is; otherwise the first three bands are taken as blue, green, red
        rgb = '3-2-1'
        try:
            bands = cfg.bandset_catalog.get_bandset_by_number(number).bands
            if bands.shape[0] == 3 or (
                    bands.shape[0] > 0 and bands['raster_band'].max() > 1):
                rgb = '1-2-3'
        except Exception as err:
            cfg.logger.log.error(str(err))
        try:
            cfg.utils.set_rgb_color_composite(rgb, number)
        finally:
            cfg.composition_layer_name = None
    hide_custom_widgets()
    for combo in COMBOS:
        combo.blockSignals(True)
        combo.setCurrentIndex(0)
        combo.setProperty('previous', 0)
        combo.setProperty('composition', 0)
        combo.blockSignals(False)
