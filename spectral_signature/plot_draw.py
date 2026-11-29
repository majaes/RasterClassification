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


import ast

from qgis.PyQt.QtWidgets import QApplication

try:
    from matplotlib.ticker import MaxNLocator
except Exception as error:
    print(error)
    MaxNLocator = None

cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])


class PlotDrawMixin:

    # Create signature plot
    # noinspection PyTypeChecker
    def signature_plot(self):
        self.y_minimum_value = 10000000000
        self.y_maximum_value = -10000000000
        self.x_minimum_value = 10000000000
        self.x_maximum_value = -10000000000
        if self.first_plot is False:
            x_min, x_max = self.ax.get_xlim()
            y_min, y_max = self.ax.get_ylim()
        else:
            x_min = x_max = y_min = y_max = None
        if self._plot_remove_previous() is False:
            return None
        cfg.spectral_plot_dlg.ui.Sig_Widget.sigCanvas.draw()
        self._plot_set_labels()
        plot_legend, plot_legend_name, wavelengths_list = (
            self._plot_selected_signatures()
        )
        wavelengths_list = self._plot_wavelength_limits(wavelengths_list)
        self._plot_legend_and_ticks(
            plot_legend, plot_legend_name, wavelengths_list
        )
        self._plot_apply_limits(x_min, x_max, y_min, y_max)
        # Draw the plot
        cfg.spectral_plot_dlg.ui.Sig_Widget.sigCanvas.draw()
        if self.check_limits is False:
            self.fit_plot_to_axes()

    # remove filled areas and lines of the previous plot
    def _plot_remove_previous(self):
        try:
            for i in self.filled_plots:
                i.remove()
            self.filled_plots = []
        except Exception as err:
            cfg.log_exception(err)
        try:
            lines = len(self.ax.lines)
        except Exception as err:
            cfg.log_exception(err)
            return False
        if lines > 0:
            # compatibility with matplotlib < 3.7
            try:
                for i in reversed(list(range(0, lines))):
                    self.ax.lines.pop(i)
            except Exception as err:
                cfg.log_exception(err)
                for i in reversed(list(self.ax.lines)):
                    i.remove()
        return True

    # set axes labels
    def _plot_set_labels(self):
        # Set labels
        self.ax.set_xlabel(
            QApplication.translate(
                'semiautomaticclassificationplugin', 'Wavelength'
            )
        )
        self.ax.set_ylabel(
            QApplication.translate(
                'semiautomaticclassificationplugin', 'Values'
            )
        )

    # add plots of the selected signatures
    def _plot_selected_signatures(self):
        # Add plots and legend
        plot_legend = []
        plot_legend_name = []
        wavelengths_list = []
        # clear signature values
        cfg.spectral_plot_dlg.ui.value_textBrowser.clear()
        for signature_id in self.plot_catalog.catalog:
            signature = self.plot_catalog.get_signature(
                signature_id=signature_id
            )
            if signature.selected == 1:
                self._plot_one_signature(
                    signature, plot_legend, plot_legend_name,
                    wavelengths_list
                )
        return plot_legend, plot_legend_name, wavelengths_list

    # plot one signature
    def _plot_one_signature(
            self, signature, plot_legend, plot_legend_name, wavelengths_list
    ):
        name = '%s#%s; %s#%s' % (
            signature.macroclass_id, signature.macroclass_name,
            signature.class_id, signature.class_name
        )
        values = signature.value
        standard_deviations = signature.standard_deviation
        wavelengths = signature.wavelength
        if type(wavelengths) is list:
            wavelengths_list.extend(wavelengths)
        else:
            wavelengths_list.extend(wavelengths.tolist())
        color = signature.color
        pixel_count = signature.pixel_count
        try:
            values = ast.literal_eval(str(values).replace('nan', '0'))
        except Exception as err:
            cfg.log_exception(err)
        try:
            standard_deviations = ast.literal_eval(
                str(standard_deviations).replace('nan', '0')
            )
        except Exception as err:
            cfg.log_exception(err)
        mean_minus, mean_plus, sigma_check = self._plot_value_range(
            values, standard_deviations
        )
        # plot
        plot, = self.ax.plot(wavelengths, values, color)
        if self.sigma_check is True and sigma_check is True:
            # fill plot
            self.filled_plots.append(
                self.ax.fill_between(
                    wavelengths, mean_minus, mean_plus, color=color,
                    alpha=0.2
                )
            )
        # add plot to legend
        plot_legend.append(plot)
        plot_legend_name.append(name[:self.legend_max_chars])
        # signature values
        self.signature_details(
            name, values, standard_deviations, wavelengths, color,
            pixel_count
        )

    # update the value limits with the values of a signature
    def _plot_value_range(self, values, standard_deviations):
        if sum(standard_deviations) != 0:
            mean_plus = [
                v + s for v, s in zip(values, standard_deviations)
            ]
            mean_minus = [
                v - s for v, s in zip(values, standard_deviations)
            ]
            minimum_value = min(mean_minus)
            maximum_value = max(mean_plus)
            sigma_check = True
        else:
            minimum_value = min(values)
            maximum_value = max(values)
            mean_minus = mean_plus = None
            sigma_check = False
        if minimum_value < self.y_minimum_value:
            self.y_minimum_value = minimum_value
        if maximum_value > self.y_maximum_value:
            self.y_maximum_value = maximum_value
        return mean_minus, mean_plus, sigma_check

    # update the wavelength limits and add band lines
    def _plot_wavelength_limits(self, wavelengths_list):
        wavelengths_list = list(set(wavelengths_list))
        if len(wavelengths_list) > 0:
            x_minimum_value = min(wavelengths_list)
            x_maximum_value = max(wavelengths_list)
        else:
            x_minimum_value = self.x_minimum_value
            x_maximum_value = self.x_maximum_value
        if x_minimum_value < self.x_minimum_value:
            self.x_minimum_value = x_minimum_value
        if x_maximum_value > self.x_maximum_value:
            self.x_maximum_value = x_maximum_value
        if cfg.spectral_plot_dlg.ui.band_lines_checkBox.isChecked():
            for wave in wavelengths_list:
                self.ax.axvline(wave, color='black', linestyle='dashed')
        return wavelengths_list

    # place legend and set ticks
    def _plot_legend_and_ticks(
            self, plot_legend, plot_legend_name, wavelengths_list
    ):
        # place legend
        # matplotlib API Changes for 3.1.1
        try:
            self.ax.legend(
                plot_legend, plot_legend_name,
                bbox_to_anchor=(0.1, 0.0, 1.1, 1.0), loc=1, borderaxespad=0.
            ).set_draggable(True)
        except Exception as err:
            cfg.log_exception(err)
            self.ax.legend(
                plot_legend, plot_legend_name,
                bbox_to_anchor=(0.1, 0.0, 1.1, 1.0), loc=1, borderaxespad=0.
            ).draggable()
        self.ax.set_xticks(wavelengths_list)
        if MaxNLocator is not None:
            self.ax.xaxis.set_major_locator(MaxNLocator(7))
            self.ax.yaxis.set_major_locator(MaxNLocator(5))

    # set axes limits
    def _plot_apply_limits(self, x_min, x_max, y_min, y_max):
        try:
            if self.first_plot is True:
                self.first_plot = False
                self.ax.set_xlim(self.x_minimum_value, self.x_maximum_value)
                self.ax.set_ylim(self.y_minimum_value, self.y_maximum_value)
            else:
                self.ax.set_xlim(x_min, x_max)
                self.ax.set_ylim(y_min, y_max)
        except Exception as err:
            cfg.log_exception(err)

    # signature details
    # noinspection PyTypeChecker
    @staticmethod
    def signature_details(
            name, values, standard_deviations, wavelengths, color,
            pixel_count
    ):
        text = (
            '<table border="1" width="100%"><tr><th bgcolor={}>'
            '</th>'.format(color)
        )
        text += (
            '<th style="text-align: left" colspan={}>{}; {}={}</th></tr>'
            '<tr><th>{}</th>'.format(
                len(values), name, QApplication.translate(
                    'semiautomaticclassificationplugin', 'Pixel count'
                ), pixel_count, QApplication.translate(
                    'semiautomaticclassificationplugin', 'Wavelength'
                )
            )
        )
        for w in wavelengths:
            text += '<td width="{}%">{}</td>'.format(
                int(100 / len(wavelengths)), str(w)
            )
        text += '</tr><tr><th>%s</th>' % QApplication.translate(
            'semiautomaticclassificationplugin', 'Values'
        )
        for v in values:
            text += '<td width="{}%">{}</td>'.format(
                int(100 / len(wavelengths)), str(round(v, 5))
            )
        text += '</tr><tr><th>%s</th>' % QApplication.translate(
            'semiautomaticclassificationplugin', 'Standard deviation'
        )
        for s in standard_deviations:
            text += '<td width="{}%">{}</td>'.format(
                int(100 / len(wavelengths)), str(round(s, 5))
            )
        text += '</tr></table><br/>'
        cfg.spectral_plot_dlg.ui.value_textBrowser.append(text)

    # set plot legend max length
    def set_plot_legend_length(self):
        self.legend_max_chars = (
            cfg.spectral_plot_dlg.ui.plot_text_spinBox.value()
        )

    # sigma checkbox
    def sigma_checkbox(self):
        if cfg.spectral_plot_dlg.ui.sigma_checkBox.isChecked():
            self.sigma_check = True
        else:
            self.sigma_check = False
        # Create plot
        self.signature_plot()

    # grid checkbox
    def grid_checkbox(self):
        if cfg.spectral_plot_dlg.ui.grid_checkBox.isChecked():
            self.ax.grid(True)
        else:
            self.ax.grid(False)
        # Create plot
        self.signature_plot()

    # refresh plot
    def refresh_plot(self):
        self.signature_plot()
