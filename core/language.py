# Raster Classification
# Copyright (C) 2026 ANABA MANGA (https://anbmng.com).
# Derived from the Semi-Automatic Classification Plugin by Luca Congedo
# (GPL v3 or later). This file is part of Raster Classification and is
# distributed under the same license.

""" Language of the plugin (English or French), changed from the Settings tab
without restarting QGIS.

English is the source language. French is installed as a dictionary
translator for the contexts of the plugin; the texts written by hand in the
panel go through tr(). """

import sys

from qgis.PyQt.QtCore import QCoreApplication, QSettings, QTranslator

from .fr_translations import FR
from .fr_extra import FR_EXTRA, REPLACE_RULES

# English is the default language; the choice made in the Settings tab is
# stored under this key
SETTING_KEY = 'RasterClassification/ui_language'
LANGUAGES = ('en', 'fr')
# Qt contexts of the plugin (generated interfaces and hand written texts)
CONTEXTS = {
    'DockClassSimplified', 'DockClass', 'SemiAutomaticClassificationPlugin',
    'semiautomaticclassificationplugin', 'SCP_Widget', 'ScatterPlot',
    'SpectralSignaturePlot', 'RasterClassification'
}

# texts written by hand (panel, messages, Settings tab)
EXTRA = {
    'Color composition': 'Composition colorée',
    'Custom composition': 'Composition personnalisée',
    'SV Classification': 'Classification SV',
    'Band set definition': 'Définition du jeu de bandes',
    'ROI & Classification': 'ROI et classification',
    'ROI && Classification': 'ROI et classification',
    'Download products': 'Téléchargement',
    'Settings': 'Paramètres',
    'Training file': "Fichier d'entraînement",
    'Class': 'Classe',
    'ROI': 'ROI',
    'Name': 'Nom',
    'Create': 'Créer',
    'Delete Class': 'Supprimer la classe',
    'Delete ROI': 'Supprimer ROI',
    'Circle': 'Cercle',
    'Polygon': 'Polygone',
    'Undo': 'Annuler',
    'Redo': 'Rétablir',
    'Spectral plot': 'Graphique spectral',
    'New file': 'Nouveau fichier',
    'Open file': 'Ouvrir un fichier',
    'Import file': 'Importer un fichier',
    'Export ROIs': 'Exporter les ROI',
    'Reset': 'Réinitialiser',
    'Add layer': 'Ajouter une couche',
    'Move up': 'Monter',
    'Move down': 'Descendre',
    'Delete row': 'Supprimer la ligne',
    'Satellite': 'Satellite',
    'Composition': 'Composition',
    'Band name': 'Nom de bande',
    'Center wavelength': "Longueur d'onde centrale",
    'Traitement': 'Traitement',
    'Processing': 'Traitement',
    'Algorithm': 'Algorithme',
    'Preview': 'Aperçu',
    'RUN': 'Lancer',
    'Cancel': 'Annuler',
    'Cancel the processing or the loading':
        'Annuler le traitement ou le chargement',
    'Natural color (true color)': 'Couleurs naturelles (vraies couleurs)',
    'Color infrared (vegetation in red)':
        'Infrarouge couleur (végétation en rouge)',
    'Agriculture': 'Agriculture',
    'Healthy vegetation': 'Végétation saine',
    'Short-wave infrared': 'Infrarouge à ondes courtes',
    'Urban': 'Urbain',
    'Geology': 'Géologie',
    'NDVI - vegetation': 'NDVI - végétation',
    'NDWI - water': 'NDWI - eau',
    'NDBI - built-up': 'NDBI - zones bâties',
    'NBR - burned areas': 'NBR - zones brûlées',
    'Other (choose the bands)': 'Autre (choisir les bandes)',
    # download tab and credits
    'Search parameters': 'Paramètres de recherche',
    'Product list': 'Liste de produits',
    'Download': 'Télécharger',
    'Raster Classification guides you from the bands of a satellite image to '
    'a land cover map: colour compositions and spectral indices, supervised '
    'classification (classes, training areas, preview, classification) and '
    'the download of Sentinel-2, Landsat, MODIS, ASTER and elevation data. '
    'It works offline for the processing, in English and in French.':
        "Raster Classification vous guide des bandes d'une image satellite à "
        "une carte d'occupation du sol : compositions colorées et indices "
        "spectraux, classification supervisée (classes, zones "
        "d'entraînement, aperçu, classification) et téléchargement de "
        "données Sentinel-2, Landsat, MODIS, ASTER et d'altitude. Le "
        "traitement fonctionne hors ligne, en anglais et en français.",
    '<b>Raster Classification</b> %s &copy; 2026 '
    '<a href="https://anbmng.com">ANABA MANGA</a>, developed and maintained '
    'by the author (GNU General Public License v3 or later).':
        '<b>Raster Classification</b> %s &copy; 2026 '
        '<a href="https://anbmng.com">ANABA MANGA</a>, développé et maintenu '
        'par l\'auteur (licence publique générale GNU v3 ou ultérieure).',
    'Includes code of the <a href="https://github.com/semiautomaticgit/'
    'SemiAutomaticClassificationPlugin">Semi-Automatic Classification '
    'Plugin</a> and of the <a href="https://github.com/semiautomaticgit/'
    'remotior_sensus">Remotior Sensus</a> library by Luca Congedo (GPL v3 or '
    'later).':
        'Reprend du code du <a href="https://github.com/semiautomaticgit/'
        'SemiAutomaticClassificationPlugin">Semi-Automatic Classification '
        'Plugin</a> et de la bibliothèque <a href="https://github.com/'
        'semiautomaticgit/remotior_sensus">Remotior Sensus</a> de Luca '
        'Congedo (GPL v3 ou ultérieure).',
    'Search and download: <a href="https://dataspace.copernicus.eu">'
    'Copernicus Data Space Ecosystem</a>, <a href="https://planetary'
    'computer.microsoft.com">Microsoft Planetary Computer</a>, <a '
    'href="https://www.earthdata.nasa.gov">NASA Earthdata</a> (HLS) and '
    '<a href="https://earth-search.aws.element84.com/v1">Earth Search</a> '
    '(Element 84, AWS Open Data). Map data &copy; <a href="https://www.'
    'openstreetmap.org/copyright">OpenStreetMap</a> contributors.':
        'Recherche et téléchargement : <a href="https://dataspace.'
        'copernicus.eu">Copernicus Data Space Ecosystem</a>, <a '
        'href="https://planetarycomputer.microsoft.com">Microsoft Planetary '
        'Computer</a>, <a href="https://www.earthdata.nasa.gov">NASA '
        'Earthdata</a> (HLS) et <a href="https://earth-search.aws.element84.'
        'com/v1">Earth Search</a> (Element 84, AWS Open Data). Données '
        'cartographiques &copy; contributeurs <a href="https://www.'
        'openstreetmap.org/copyright">OpenStreetMap</a>.',
    'Contains modified Copernicus Sentinel data. Respect the licence of the '
    'data of each provider.':
        'Contient des données Copernicus Sentinel modifiées. Respectez la '
        'licence des données de chaque fournisseur.',
    'The class %s already exists: each class is unique.':
        'La classe %s existe déjà : chaque classe est unique.',
    '%s needs the band(s): %s. Add them to the band set.':
        '%s nécessite la ou les bandes : %s. Ajoutez-les au jeu de bandes.',
    'Unable to open band %s': 'Impossible d\'ouvrir la bande %s',
    'Calculating %s in the background (progress in the Tasks panel, you '
    'can keep working). The result is added to the map when finished.':
        'Calcul de %s en arrière-plan (progression dans le panneau des '
        'tâches, vous pouvez continuer à travailler). Le résultat est '
        'ajouté à la carte à la fin.',
    '%s calculation stopped.': 'Le calcul de %s est arrêté.',
    'Unable to open the %s result': 'Impossible d\'ouvrir le résultat %s',
    '%s calculated: %s': '%s calculé : %s',
    'Classification failed: %s': 'La classification a échoué : %s',
    'Preview failed: %s': "L'aperçu a échoué : %s",
    'Satellite detected: %s. You can change it in the Wavelength menu.':
        'Satellite détecté : %s. Vous pouvez le changer dans le menu '
        'Satellite.',
    'Loading cancelled.': 'Chargement annulé.',
    'Loading bands ...': 'Chargement des bandes ...',
    'Add bands to the band set first (Open file or Add layer).':
        "Ajoutez d'abord des bandes au jeu de bandes (Ouvrir un fichier ou "
        "Ajouter une couche).",
    'Band set': 'Jeu de bandes',
    'Satellite and composition': 'Satellite et composition',
    'Classes and ROIs': 'Classes et ROI',
    'Needed to download Sentinel-2 products from Copernicus. Free account: <a href="https://dataspace.copernicus.eu/">dataspace.copernicus.eu</a>':
        'Nécessaire pour télécharger les produits Sentinel-2 de Copernicus. Compte gratuit : <a href="https://dataspace.copernicus.eu/">dataspace.copernicus.eu</a>',
    'Needed to download Harmonized Landsat Sentinel-2. Free account: <a href="https://urs.earthdata.nasa.gov">urs.earthdata.nasa.gov</a>':
        'Nécessaire pour télécharger Harmonized Landsat Sentinel-2. Compte gratuit : <a href="https://urs.earthdata.nasa.gov">urs.earthdata.nasa.gov</a>',
    'Earth Search and Microsoft Planetary Computer need no account.':
        'Earth Search et Microsoft Planetary Computer ne demandent aucun compte.',
    'User name': "Nom d'utilisateur",
    'Password': 'Mot de passe',
    'The clicked point is outside the first band of the band set, or its coordinates could not be converted. Click on the image.':
        "Le point cliqué est hors de la première bande du jeu de bandes, ou ses coordonnées n'ont pas pu être converties. Cliquez sur l'image.",
    'Export': 'Exporter',
    'Save the displayed composition as an 8 bit RGB GeoTIFF, with the same contrast stretch as the display':
        "Enregistre la composition affichée en GeoTIFF RVB 8 bits, avec le même étirement du contraste que l'affichage",
    'Export the composition': 'Exporter la composition',
    'Exporting ...': 'Export en cours ...',
    'Composition saved: %s': 'Composition enregistrée : %s',
    'Export failed: %s': "Échec de l'export : %s",
    'Display a color composition first.': "Affichez d'abord une composition colorée.",
    'File path': 'Chemin du fichier',
    'Save the displayed composition (8 bit, same stretch as the display) or all the bands with their original values':
        "Enregistre la composition affichée (8 bits, même étirement que l'affichage) ou toutes les bandes avec leurs valeurs d'origine",
    'Displayed composition (8 bit, stretched)': 'Composition affichée (8 bits, étirée)',
    'All the bands (original values)': "Toutes les bandes (valeurs d'origine)",
    'Export all the bands': 'Exporter toutes les bandes',
    'Cut the bands to the extent of the map? (Yes: the extent of the map, No: the whole band set)':
        "Découper les bandes à l'emprise de la carte ? (Oui : l'emprise de la carte, Non : tout le jeu de bandes)",
    'The map extent is outside the bands.': "L'emprise de la carte est hors des bandes.",
    'Bands saved: %s': 'Bandes enregistrées : %s',
    'The band set has %s bands and the files do not name a satellite. Use the wavelengths of %s? The bands must be in the order of the satellite.':
        "Le jeu de bandes compte %s bandes et les fichiers ne nomment pas de satellite. Utiliser les longueurs d'onde de %s ? Les bandes doivent être dans l'ordre du satellite.",
    'Displayed composition (QGIS export window)': "Composition affichée (fenêtre d'export de QGIS)",
    'Save the displayed composition with the export window of QGIS (mode Image: the colours as displayed)':
        "Enregistre la composition affichée avec la fenêtre d'export de QGIS (mode Image : les couleurs telles qu'affichées)",
    'All bands': 'Toutes les bandes',
    'Save all the bands of the band set in one GeoTIFF with their original values (no stretch), optionally cut to the map extent':
        "Enregistre toutes les bandes du jeu de bandes dans un GeoTIFF avec leurs valeurs d'origine (sans étirement), éventuellement découpées à l'emprise de la carte",
    'Export 3 bands': 'Exporter 3 bandes',
    'Export all bands': 'Exporter toutes les bandes',
    '3 bands: the displayed composition with the export window of QGIS. All bands: the whole band set with the original values':
        "3 bandes : la composition affichée avec la fenêtre d'export de QGIS. Toutes les bandes : tout le jeu de bandes avec les valeurs d'origine",
    'File name': 'Nom du fichier',
    'Format': 'Format',
    'CRS': 'SCR',
    'Choose the file': 'Choisir le fichier',
    'Extent': 'Emprise',
    'North': 'Nord',
    'West': 'Ouest',
    'East': 'Est',
    'South': 'Sud',
    'Band set extent': 'Emprise du jeu de bandes',
    'Map canvas extent': 'Emprise de la carte',
    'Resolution': 'Résolution',
    'Horizontal': 'Horizontal',
    'Vertical': 'Vertical',
    'Band set resolution': 'Résolution du jeu de bandes',
    'Bands to save': 'Bandes à enregistrer',
    'Select all': 'Tout sélectionner',
    'Deselect all': 'Tout désélectionner',
    'Options': 'Options',
    'Compression': 'Compression',
    'Deflate': 'Deflate',
    'LZW': 'LZW',
    'None': 'Aucune',
    'Data type': 'Type de données',
    '%s (the original values are kept)': "%s (les valeurs d'origine sont conservées)",
    'NoData value': 'Valeur NoData',
    'Add the saved files to the map': 'Ajouter les fichiers sauvegardés à la carte',
    '%s columns x %s rows, %s bands, about %s MB before compression': '%s colonnes x %s lignes, %s bandes, environ %s Mo avant compression',
    'The extent or the resolution is not valid.': "L'emprise ou la résolution n'est pas valide.",
    'Export cancelled.': 'Export annulé.',
    'GeoTIFF (BigTIFF, more than 4 GB)': 'GeoTIFF (BigTIFF, plus de 4 Go)',
    'Cloud Optimized GeoTIFF (COG)': 'GeoTIFF optimisé pour le cloud (COG)',
    'Nearest neighbour': 'Plus proche voisin',
    'Bilinear': 'Bilinéaire',
    'Cubic': 'Cubique',
    'Resampling': 'Rééchantillonnage',
    'Used when the CRS or the resolution changes; nearest neighbour keeps the original values': "Utilisé quand le SCR ou la résolution change ; le plus proche voisin conserve les valeurs d'origine",
    'The address must start with http:// or https://': "L'adresse doit commencer par http:// ou https://",
    'This algorithm needs the Python package %s, which is not installed in this QGIS. Choose another algorithm, for example maximum likelihood.':
        "Cet algorithme nécessite le paquet Python %s, qui n'est pas installé dans ce QGIS. Choisissez un autre algorithme, par exemple le maximum de vraisemblance.",
    'Choose a pretrained segmentation model.': 'Choisissez un modèle de segmentation préentraîné.',
    # Settings tab
    'Language': 'Langue',
    'Interface language of the plugin': "Langue de l'interface du plugin",
    'Download sources': 'Sources de téléchargement',
    'Accounts': 'Comptes',
    'Check the links': 'Vérifier les liens',
    'Checking ...': 'Vérification ...',
    'Source': 'Source',
    'Link': 'Lien',
    'State': 'État',
    'working': 'fonctionne',
    'unreachable': 'inaccessible',
    'Add a source': 'Ajouter une source',
    'Name of the source': 'Nom de la source',
    'STAC API address (URL of the catalog)':
        'Adresse de l\'API STAC (URL du catalogue)',
    'Collection': 'Collection',
    'Assets to download (comma separated)':
        'Fichiers à télécharger (séparés par des virgules)',
    'Add': 'Ajouter',
    'Remove the selected source': 'Retirer la source sélectionnée',
    'Remove': 'Retirer',
    'Credits': 'Crédits',
    'Built-in source': 'Source intégrée',
    'Your source': 'Votre source',
    'Fill the name, the address and the collection.':
        "Renseignez le nom, l'adresse et la collection.",
    'The source "%s" is added: it is in the Products list of the Download '
    'products tab.':
        'La source « %s » est ajoutée : elle est dans la liste Produits de '
        "l'onglet Téléchargement.",
    'The source "%s" already exists.': 'La source « %s » existe déjà.',
    'Source removed.': 'Source retirée.',
    'Select your own source to remove it.':
        'Sélectionnez une de vos sources pour la retirer.',
    'Language changed.': 'Langue modifiée.',
    # messages of the ROI tools and the classification
    'Polygon: left click adds a vertex, right click closes the polygon '
    'and adds it to the class.':
        "Polygone : le clic gauche ajoute un sommet, le clic droit ferme le "
        "polygone et l'ajoute à la classe.",
    'Circle: left click sets the center, move the cursor, right click '
    'sets the radius and adds the circle to the class (Esc cancels).':
        "Cercle : le clic gauche place le centre, déplacez le curseur, le "
        "clic droit fixe le rayon et ajoute le cercle à la classe (Échap "
        "annule).",
    'Enter a name for the class.': 'Saisissez un nom pour la classe.',
    'No training file yet: choose where to create it.':
        "Pas encore de fichier d'entraînement : choisissez où le créer.",
    'Create the class first: enter its number and name, then click '
    'Save. The ROI was not added.':
        "Créez d'abord la classe : saisissez son numéro et son nom, puis "
        "cliquez sur Créer. Le ROI n'a pas été ajouté.",
    'The class %s already exists: each class is unique.':
        'La classe %s existe déjà : chaque classe est unique.',
    'A class named "%s" already exists: each class is unique.':
        'Une classe nommée « %s » existe déjà : chaque classe est unique.',
    'Class %s (%s) created: draw its ROIs with Polygon or Circle, the '
    'right click adds each ROI to it. For another class, change the '
    'number and the name, then Save.':
        'Classe %s (%s) créée : dessinez ses ROI avec Polygone ou Cercle, '
        'le clic droit ajoute chaque ROI à la classe. Pour une autre '
        'classe, changez le numéro et le nom, puis Créer.',
    'Left click first to set the center of the circle.':
        "Cliquez d'abord (clic gauche) pour placer le centre du cercle.",
    'Select the class to delete in the list.':
        'Sélectionnez la classe à supprimer dans la liste.',
    'Preview: click on the map where you want to see the classification '
    '(a small area around the click is classified).':
        "Aperçu : cliquez sur la carte à l'endroit où voir la "
        "classification (une petite zone autour du clic est classée).",
    'Preview switched off.': 'Aperçu désactivé.',
    'Preview added to the map (layer at the top of the list).':
        "Aperçu ajouté à la carte (couche en haut de la liste).",
    'Classification finished: the map is added to the layers.':
        'Classification terminée : la carte est ajoutée aux couches.',
    'Wait for the running processing to finish.':
        'Attendez la fin du traitement en cours.',
    'Wait for the running processing': 'Attendre la fin du traitement',
    'Create the class (number and name) that receives the ROIs':
        'Créer la classe (numéro et nom) qui reçoit les ROI',
    'Delete the selected class with all its ROIs':
        'Supprimer la classe sélectionnée avec tous ses ROI',
    'Show or hide the Raster Classification panel':
        'Afficher ou masquer le panneau Raster Classification',
    'Circle ROI: left click = center, move, right click = radius (adds the '
    'circle to the class)':
        'ROI cercle : clic gauche = centre, déplacer, clic droit = rayon '
        '(ajoute le cercle à la classe)',
    'Polygon ROI: left click = vertex, right click = close (adds the '
    'polygon to the class)':
        'ROI polygone : clic gauche = sommet, clic droit = fermer (ajoute le '
        'polygone à la classe)',
    'Preview: click to switch on, then click on the map; click again to '
    'switch off':
        "Aperçu : cliquez pour activer, puis cliquez sur la carte ; "
        "recliquez pour désactiver",
}




