Remotior Sensus 0.8.0 by Luca Congedo (GPL v3 or later),
https://github.com/semiautomaticgit/remotior_sensus

This is a MODIFIED copy of Remotior Sensus 0.8.0, bundled with the plugin
Raster Classification (ANABA MANGA, https://anbmng.com) so that it works
offline. It was first bundled unmodified from the official PyPI wheel
(sha256 69383842ce8979e7ab9bd64068d18dbcb3a20bec318ef3032cd1bd7c3e415995).
The original copyright notices are kept in every file. The changes (2026) are:

* the package is renamed rc_remotior_sensus (all the imports of the package
  inside the library were changed accordingly), so that it cannot clash with
  another copy of Remotior Sensus loaded by another QGIS plugin;
* the tools that the plugin does not use are removed (tools/band_calc,
  band_clip, band_clustering, band_combination, band_dilation, band_erosion,
  band_mask, band_neighbor_pixels, band_pca, band_resample, band_sieve,
  band_spectral_distance, band_stack, band_super_resolution,
  cross_classification, mosaic, raster_edit, raster_label,
  raster_reclassification, raster_report, raster_split, raster_to_vector,
  raster_zonal_stats, vector_to_raster, and ui/jupyter), with the functions
  that only they used (core/session, core/processor, core/processor_functions,
  core/multiprocess_manager, core/bandset_catalog, util/raster_vector,
  util/shared_tools, util/read_write_files ...);
* tools/download_products: new source Sentinel-2 Earth Search (AWS), STAC
  sources added by the user, fixed Landsat HLS collection identifier, STAC
  searches without empty query (MODIS, ASTER, Copernicus DEM), fixed
  Copernicus Data Space nodes;
* tools/band_classification: a singular covariance matrix of a class
  (maximum likelihood) is regularised with a small ridge instead of making
  the classification fail; the error is returned when it cannot be inverted;
* util/shared_tools (prepare_process_files) and core/spectral_signatures
  (calculate_signature): the bands of several resolutions are read on the grid
  of the finest band (it was the grid of the first band, often the coarsest:
  coarse classification maps, and small ROI with one pixel or none in the
  coarse bands, hence empty signatures and a failing maximum likelihood);
* tools/band_classification and core/processor_functions: the maximum
  likelihood uses the mean of the pixels of the ROI (the same as its
  covariance matrix) instead of the signature mean, which differs slightly
  for bands of coarser resolution and made a narrow class reject the pixels
  of its own ROI (16% of them kept, 99% now);
* core/spectral_signatures (remove_signature_by_id): option keep_macroclass, to keep
  a class in the list when its last signature is removed;
* small fixes in core/configurations, core/temporary and util/*.

The complete list of changes is in the git history of
https://github.com/majaes/RasterClassification (folder lib/rc_remotior_sensus,
before that remotior_sensus).
