import numpy as np
from PyQt6.QtWidgets import QLabel

from core.RingBuffer import RingBuffer
from ui.components.plots.IPlotView import IPlotView
from ui.components.plots.WindowInset import WindowInset
from ui.theme import Colors
from data_types.WindowFunction import WindowFunction


class FrequencyDomain(IPlotView):

    def __init__(self, buffer: RingBuffer, sample_rate: float, parent=None):
        super().__init__(buffer, sample_rate, "Frequency domain (FFT)", "Frequency [Hz]", "Magnitude [dB]", parent)
        self._fft_size = 4096
        self._window_function = WindowFunction.HAMMING

        self._freq_axis = np.fft.rfftfreq(self._fft_size, d=1.0 / self._sample_rate)

        self._curve = self._plot_widget.plot(pen=Colors.ACCENT)

        self._rate_label = QLabel("Frequency resolution: ..")
        self._rate_label.setObjectName("caption")
        self._info_row.addWidget(self._rate_label)
        self._update_rate_label()

        # Window preview.
        self._window_inset = WindowInset(self._plot_widget)
        self._rebuild_window()


    def update_plot(self):
        # Read from the buffer.
        signal = self._buffer.read_latest(self._fft_size)
        signal_length = len(signal)

        if signal_length < self._fft_size or signal_length == 0:
            return

        ## Calculate FFT and display the frequency specter.
        spectrum = np.fft.rfft(signal * self._window) ## FFT for real signal.
        magnitude_db = 20 * np.log10(np.abs(spectrum) + 1e-10) # Sum + 1e-10 to prevent division by zero.

        self._curve.setData(self._freq_axis, magnitude_db)


    def set_fft_size(self, fft_size: int):
        self._fft_size = fft_size
        self._freq_axis = np.fft.rfftfreq(self._fft_size, d=1.0 / self._sample_rate)
        self._rebuild_window()
        self._update_rate_label()


    def _update_rate_label(self):
        resolution = self._sample_rate / self._fft_size
        self._rate_label.setText(f"Frequency resolution: {resolution:.3g} Hz")


    def set_window(self, window: WindowFunction):
        self._window_function = window
        self._rebuild_window()


    def _rebuild_window(self):
        self._window = self._window_function.determine_window()(self._fft_size)
        self._window_inset.set_window(self._window_function)
