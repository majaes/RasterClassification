# Raster Classification
# Copyright (C) 2026 ANABA MANGA (https://anbmng.com).
# Derived from the Semi-Automatic Classification Plugin by Luca Congedo
# (GPL v3 or later). This file is part of Raster Classification and is
# distributed under the same license.

""" Custom composition: row of band lists (R, G, B). """

from qgis.PyQt.QtWidgets import QComboBox, QWidget, QHBoxLayout, QLabel

from ..core import config as cfg
from ..core.language import tr
from .composition_data import CUSTOM_WIDGETS
from .composition_bands import _wavelength_um, _active_bandset, find_band
from .composition_index import hide_index_layers


__all__ = [
    '_band_label',
    'create_custom_widget',
    'fill_custom_widget',
    'apply_custom',
    'show_custom',
    'hide_custom_widgets',
]


def _band_label(band):
    """ Short label of a band: name and center wavelength. """
    name = str(band['name'])
    last = name.split('_')[-1]
    short = last if len(last) <= 12 else name
    wavelength = _wavelength_um(band['wavelength'])
    if wavelength is not None and wavelength < 50:
        return '%s (%g \u00b5m)' % (short, wavelength)
    return short


def create_custom_widget(parent):
    """ Row with one list of bands for each of R, G and B. """
    widget = QWidget(parent)
    layout = QHBoxLayout(widget)
    layout.setContentsMargins(0, 0, 0, 0)
    widget.combos = []
    for letter, tip in (('R', 'Red'), ('G', 'Green'), ('B', 'Blue')):
        label = QLabel(letter, widget)
        label.setToolTip('%s band' % tip)
        combo = QComboBox(widget)
        combo.setToolTip('Band displayed in %s' % tip.lower())
        combo.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        combo.setMinimumContentsLength(8)
        combo.activated.connect(lambda _i, w=widget: apply_custom(w))
        layout.addWidget(label)
        layout.addWidget(combo, 1)
        widget.combos.append(combo)
    widget.setVisible(False)
    CUSTOM_WIDGETS.append(widget)
    return widget


def fill_custom_widget(widget, bandset_x):
    """ List the bands of the band set; keep the choice when possible. """
    previous = [c.currentData() for c in widget.combos]
    numbers = sorted(int(b['band_number']) for b in bandset_x.bands)
    defaults = []
    for i, role in enumerate(('red', 'green', 'blue')):
        value = previous[i] if previous[i] in numbers else None
        if value is None:
            value = find_band(bandset_x, role)
        if value is None:
            value = numbers[min(2 - i, len(numbers) - 1)]
        defaults.append(value)
    for combo, default in zip(widget.combos, defaults):
        combo.blockSignals(True)
        combo.clear()
        for band in sorted(bandset_x.bands, key=lambda b: b['band_number']):
            combo.addItem(_band_label(band), int(band['band_number']))
        combo.setCurrentIndex(max(0, combo.findData(default)))
        combo.blockSignals(False)


def apply_custom(widget):
    bandset_x, number = _active_bandset()
    if bandset_x is None:
        return False
    numbers = [c.currentData() for c in widget.combos]
    if None in numbers:
        return False
    cfg.composition_layer_name = tr('Custom composition')
    try:
        result = bool(cfg.utils.set_rgb_color_composite(
            '%s-%s-%s' % tuple(numbers), number
        ))
    finally:
        cfg.composition_layer_name = None
    if result:
        hide_index_layers()
    return result


def show_custom(widget):
    bandset_x, _n = _active_bandset()
    if bandset_x is None:
        return False
    fill_custom_widget(widget, bandset_x)
    widget.setVisible(True)
    return apply_custom(widget)


def hide_custom_widgets():
    for widget in CUSTOM_WIDGETS:
        widget.setVisible(False)
