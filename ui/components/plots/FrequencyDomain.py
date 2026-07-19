import numpy as np
from PyQt6.QtWidgets import QLabel

from core.RingBuffer import RingBuffer
from ui.components.plots.IPlotView import IPlotView
from ui.components.types.WindowFunction import WindowFunction


class FrequencyDomain(IPlotView):

    def __init__(self, buffer: RingBuffer, sample_rate: float, parent=None):
        super().__init__(buffer, sample_rate, "Frequency domain", "Frequency [Hz]", "Magnitude [dB]", parent)
        self._fft_size = 4096

        self._window = np.hanning(self._fft_size)
        self._freq_axis = np.fft.rfftfreq(self._fft_size, d=1.0 / self._sample_rate)

        self._curve = self._plot_widget.plot(pen='c')

        self._rate_label = QLabel(f"Frequency resolution: {self._sample_rate / self._fft_size:.0f} Hz")
        self._info_row.addWidget(self._rate_label)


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
        try:
            self._fft_size = fft_size
            self._window = np.hanning(self._fft_size)
            self._freq_axis = np.fft.rfftfreq(self._fft_size, d=1.0 / self._sample_rate)
        except Exception:
            self._fft_size = 4096
            self._window = np.hanning(self._fft_size)
            self._freq_axis = np.fft.rfftfreq(self._fft_size, d=1.0 / self._sample_rate)


    def set_window(self, window: WindowFunction):
        window = WindowFunction.determine_window(window)
        self._window = window(self._fft_size)