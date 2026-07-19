import numpy as np
import pyqtgraph as pg
from PyQt6.QtWidgets import QWidget, QLabel, QHBoxLayout, QVBoxLayout

from core.RingBuffer import RingBuffer


class FrequencyDomain(QWidget):

    def __init__(self, buffer: RingBuffer, sample_rate: float, parent=None):
        super().__init__(parent)
        self._buffer = buffer
        self._sample_rate = sample_rate
        self.fft_size = 4096

        self._window = np.hanning(self.fft_size)
        self._freq_axis = np.fft.rfftfreq(self.fft_size, d=1.0 / self._sample_rate)

        self._plot_widget = pg.PlotWidget()
        self._plot_widget.setLabel('top', "Frequency domain")
        self._plot_widget.setLabel('bottom', "Frequency [Hz]")
        self._plot_widget.setLabel('left', "Magnitude [dB]")
        self._plot_widget.setMouseEnabled(x=False, y=False)

        self._curve = self._plot_widget.plot(pen='c')

        self._rate_label = QLabel(f"Frequency resolution: {self._sample_rate / self.fft_size:.0f} Hz")

        info_row = QHBoxLayout()
        info_row.addWidget(self._rate_label)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._plot_widget)
        layout.addLayout(info_row)


    def update_plot(self):
        # Read from the buffer.
        signal = self._buffer.read_latest(self.fft_size)
        signal_length = len(signal)

        if signal_length == 0:
            return

        ## Calculate FFT and display the frequency specter.
        spectrum = np.fft.rfft(signal * self._window) ## FFT for real signal.
        magnitude_db = 20 * np.log10(np.abs(spectrum) + 1e-10) # Sum + 1e-10 to prevent division by zero.

        self._curve.setData(self._freq_axis, magnitude_db)