_state = {'code': 'en', 'translator': None, 'hook': None}


def current_language():
    return _state['code']


def _lookup_plain(source):
    text = EXTRA.get(source)
    if text is None:
        text = FR_EXTRA.get(source)
    if text is None:
        text = FR.get(source)
    return text


def lookup(source):
    """ French text of a source text (None when there is none). """
    if not source:
        return None
    text = _lookup_plain(source)
    if text is None and source.startswith('<html><head/><body><p>') and (
            source.endswith('</p></body></html>')):
        # tooltips of the generated interfaces
        inner = source[len('<html><head/><body><p>'):-len('</p></body></html>')]
        translated = lookup(inner)
        if translated is not None:
            text = '<html><head/><body><p>%s</p></body></html>' % translated
    if text is None and ('<' in source):
        # rich texts: parts are replaced
        changed = source
        for english, french in REPLACE_RULES:
            changed = changed.replace(english, french)
        if changed != source:
            text = changed
    if text is None:
        stripped = source.strip()
        if stripped and stripped != source:
            text = _lookup_plain(stripped)
            if text is not None:
                lead = source[:len(source) - len(source.lstrip())]
                trail = source[len(source.rstrip()):]
                text = lead + text + trail
    return text


class _ExcepthookFilter(object):
    """ Python slots called by Qt get their texts decoded as UTF-8. While
    the French translator is installed, Qt (QGIS, when it loads a project
    with layers whose name or path has accents) offers it texts in the local
    8 bit encoding: the conversion of the arguments fails before translate()
    runs, and Python reports 'UnicodeDecodeError: invalid continuation byte'
    with no traceback. The text is not one of the plugin and nothing is lost,
    so this error alone (no traceback) is not reported. Any other error goes
    to the previous hook. """

    def __init__(self, previous):
        self.previous = previous
        self.active = True

    def __call__(self, exc_type, exc_value, exc_tb):
        if (self.active and exc_tb is None
                and issubclass(exc_type, UnicodeDecodeError)):
            return
        self.previous(exc_type, exc_value, exc_tb)


