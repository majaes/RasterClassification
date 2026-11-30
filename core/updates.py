# Raster Classification
# Copyright (C) 2026 ANABA MANGA (https://anbmng.com).
# Derived from the Semi-Automatic Classification Plugin by Luca Congedo
# (GPL v3 or later). This file is part of Raster Classification and is
# distributed under the same license.

""" Optional updates through the plugin repository of the author
(anbmng.com).

Nothing here runs unless the user ticks the box of the Settings tab. Ticking
it adds the repository to the QGIS plugin manager (Plugins > Manage and
Install Plugins > Settings): QGIS itself then reports the new versions, the
plugin sends no request of its own. A repository that already exists with the
same name (added by the user or by another plugin of the author) is never
overwritten, and unticking removes the repository only when this plugin was
the one that added it. """

from qgis.core import QgsSettings

REPOSITORY_NAME = 'ANB MNG'
REPOSITORY_URL = 'https://anbmng.com/plugins.xml'
# remembers that the plugin (not the user) added the repository
ADDED_BY_PLUGIN_KEY = 'RasterClassification/updateRepositoryAddedByPlugin'


def _group(name):
    return 'app/plugin_repositories/{}'.format(name)


def is_registered(name=REPOSITORY_NAME):
    return QgsSettings().contains(_group(name) + '/url')


def added_by_plugin(name=REPOSITORY_NAME):
    return QgsSettings().value(
        ADDED_BY_PLUGIN_KEY + '/' + name, False, type=bool)


def register_repository(name=REPOSITORY_NAME, url=REPOSITORY_URL):
    """ Add the repository to QGIS. True when it was added, False when one
    with that name already existed. """
    settings = QgsSettings()
    if settings.contains(_group(name) + '/url'):
        return False
    settings.setValue(_group(name) + '/url', url)
    settings.setValue(_group(name) + '/enabled', True)
    settings.setValue(_group(name) + '/authcfg', '')
    settings.setValue(ADDED_BY_PLUGIN_KEY + '/' + name, True)
    return True


def unregister_repository(name=REPOSITORY_NAME):
    """ Remove the repository, only when the plugin added it. True when it
    was removed. """
    settings = QgsSettings()
    if not settings.value(ADDED_BY_PLUGIN_KEY + '/' + name, False, type=bool):
        return False
    settings.remove(_group(name))
    settings.remove(ADDED_BY_PLUGIN_KEY + '/' + name)
    return True
