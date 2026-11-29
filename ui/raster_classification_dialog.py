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


from qgis.PyQt.QtCore import (
    Qt, QFileInfo, QSettings, QCoreApplication, QTranslator
)
from qgis.PyQt.QtWidgets import (
    QDialog, QDockWidget, QTabWidget, QWidget, QVBoxLayout, QPushButton, QSpacerItem, QSizePolicy, QFrame, QScrollArea
)
# noinspection PyUnresolvedReferences
from qgis.core import QgsApplication
from ..core import dock_progress, theme
from .collapsible import CollapsibleBox
from .raster_classification_dialog_layouts import DockLayoutsMixin
from ..core.language import tr, use_qm_files

from .ui_raster_classification import (
    Ui_RasterClassification
)
from .ui_raster_classification_dock_class_simplified import (
    Ui_DockClassSimplified)
from .ui_raster_classification_signature_plot import (
    Ui_SpectralSignaturePlot
)
from .ui_raster_classification_widget import Ui_SCP_Widget

__all__ = (
    'RasterClassificationDialog', 'SpectralSignatureDialog',
    'DockClassSimplifiedDialog', 'WidgetDialog'
)

try:
    cfg = __import__(
        str(__name__).split('.')[0] + '.core.config', fromlist=['']
    )
except Exception as error:
    cfg.log_exception(error)


# create the dialog
class RasterClassificationDialog(QDialog):
    # noinspection PyArgumentList
    def __init__(self):
        QDialog.__init__(self)
        try:
            self.setWindowFlags(Qt.WindowType.Window)
        except Exception as err:
            cfg.log_exception(err)
            return
        # initialize plugin directory
        self.plugin_dir = QFileInfo(
            QgsApplication.qgisUserDatabaseFilePath()
        ).path() + '/python/plugins/RasterClassification'
        # locale name
        self.locale_name = QSettings().value('locale/userLocale')[0:2]
        # path to locale
        locale_path = ''
        if QFileInfo(self.plugin_dir).exists():
            locale_path = ('%s/i18n/raster_classification_%s.qm'
                           % (self.plugin_dir, self.locale_name))
        if QFileInfo(locale_path).exists() and use_qm_files():
            self.translator = QTranslator()
            self.translator.load(locale_path)
            QCoreApplication.installTranslator(self.translator)
        # Set up the user interface from Designer.
        self.ui = Ui_RasterClassification()
        self.ui.setupUi(self)

    def shape_clip_combo(self, shape):
        self.ui.shapefile_comboBox.addItem(shape)

    def vector_to_raster_combo(self, vector):
        self.ui.vector_name_combo.addItem(vector)









    def raster_extent_combo(self, layer):
        self.ui.raster_extent_combo.addItem(layer)

    def raster_extent_combo_2(self, layer):
        self.ui.raster_extent_combo_2.addItem(layer)







    def reference_field_combo(self, field):
        self.ui.field_comboBox.addItem(field)


    def vector_edit_raster_combo(self, vector):
        self.ui.vector_name_combo_2.addItem(vector)



    def vector_zonal_raster_combo(self, vector):
        self.ui.reference_name_combo_3.addItem(vector)

    def zonal_reference_field_combo(self, field):
        self.ui.class_field_comboBox_4.addItem(field)

    def reference_field_combo2(self, field):
        self.ui.field_comboBox_2.addItem(field)




