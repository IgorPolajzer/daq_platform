import numpy as np
from PyQt6.QtWidgets import QLabel

from core.RingBuffer import RingBuffer
from ui.components.plots.IPlotView import IPlotView
from ui.theme import Colors
from data_types.constants import INIT_DISPLAY_SECONDS

class TimeDomain(IPlotView):

    def __init__(self, buffer: RingBuffer, sample_rate: float, parent=None):
        super().__init__(buffer, sample_rate, "Time domain", "Time [s]", "Amplitude", parent)
        self._display_samples = int(INIT_DISPLAY_SECONDS * sample_rate)

        self._plot_widget.setYRange(-1, 1)
        self._curve = self._plot_widget.plot(pen=Colors.ACCENT)

        self._rms_label = QLabel("RMS: --")
        self._peak_label = QLabel("Peak: --")
        self._crest_label = QLabel("Crest factor: --")
        self._rate_label = QLabel(f"Nominal sample rate: {sample_rate:.0f} Hz")

        for label in (self._rms_label, self._peak_label, self._crest_label, self._rate_label):
            label.setObjectName("caption")

        self._info_row.addWidget(self._rms_label)
        self._info_row.addStretch()
        self._info_row.addWidget(self._peak_label)
        self._info_row.addStretch()
        self._info_row.addWidget(self._crest_label)
        self._info_row.addStretch()
        self._info_row.addWidget(self._rate_label)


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

        # Display the signal peak
        peak = np.max(np.abs(signal))
        self._peak_label.setText(f"Peak: {peak:.4f}")

        # Display the crest factor (how "spiky" is the signal).
        crest_factor = peak / rms if rms > 0 else 0
        self._crest_label.setText(f"Crest factor: {crest_factor:.0f}")


    def set_display_seconds(self, seconds: int):
        self._display_samples = int(seconds * self._sample_rate)