# Development notes

## Layout

| Folder | Content |
|---|---|
| `raster_classification.py` | plugin entry point (`classFactory` is in `__init__.py`) |
| `core/` | configuration, messages, Qt and QGIS helpers (`utils.py` re-exports `utils_system.py`, `utils_files.py`, `utils_qgis_ui.py`, `utils_point.py`, `utils_composite.py`) |
| `plugin_parts/` | the long start-up, panel, signal-connection, settings, project and unload code of the plugin class, split by theme (`raster_classification.py` only keeps the class and the library loading) |
| `interface/` | one module per tool of the panel (band set, classification, download...), the ROI and training-file code in `scp_dock.py` (names re-exported) and `scp_roi.py`, `scp_training_layer.py`, `scp_training_input.py`, `scp_signatures.py`, `scp_menus.py`, `scp_common.py`, the band set code in `bandset_tab.py` (names re-exported) and `bandset_table.py`, `bandset_wavelength.py`, `bandset_files.py`, `bandset_edit.py`, the classification code in `classification_tab.py` (names re-exported) and `classification_run.py`, `classification_options.py`, `classification_preview.py`, `classification_actions.py`, `classification_script.py`, plus `composition_presets.py` (names re-exported from `composition_data/bands/index/custom/apply.py`) and the download code in `download_products_tab.py` (re-exports `download_login/area/search/table/preview.py`) (predefined compositions and indices) and `satellite_detection.py` |
| `ui/` | Qt Designer files (`.ui`) and the generated Python (the main window `ui_raster_classification.py` is split in `ui_raster_classification_part1..5.py` and `_retranslate.py`); the panel tabs are built in `raster_classification_dialog.py` |
| `spectral_signature/`, `map_pointers/` | signature plots (`spectral_signature_plot.py` with the mixins `plot_*.py`) and map tools |
| `lib/rc_remotior_sensus/` | bundled processing library (Remotior Sensus 0.8.0, renamed so that it cannot clash with another copy; the changes are listed in its `README_BUNDLED.txt`) |
| `core/language.py`, `core/fr_translations.py`, `core/fr_extra.py` | English and French of the interface |
| `dev/build_zip.py` | builds the installable zip |
| `releases/` | the zip to install in QGIS |

## Names

The code uses the Raster Classification names (`raster_classification.py`, class `RasterClassification`,
`raster_classification_dialog.py`, icons `raster_classification_*.svg`, Qt resource prefix
`:/plugins/raster_classification/`). A few internal identifiers of the original plugin are kept on purpose:

* the Qt translation context `semiautomaticclassificationplugin` (and the contexts of the generated `ui_*.py`
  files): the French dictionaries (`core/fr_translations.py`, `core/fr_extra.py`) are keyed by the source texts;
* the file formats of the original plugin (`.scp`, `.scpx` training inputs and signature libraries), so that existing
  files still open;
* the `scp_*` attribute names of the configuration (`cfg.scp_dock`, `cfg.scp_training`...) and the matching
  project variables.

Renaming them is possible but would break old translations, files or projects.

## Qt 5 and Qt 6

The code imports Qt only through `qgis.PyQt`, so the same files run on QGIS 3.34+ (Qt 5) and QGIS 4 (Qt 6). Do not
import `PyQt5` or `PyQt6` directly.

## Size of the files

No Python file of the plugin (outside `lib/` and the compiled `ui/resources_rc.py`) is above 500 lines. Big modules were split
by moving whole functions (or groups of methods, as mixin classes) into sibling modules; the original module keeps
exposing every name (explicit re-exports and `__all__`), so `cfg.bst.xxx`, `cfg.scp_dock.xxx`, `cfg.utils.xxx`... still work.
The generated `ui/ui_raster_classification*.py` files are cut in consecutive parts that `setupUi` calls in order: edit
them by hand, a pyuic regeneration would overwrite the split.

## Tests

The checks in `tests/` (translations, satellite detection, multiband band sets) run with the Python of QGIS, from the folder that contains `RasterClassification`:

```
python-qgis-ltr.bat -m unittest discover -s RasterClassification/tests -v
```

## Build the zip

From the repository root:

```bash
python dev/build_zip.py
```

The script compiles every Python file (to catch syntax errors) and writes `releases/RasterClassification-2.1.13.zip`

At every build the script also checks `metadata.txt` the way anbmng.com reads it, and stops if something is missing: `name` (title of the page), `description` (tagline, 50 characters at most), `about` (description of the page: plain text, one block per line, no HTML), `changelog` (one brief line per version, the first one is the version being built: these are the release notes), `icon` (present in the zip), `qgisMinimumVersion`, `tags`, `category`, `experimental` and `deprecated`. Increase `version=` for every zip. It also checks `anbmng_listing.json` (schema 1, French and English: tagline of 50 characters at most, description with an intro and features, FAQ of at least 8 questions, data safety, release notes), the page of the plugin on anbmng.com: update it with every change of behaviour, and its `releaseNotes` with every version.
with the files tracked by git. In QGIS: Plugins > Manage and Install Plugins > Install from ZIP, then restart QGIS.

## Language

English is the default; French is chosen in the *Settings* tab (stored in the QGIS setting
`RasterClassification/ui_language`, `en` or `fr`). The texts written by hand go through `core/language.py:tr()`, the
generated interfaces through the dictionary translator installed by `set_language()`.

## Code kept

Only the code used by the four tabs of the panel is kept: band set, ROI and classification, download, settings. The
other tools of the original plugin (band calculation, clustering, PCA, mosaic, Processing algorithms, ...) and the
unused functions of the bundled Remotior Sensus library were removed.

## Line endings

The sources use CRLF line endings. Keep them when editing, to keep the diffs small.

## Licence

GNU General Public License version 3 or later. Keep the copyright notices of Luca Congedo in the files derived from the
Semi-Automatic Classification Plugin.
