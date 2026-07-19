import numpy as np
import pyqtgraph as pg
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget

from core.RingBuffer import RingBuffer
from ui.constants import DISPLAY_SECONDS

class TimeDomain(QWidget):

    def __init__(self, buffer: RingBuffer, sample_rate: float, parent=None):
        super().__init__(parent)
        self._buffer = buffer
        self._sample_rate = sample_rate
        self._display_samples = int(DISPLAY_SECONDS * sample_rate)

        self._plot_widget = pg.PlotWidget()
        self._plot_widget.setLabel('top', "Time domain")
        self._plot_widget.setLabel('bottom', "Time [s]")
        self._plot_widget.setLabel('left', "Amplitude")
        self._plot_widget.setYRange(-1, 1)
        self._plot_widget.setMouseEnabled(x=False, y=False)

        self._curve = self._plot_widget.plot(pen='c')

        self._rms_label = QLabel("RMS: --")
        self._rate_label = QLabel(f"Sampling frequency: {sample_rate:.0f} Hz")

        info_row = QHBoxLayout()
        info_row.addWidget(self._rms_label)
        info_row.addStretch()
        info_row.addWidget(self._rate_label)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._plot_widget)
        layout.addLayout(info_row)


    def update_plot(self):
        # Read from the buffer.
        signal = self._buffer.read_latest(self._display_samples)
        signal_length = len(signal)

        if signal_length == 0:
            return

        # Display the time domain (space out the samples on the time domain base on the sampling frequency).
        time_axis = np.arange(signal_length) / self._sample_rate
        self._curve.setData(time_axis, signal)

        # Display RMS.
        rms = np.sqrt(np.mean(signal ** 2))
        self._rms_label.setText(f"RMS: {rms:.4f}")

