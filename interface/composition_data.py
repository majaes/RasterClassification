# Raster Classification
# Copyright (C) 2026 ANABA MANGA (https://anbmng.com).
# Derived from the Semi-Automatic Classification Plugin by Luca Congedo
# (GPL v3 or later). This file is part of Raster Classification and is
# distributed under the same license.

""" Tables and shared state of the color compositions. """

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
]


# spectral roles: (center wavelength in micrometers, tolerance)
ROLES = {
    'blue': (0.485, 0.04),
    'green': (0.560, 0.04),
    'red': (0.660, 0.04),
    'nir': (0.850, 0.05),
    'swir1': (1.610, 0.12),
    'swir2': (2.200, 0.15),
}
# Sentinel-2 band names for each role (used when wavelengths are missing)
S2_NAMES = {
    'blue': ('B02',), 'green': ('B03',), 'red': ('B04',),
    'nir': ('B08', 'B8A'), 'swir1': ('B11',), 'swir2': ('B12',),
}
ROLE_LABELS = {
    'blue': 'Blue (B02)', 'green': 'Green (B03)', 'red': 'Red (B04)',
    'nir': 'NIR (B08)', 'swir1': 'SWIR1 (B11)', 'swir2': 'SWIR2 (B12)',
}

CUSTOM_LABEL = 'Other (choose the bands)'

# every preset combo created (dock, toolbar)
COMBOS = []
CUSTOM_WIDGETS = []


# color composites: (label, (red, green, blue)); the first is the default
COMPOSITES = [
    ('Natural color (true color)', ('red', 'green', 'blue')),
    ('Color infrared (vegetation in red)', ('nir', 'red', 'green')),
    ('Agriculture', ('swir1', 'nir', 'blue')),
    ('Healthy vegetation', ('nir', 'swir1', 'blue')),
    ('Short-wave infrared', ('swir2', 'nir', 'red')),
    ('Urban', ('swir2', 'swir1', 'red')),
    ('Geology', ('swir2', 'swir1', 'blue')),
]
# spectral indices: (label, formula with two roles, min, max, ramp name)
INDICES = [
    ('NDVI - vegetation', ('nir', 'red'), -0.2, 0.9, 'RdYlGn'),
    ('NDWI - water', ('green', 'nir'), -0.8, 0.8, 'RdYlBu'),
    ('NDBI - built-up', ('swir1', 'nir'), -0.8, 0.5, 'Spectral'),
    ('NBR - burned areas', ('nir', 'swir2'), -0.5, 0.9, 'RdYlGn'),
]


# running tasks (kept alive until they finish)
TASKS = []
# ids of the index layers added to the map
INDEX_LAYER_IDS = []