# create the dialog
class DockClassSimplifiedDialog(DockLayoutsMixin, QDockWidget):
    # noinspection PyArgumentList,PyUnusedLocal
    def __init__(self, parent, iface):
        QDockWidget.__init__(self)
        # initialize plugin directory
        try:
            self.plugin_dir = QFileInfo(
                QgsApplication.qgisUserDatabaseFilePath()
            ).path() + '/python/plugins/RasterClassification'
        except Exception as err:
            cfg.log_exception(err)
            return
        # locale name
        self.locale_name = QSettings().value('locale/userLocale')[0:2]
        # path to locale
        locale_path = ''
        if QFileInfo(self.plugin_dir).exists():
            locale_path = ('%s/i18n/raster_classification_%s.qm'
                           % (self.plugin_dir, self.locale_name))
        if QFileInfo(locale_path).exists() and use_qm_files():
            self.translator = QTranslator()
            self.translator.load(locale_path)
            QCoreApplication.installTranslator(self.translator)
        self.ui = Ui_DockClassSimplified()
        self.ui.setupUi(self)
        self._build_tabs()

    def apply_theme(self):
        """ Modern style of the buttons of the panel. """
        theme.apply(self)

    def retranslate_custom(self):
        """ Texts written by hand, in the language of the plugin (called at
        the creation and each time the language changes). """
        ui = self.ui
        try:
            # title of the window of the panel
            self.setWindowTitle('Raster Classification')
            tabs = ui.bandset_roi_tabs
            names = ('Color composition', 'SV Classification',
                     'Download products', 'Settings')
            for index in range(min(tabs.count(), len(names))):
                tabs.setTabText(index, tr(names[index]))
            tabs.tabBar().setToolTip('')
            ui.label_composition.setText(tr('Composition'))
            button = getattr(ui, 'export_composition_button', None)
            if button is not None:
                button.setText(tr('Export'))
                button.setToolTip(tr(
                    '3 bands: the displayed composition with the export '
                    'window of QGIS. All bands: the whole band set with the '
                    'original values'))
                menu = getattr(ui, 'export_menu', None)
                if menu is not None:
                    for action, label in zip(
                            menu.actions(),
                            ('Export 3 bands', 'Export all bands')):
                        action.setText(tr(label))
            ui.label_150.setText(tr('Satellite'))
            ui.box_file.setTitle(tr('Training file'))
            ui.box_class.setTitle(tr('Class'))
            ui.box_roi.setTitle(tr('ROI'))
            ui.box_processing.setTitle(tr('Processing'))
            ui.box_bandset.setTitle(tr('Band set'))
            ui.box_satellite.setTitle(tr('Satellite and composition'))
            ui.box_list.setTitle(tr('Classes and ROIs'))
            ui.pointerButton.setText(tr('Circle'))
            ui.button_Save_ROI.setText(tr('Create'))
            ui.delete_class_Button.setText(tr('Delete Class'))
            ui.delete_class_Button.setToolTip(
                tr('Delete the selected class with all its ROIs'))
            ui.previewButton.setToolTip(tr(
                'Preview: click to switch on, then click on the map; '
                'click again to switch off'))
            ui.pointerButton.setToolTip(tr(
                'Circle ROI: left click = center, move, right click = '
                'radius (adds the circle to the class)'))
            ui.polygonROI_Button.setToolTip(tr(
                'Polygon ROI: left click = vertex, right click = close '
                '(adds the polygon to the class)'))
            ui.button_Save_ROI.setToolTip(tr(
                'Create the class (number and name) that receives the '
                'ROIs'))
            wrapped = getattr(ui, 'download_wrapped', None)
            if wrapped:
                from . import download_layout
                download_layout.wrap_texts(wrapped)
            boxes = getattr(ui, 'download_boxes', None)
            if boxes:
                for box, text in zip(boxes, ('Search parameters',
                                             'Product list', 'Download')):
                    box.setTitle(tr(text))
            page = getattr(ui, 'settings_page', None)
            if page is not None:
                page.retranslate()
        except Exception as err:
            cfg.log_exception(err)

    @staticmethod
    def _scroll_page(widget):
        """ The pages of the panel are all in a scroll area, so that they
        have the same look (and the panel can be small). """
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setWidget(widget)
        return scroll

    def _build_tabs(self):
        """ Two tabs: the band set (color composition) and the
        classification workflow (ROI & signatures, then classification). """
        try:
            ui = self.ui
            grid = self._tabs_detach_frames(ui)
            classification_page = self._tabs_classification_page(ui)
            self._tabs_add_tabs(ui, grid, classification_page)
            self._tabs_hide_header(ui)
            self._tabs_roi_buttons(ui)
            self._rebuild_roi_layout()
            self.retranslate_custom()
            self.apply_theme()
            self._tabs_tooltips(ui)
            self._tabs_processing_grid(ui)
        except Exception as err:
            cfg.log_exception(err)

    def _tabs_detach_frames(self, ui):
        self._rebuild_bandset_layout()
        grid = ui.gridLayout_14
        for frame in (ui.frame_bandset, ui.frame_2, ui.frame_3):
            grid.removeWidget(frame)
        # the first tab name replaces the dark title of the band set
        ui.label_59.setVisible(False)
        return grid

    @staticmethod
    def _tabs_classification_page(ui):
        # ROI & signatures and classification belong to the same
        # processing: they share one tab, one above the other
        classification_page = QWidget(ui.dockWidgetContents)
        page_layout = QVBoxLayout(classification_page)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.addWidget(ui.frame_2, 1)
        box_processing = CollapsibleBox('Processing',
                                        classification_page,
                                        collapsible=False)
        ui.box_processing = box_processing
        layout_processing = QVBoxLayout(box_processing.body)
        layout_processing.addWidget(ui.frame_3)
        ui.frame_3.setFrameShape(QFrame.Shape.NoFrame)
        ui.label_60.setVisible(False)
        page_layout.addWidget(box_processing, 0)
        return classification_page

    def _tabs_add_tabs(self, ui, grid, classification_page):
        tabs = QTabWidget(ui.dockWidgetContents)
        tabs.setObjectName('bandset_roi_tabs')
        tabs.addTab(self._scroll_page(ui.frame_bandset),
                    'Color composition')
        tabs.addTab(self._scroll_page(classification_page),
                    'SV Classification')
        grid.addWidget(tabs, 2, 0, 1, 1)
        grid.setRowStretch(2, 1)
        ui.bandset_roi_tabs = tabs
        # the tabs share the width of the panel
        tabs.setUsesScrollButtons(False)
        tabs.tabBar().setExpanding(True)
        tabs.tabBar().setElideMode(Qt.TextElideMode.ElideRight)

    @staticmethod
    def _tabs_hide_header(ui):
        # the RGB= list is replaced by the predefined compositions; it
        # stays in the panel (hidden) because the plugin still uses it
        ui.label_61.setVisible(False)
        # simpler panel: no header (icon, version, manual), no title of
        # the ROI frame, no Image conversion and Download buttons (the
        # download is the third tab)
        for widget in (ui.scp_pushButton, ui.plugin_version_label2,
                       ui.userguide_toolButton_2, ui.label_48,
                       ui.image_conversion_toolButton_3,
                       ui.download_images_toolButton_2):
            widget.setVisible(False)
        # the Pointer button draws circles
        ui.pointerButton.setText('Circle')
        # the button that creates the class is called Create
        ui.button_Save_ROI.setText('Create')

    @staticmethod
    def _tabs_roi_buttons(ui):
        # Delete Class takes the place of Spectral plot, which moves
        # under Polygon and Circle
        grid = ui.gridLayout_4
        grid.removeWidget(ui.signature_spectral_plot_toolButton)
        spacer = grid.itemAtPosition(4, 0)
        if spacer is not None and spacer.spacerItem() is not None:
            grid.removeItem(spacer)
        delete_class = QPushButton('Delete Class', ui.frame_2)
        delete_class.setStyleSheet(
            ui.delete_Signature_Button.styleSheet())
        delete_class.setIcon(ui.delete_Signature_Button.icon())
        delete_class.setIconSize(ui.delete_Signature_Button.iconSize())
        delete_class.setToolTip(
            'Delete the selected class with all its ROIs')
        grid.addWidget(delete_class, 2, 1, 1, 1)
        ui.delete_class_Button = delete_class
        grid.addWidget(ui.signature_spectral_plot_toolButton, 4, 0, 1, 1)
        grid.addItem(QSpacerItem(
            20, 40, QSizePolicy.Policy.Minimum,
            QSizePolicy.Policy.Expanding), 5, 0, 1, 1)

    @staticmethod
    def _tabs_tooltips(ui):
        # the Preview button switches the preview on and off
        ui.previewButton.setCheckable(True)
        ui.previewButton.setToolTip(
            'Preview: click to switch on, then click on the map; '
            'click again to switch off')
        ui.pointerButton.setToolTip(
            'Circle ROI: left click = center, move, right click = '
            'radius (adds the circle to the class)')
        ui.polygonROI_Button.setToolTip(
            'Polygon ROI: left click = vertex, right click = close '
            '(adds the polygon to the class)')
        ui.button_Save_ROI.setToolTip(
            'Create the class (number and name) that receives the ROIs')
        ui.rgb_combo.setVisible(False)

    @staticmethod
    def _tabs_processing_grid(ui):
        # progress bars under the Wavelength menu and the Algorithm row
        ui.bandset_progress = dock_progress.create_bar(ui.frame_bandset)
        ui.bandset_root_layout.addWidget(ui.bandset_progress)
        ui.classification_progress = dock_progress.create_bar(
            ui.frame_3
        )
        grid_processing = ui.gridLayout_6
        for widget in (ui.label_46, ui.alg_combo, ui.previewButton,
                       ui.button_classification):
            grid_processing.removeWidget(widget)
        grid_processing.addWidget(ui.label_46, 1, 0)
        grid_processing.addWidget(ui.alg_combo, 1, 1, 1, 3)
        grid_processing.addWidget(ui.previewButton, 2, 0, 1, 2)
        grid_processing.addWidget(ui.button_classification, 2, 2, 1, 2)
        grid_processing.addWidget(ui.classification_progress, 3, 0, 1, 4)




