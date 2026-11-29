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
"""Band set: shared constants and helpers.
"""

cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])


# raster files of the satellite images read by the plugin (GeoTIFF, JPEG 2000
# of Sentinel-2, ERDAS, virtual rasters, HDF and NetCDF); the sidecar files
# (.aux.xml, .xml, .ovr...) are not listed
RASTER_EXTENSIONS = (
    'tif', 'tiff', 'jp2', 'j2k', 'img', 'vrt', 'hdf', 'h5', 'he5', 'nc',
    'bil', 'bsq', 'bip', 'sid', 'ecw', 'envi'
)
RASTER_FILTER = 'Raster images (%s);;All files (*.*)' % ' '.join(
    '*.%s *.%s' % (e, e.upper()) for e in RASTER_EXTENSIONS
)


def bandset_uid():
    times = cfg.utils.get_time()
    random_int = str(cfg.utils.random_integer(0, 1000))
    uid = '{}_{}'.format(times, random_int)
    return uid


# check accepted dialog
def check_accepted():
    cfg.dialog_accepted = True
