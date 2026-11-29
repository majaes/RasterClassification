# SemiAutomaticClassificationPlugin
# The Semi-Automatic Classification Plugin for QGIS allows for the supervised 
# classification of remote sensing images, providing tools for the download, 
# the preprocessing and postprocessing of images.
# begin: 2012-12-29
# Copyright (C) 2012-2026 by Luca Congedo.
# Author: Luca Congedo
# Email: ing.congedoluca@gmail.com
#
# This file is part of SemiAutomaticClassificationPlugin.
# SemiAutomaticClassificationPlugin is free software: you can redistribute it 
# and/or modify it under the terms of the GNU General Public License 
# as published by the Free Software Foundation, 
# either version 3 of the License, or (at your option) any later version.
# SemiAutomaticClassificationPlugin is distributed in the hope that it will be 
# useful, but WITHOUT ANY WARRANTY; without even the implied warranty
# of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.
# See the GNU General Public License for more details.
# You should have received a copy of the GNU General Public License
# along with SemiAutomaticClassificationPlugin. 
# If not, see <https://www.gnu.org/licenses/>.
"""Classification: actions that run the classifier."""

from qgis.core import Qgis
from ..core.language import tr
from .classification_run import run_classifier

cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])


# perform classification
def run_classification_action():
    run_classifier()


# perform classification
def run_classification_action_simplified():
    try:
        output = run_classifier(simplified=True)
    except Exception as err:
        cfg.logger.log.error(str(err))
        cfg.ui_utils.remove_progress_bar(sound=False, failed=True)
        cfg.iface.messageBar().pushMessage(
            'Raster Classification', tr('Classification failed: %s') % err,
            level=Qgis.MessageLevel.Critical, duration=10
        )
        return
    if output is False:
        # no training data or an empty signature list
        return
    if output is not None and getattr(output, 'check', False):
        cfg.iface.messageBar().pushMessage(
            'Raster Classification',
            tr('Classification finished: the map is added to the layers.'),
            level=Qgis.MessageLevel.Success, duration=6
        )


# save classifier
def save_classifier_action():
    output = run_classifier(save_classifier=True)
    return output
