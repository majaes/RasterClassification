# Raster Classification
# Copyright (C) 2026 ANABA MANGA (https://anbmng.com).
# Derived from the Semi-Automatic Classification Plugin by Luca Congedo
# (GPL v3 or later). This file is part of Raster Classification and is
# distributed under the same license.

""" French translations of the interface (complement of fr_translations). """

from .fr_extra_a import FR_EXTRA_A
from .fr_extra_b import FR_EXTRA_B
from .fr_extra_c import FR_EXTRA_C
from .fr_extra_d import FR_EXTRA_D

FR_EXTRA = {**FR_EXTRA_A, **FR_EXTRA_B, **FR_EXTRA_C, **FR_EXTRA_D}

# parts of long texts (rich text) replaced in the French language
REPLACE_RULES = (
    ('Login Copernicus Data Space Ecosystem (',
     'Connexion Copernicus Data Space Ecosystem ('),
    ('Login Harmonized Landsat Sentinel-2 (',
     'Connexion Harmonized Landsat Sentinel-2 ('),
    ('contributors. The cartography is licensed as CC BY-SA.',
     'contributeurs. Le fond de carte est sous licence CC BY-SA.'),
    ('Tile Usage Policy', "Politique d'utilisation des tuiles"),
    ('USGS Spectral Library Version 7 downloaded from',
     'Bibliothèque spectrale USGS version 7 téléchargée depuis'),
    ('>Reference</span>', '>Référence</span>'),
)