# noinspection PyMissingConstructor
class SpectralSignatureDialog(QDialog):
    # noinspection PyArgumentList
    def __init__(self):
        QDockWidget.__init__(self)
        self.setWindowFlags(Qt.WindowType.Window)
        # initialize plugin directory
        self.plugin_dir = QFileInfo(
            QgsApplication.qgisUserDatabaseFilePath()
        ).path() + '/python/plugins/RasterClassification'
        # locale name
        self.locale_name = QSettings().value('locale/userLocale')[0:2]
        # path to locale
        locale_path = ''
        if QFileInfo(self.plugin_dir).exists():
            locale_path = ('%s/i18n/raster_classification_%s.qm'
                           % (self.plugin_dir, self.locale_name))
        if QFileInfo(locale_path).exists() and use_qm_files():
            self.translator = QTranslator()
            self.translator.load(locale_path)
            QCoreApplication.installTranslator(self.translator)
        self.ui = Ui_SpectralSignaturePlot()
        self.ui.setupUi(self)


# noinspection PyMissingConstructor
class WidgetDialog(QDialog):
    def __init__(self):
        QDockWidget.__init__(self)
        try:
            self.setWindowFlags(Qt.WindowType.Window)
        except Exception as err:
            cfg.log_exception(err)
        self.ui = Ui_SCP_Widget()
        self.ui.setupUi(self)
