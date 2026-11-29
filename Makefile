# CONFIGURATION
#PLUGIN_UPLOAD = $(CURDIR)/plugin_upload.py

# Makefile for a PyQGIS plugin

# translation
SOURCES = raster_classification.py ui/ui_raster_classification.py ui/ui_raster_classification_widget.py ui/ui_raster_classification_scatter_plot.py ui/ui_raster_classification_signature_plot.py ui/ui_raster_classification_dock_class.py ui/ui_raster_classification_dock_class_simplified.py __init__.py ui/raster_classification_dialog.py
TRANSLATIONS = i18n/raster_classification_it.ts i18n/raster_classification_es.ts i18n/raster_classification_pt_BR.ts i18n/raster_classification_pt.ts i18n/raster_classification_el_GR.ts i18n/raster_classification_uk_UA.ts i18n/raster_classification_ar.ts i18n/raster_classification_zh_CN.ts i18n/raster_classification_fr.ts i18n/raster_classification_de.ts i18n/raster_classification_ja.ts i18n/raster_classification_pl.ts

# global

PLUGINNAME = RasterClassification

PY_FILES = raster_classification.py ui/raster_classification_dialog.py __init__.py

EXTRAS = raster_classification.png

UI_FILES = ui/ui_raster_classification_scatter_plot.py ui/ui_raster_classification_signature_plot.py ui/ui_raster_classification_dock_class.py ui/ui_raster_classification_dock_class_simplified.py ui/ui_raster_classification.py ui/ui_raster_classification_widget.py

RESOURCE_FILES = ui/resources_rc.py

HELP = help/build/html

default: compile

compile: $(UI_FILES) $(RESOURCE_FILES)

%_rc.py : %.qrc
	rcc -g python $< | sed '0,/PySide6/s//PyQt6/' > $*_rc.py
%.py : %.ui
	pyuic6 $< | sed 's/setTabStopWidth/setTabStopDistance/g' > $@

%.qm : %.ts
	lrelease $<

# The deploy  target only works on unix like operating system where
# the Python plugin directory is located at:
# $HOME/.qgis3/python/plugins
deploy: compile transcompile
	mkdir -p $(HOME)/.local/share/QGIS/QGIS3/profiles/default/python/plugins/$(PLUGINNAME)
	cp -vf $(PY_FILES) $(HOME)/.local/share/QGIS/QGIS3/profiles/default/python/plugins/$(PLUGINNAME)
	cp -vf $(UI_FILES) $(HOME)/.local/share/QGIS/QGIS3/profiles/default/python/plugins/$(PLUGINNAME)
	cp -vf $(RESOURCE_FILES) $(HOME)/.local/share/QGIS/QGIS3/profiles/default/python/plugins/$(PLUGINNAME)
	cp -vf $(EXTRAS) $(HOME)/.local/share/QGIS/QGIS3/profiles/default/python/plugins/$(PLUGINNAME)
	cp -vfr i18n $(HOME)/.local/share/QGIS/QGIS3/profiles/default/python/plugins/$(PLUGINNAME)
#	cp -vfr $(HELP) $(HOME)/.local/share/QGIS/QGIS3/profiles/default/python/plugins/$(PLUGINNAME)/help
	cp -vfr core $(HOME)/.local/share/QGIS/QGIS3/profiles/default/python/plugins/$(PLUGINNAME)
	cp -vfr interface $(HOME)/.local/share/QGIS/QGIS3/profiles/default/python/plugins/$(PLUGINNAME)
	cp -vfr spectral_signature $(HOME)/.local/share/QGIS/QGIS3/profiles/default/python/plugins/$(PLUGINNAME)
	cp -vfr ui $(HOME)/.local/share/QGIS/QGIS3/profiles/default/python/plugins/$(PLUGINNAME)
	cp -vf metadata.txt $(HOME)/.local/share/QGIS/QGIS3/profiles/default/python/plugins/$(PLUGINNAME)

# The dclean target removes compiled python files from plugin directory
# also delets any .svn entry
dclean:
	find $(HOME)/.local/share/QGIS/QGIS3/profiles/default/python/plugins/$(PLUGINNAME) -iname "*.pyc" -delete
	find $(HOME)/.local/share/QGIS/QGIS3/profiles/default/python/plugins/$(PLUGINNAME) -iname "__pycache__" -delete
	find $(HOME)/.local/share/QGIS/QGIS3/profiles/default/python/plugins/$(PLUGINNAME) -iname "*.directory" -delete
	find $(HOME)/.local/share/QGIS/QGIS3/profiles/default/python/plugins/$(PLUGINNAME) -iname "*.zip" -delete
	find $(HOME)/.local/share/QGIS/QGIS3/profiles/default/python/plugins/$(PLUGINNAME) -iname "rc_remotior_sensus" -exec rm -rv {} +
	find $(HOME)/.local/share/QGIS/QGIS3/profiles/default/python/plugins/$(PLUGINNAME) -iname ".svn" -prune -exec rm -Rf {} \;

# The derase deletes deployed plugin
derase:
	rm -Rf $(HOME)/.local/share/QGIS/QGIS3/profiles/default/python/plugins/$(PLUGINNAME)

# The zip target deploys the plugin and creates a zip file with the deployed
# content. You can then upload the zip file on http://plugins.qgis.org
zip: deploy dclean
	rm -f $(PLUGINNAME).zip
	cd $(HOME)/.qgis3/python/plugins; zip -9r $(CURDIR)/$(PLUGINNAME).zip $(PLUGINNAME)

# Create a zip package of the plugin named $(PLUGINNAME).zip.
# This requires use of git (your plugin development directory must be a
# git repository).
# To use, pass a valid commit or tag as follows:
#   make package VERSION=Version_0.3.2
package: compile
		rm -f $(PLUGINNAME).zip
		git archive --prefix=$(PLUGINNAME)/ -o $(PLUGINNAME).zip $(VERSION)
		echo "Created package: $(PLUGINNAME).zip"

upload: zip
	$(PLUGIN_UPLOAD) $(PLUGINNAME).zip

# transup
# update .ts translation files
transup:
	#lupdate Makefile
	lupdate -noobsolete *.py core/*.py interface/*.py spectral_signature/*.py ui/*.ui -ts i18n/raster_classification.ts
	cp -vf $(HOME)/.local/share/QGIS/QGIS3/profiles/default/python/plugins/$(PLUGINNAME)/i18n/raster_classification.ts $(HOME)/.local/share/QGIS/QGIS3/profiles/default/python/plugins/$(PLUGINNAME)/i18n/models
	lupdate -noobsolete *.py core/*.py interface/*.py spectral_signature/*.py ui/*.ui -ts i18n/raster_classification_pl.ts -ts $(TRANSLATIONS)


# transcompile
# compile translation files into .qm binary format
transcompile: $(TRANSLATIONS:.ts=.qm)

# transclean
# deletes all .qm files
transclean:
	rm -f i18n/*.qm

clean:
	rm $(UI_FILES) $(RESOURCE_FILES)

# build documentation with sphinx
doc:
	cd help; make html
