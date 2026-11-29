# Raster Classification
# Copyright (C) 2026 ANABA MANGA (https://anbmng.com).
# Derived from the Semi-Automatic Classification Plugin by Luca Congedo
# (GPL v3 or later). This file is part of Raster Classification and is
# distributed under the same license.

""" Predefined color compositions and spectral indices.

A preset picks the bands of the active band set by their center wavelength
(or, for Sentinel-2 files, by the band name such as B04 or B8A), so the user
does not need to count band positions.
"""

from qgis.PyQt.QtWidgets import QComboBox

from ..core import config as cfg
from ..core.language import tr
from .composition_data import (
    ROLES, S2_NAMES, ROLE_LABELS, CUSTOM_LABEL, COMBOS, CUSTOM_WIDGETS,
    COMPOSITES, INDICES, TASKS, INDEX_LAYER_IDS
)
from .composition_bands import (
    _wavelength_um, find_band, _message, _active_bandset, missing_roles,
    _missing_message, is_busy
)
from .composition_index import (
    hide_index_layers, _combo_back_to_composition, IndexTask, apply_index
)
from .composition_custom import (
    _band_label, create_custom_widget, fill_custom_widget, apply_custom,
    show_custom, hide_custom_widgets
)
from .composition_apply import apply_composite, apply_default
from .composition_export import (
    export_composition_native, ExportBandsTask, export_all_bands
)

__all__ = [
    'ROLES',
    'S2_NAMES',
    'ROLE_LABELS',
    'CUSTOM_LABEL',
    'COMBOS',
    'CUSTOM_WIDGETS',
    'COMPOSITES',
    'INDICES',
    'TASKS',
    'INDEX_LAYER_IDS',
    '_wavelength_um',
    'find_band',
    '_message',
    '_active_bandset',
    'missing_roles',
    '_missing_message',
    'is_busy',
    'hide_index_layers',
    '_combo_back_to_composition',
    'IndexTask',
    'apply_index',
    '_band_label',
    'create_custom_widget',
    'fill_custom_widget',
    'apply_custom',
    'show_custom',
    'hide_custom_widgets',
    'apply_composite',
    'apply_default',
    'export_composition_native',
    'ExportBandsTask',
    'export_all_bands',
    'PresetCombo',
    'preset_selected',
    'retranslate',
    'create_combo',
]


class PresetCombo(QComboBox):
    """ Combo of the predefined compositions; the entries whose bands are
    not in the band set are greyed out, with the missing bands as tooltip. """

    def showPopup(self):
        try:
            bandset_x, _n = _active_bandset(quiet=True)
            model = self.model()
            n = len(COMPOSITES)
            if is_busy():
                # a processing is running: no other composition can be
                # chosen until it is finished
                for i in range(self.count()):
                    item = model.item(i)
                    item.setEnabled(False)
                    item.setToolTip('Wait for the running processing')
                QComboBox.showPopup(self)
                return
            for i in range(self.count()):
                if i >= n + len(INDICES):
                    # custom composition: needs at least one band
                    model.item(i).setEnabled(bandset_x is not None)
                    continue
                roles = COMPOSITES[i][1] if i < n else INDICES[i - n][1]
                missing = missing_roles(bandset_x, roles)
                item = model.item(i)
                item.setEnabled(not missing)
                item.setToolTip(
                    '' if not missing else 'Missing: %s' % ', '.join(missing)
                )
        except Exception as err:
            cfg.log_exception(err)
        QComboBox.showPopup(self)



def preset_selected(combo, previous):
    index = combo.currentIndex()
    if is_busy():
        # not while another processing runs (wheel or keyboard)
        combo.blockSignals(True)
        combo.setCurrentIndex(previous)
        combo.blockSignals(False)
        _message('Wait for the running processing to finish.')
        return
    n = len(COMPOSITES)
    custom_index = n + len(INDICES)
    ok = False
    try:
        if index == custom_index:
            widget = getattr(combo, 'custom_widget', None)
            ok = widget is not None and show_custom(widget)
            if ok:
                combo.setProperty('composition', index)
        elif index < n:
            hide_custom_widgets()
            ok = apply_composite(COMPOSITES[index][1], COMPOSITES[index][0])
            if ok:
                combo.setProperty('composition', index)
        else:
            # the calculation starts in the background: the combo shows the
            # index, and goes back to the composition if it fails
            ok = apply_index(*INDICES[index - n])
    except Exception as err:
        cfg.logger.log.error(str(err))
        _message(str(err))
    if ok:
        combo.setProperty('previous', index)
    else:
        combo.blockSignals(True)
        combo.setCurrentIndex(previous)
        combo.blockSignals(False)


def retranslate():
    """ The entries of the lists are shown in the language of the plugin. """
    for combo in COMBOS:
        labels = [c[0] for c in COMPOSITES] + [i[0] for i in INDICES]
        for index, label in enumerate(labels):
            if index < combo.count():
                combo.setItemText(index, tr(label))
        if combo.count() > len(labels):
            combo.setItemText(len(labels), tr(CUSTOM_LABEL))


def create_combo(parent, with_custom=False):
    combo = PresetCombo(parent)
    for label, _roles in COMPOSITES:
        combo.addItem(label)
    for label, *_rest in INDICES:
        combo.addItem(label)
    if with_custom:
        combo.addItem(CUSTOM_LABEL)
    combo.setProperty('previous', 0)
    combo.setProperty('composition', 0)
    combo.setToolTip(
        'Color composition of the band set (default: natural color), or '
        'calculation of a spectral index. Entries that need bands missing '
        'from the band set are greyed out.'
    )
    combo.activated.connect(
        lambda _i, c=combo: preset_selected(c, c.property('previous') or 0)
    )
    COMBOS.append(combo)
    return combo
