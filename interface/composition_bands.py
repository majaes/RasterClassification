# Raster Classification
# Copyright (C) 2026 ANABA MANGA (https://anbmng.com).
# Derived from the Semi-Automatic Classification Plugin by Luca Congedo
# (GPL v3 or later). This file is part of Raster Classification and is
# distributed under the same license.

""" Band finding by wavelength and helpers of the active band set. """

import re

from qgis.core import Qgis

from ..core import config as cfg
from ..core import dock_progress
from ..core.language import tr
from .composition_data import ROLES, S2_NAMES, ROLE_LABELS, TASKS


__all__ = [
    '_wavelength_um',
    'find_band',
    '_message',
    '_active_bandset',
    'missing_roles',
    '_missing_message',
    'is_busy',
]


def _wavelength_um(value):
    try:
        value = float(value)
    except (TypeError, ValueError):
        return None
    if value <= 0:
        return None
    # nanometers to micrometers
    return value / 1000 if value > 50 else value


def find_band(bandset_x, role):
    """ Return the band number of the band that best matches the role. """
    center, tolerance = ROLES[role]
    best = None
    best_distance = None
    for band in bandset_x.bands:
        wavelength = _wavelength_um(band['wavelength'])
        if wavelength is None:
            continue
        distance = abs(wavelength - center)
        if distance <= tolerance and (
                best_distance is None or distance < best_distance):
            best, best_distance = int(band['band_number']), distance
    if best is not None:
        return best
    # fallback: Sentinel-2 band name
    for name in S2_NAMES[role]:
        pattern = re.compile(r'(^|[_\W])%s(\W|_|$)' % name, re.IGNORECASE)
        for band in bandset_x.bands:
            if pattern.search(str(band['name'])):
                return int(band['band_number'])
    return None


def _message(text, level=Qgis.MessageLevel.Warning):
    cfg.iface.messageBar().pushMessage(
        'Raster Classification', tr(text), level=level, duration=8
    )


def _active_bandset(quiet=False):
    number = cfg.project_registry[cfg.reg_active_bandset_number]
    bandset_x = cfg.bandset_catalog.get_bandset_by_number(number)
    if bandset_x is None or bandset_x.get_band_count() == 0:
        if not quiet:
            _message('Add bands to the band set first (Open file or '
                     'Add layer).')
        return None, number
    return bandset_x, number


def missing_roles(bandset_x, roles):
    """ Labels of the roles without a matching band in the band set. """
    if bandset_x is None:
        return [ROLE_LABELS[r] for r in roles]
    return [ROLE_LABELS[r] for r in roles if find_band(bandset_x, r) is None]


def _missing_message(name, missing):
    return tr('%s needs the band(s): %s. Add them to the band set.') % (
        name, ', '.join(missing))


def is_busy():
    """ True while a processing (index calculation, band loading) runs. """
    return bool(TASKS) or dock_progress.is_active()