def _install_excepthook_filter():
    hook = _state.get('hook')
    if hook is not None and hook.active:
        return
    hook = _ExcepthookFilter(sys.excepthook)
    sys.excepthook = hook
    _state['hook'] = hook


def _remove_excepthook_filter():
    hook = _state.get('hook')
    if hook is None:
        return
    # restored; when another hook was set above it, this one lets
    # everything through
    if sys.excepthook is hook:
        sys.excepthook = hook.previous
    hook.active = False
    _state['hook'] = None


class DictTranslator(QTranslator):
    """ Translator based on the dictionaries, for the plugin contexts. """

    def translate(self, context, source_text, disambiguation=None, n=-1):
        if context not in CONTEXTS:
            return None
        return lookup(source_text)

    def isEmpty(self):
        return False


def tr(text):
    """ Text of the hand written parts of the interface, in the language. """
    return QCoreApplication.translate('RasterClassification', text)


def uninstall():
    """ Remove the translator of the plugin, including one installed by an
    older copy of the plugin in the same QGIS session (the translator is kept
    on the application object, so that a reinstalled plugin finds it). """
    app = QCoreApplication.instance()
    for translator in (getattr(app, '_raster_classification_translator', None),
                       _state['translator']):
        if translator is not None:
            QCoreApplication.removeTranslator(translator)
    if app is not None:
        app._raster_classification_translator = None
    _state['translator'] = None
    _remove_excepthook_filter()


def set_language(code, remember=True):
    """ Switch the plugin to 'en' or 'fr'. """
    if code not in LANGUAGES:
        return
    uninstall()
    if code == 'fr':
        # a reference is kept: a translator that is collected stops working
        translator = DictTranslator()
        QCoreApplication.installTranslator(translator)
        _install_excepthook_filter()
        _state['translator'] = translator
        app = QCoreApplication.instance()
        if app is not None:
            app._raster_classification_translator = translator
    _state['code'] = code
    if remember:
        QSettings().setValue(SETTING_KEY, code)


def use_qm_files():
    """ True when the language follows QGIS ('auto'): the old translation
    files of the plugin are then used. """
    return str(QSettings().value(SETTING_KEY, 'en')) == 'auto'
