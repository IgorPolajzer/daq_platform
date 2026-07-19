import numpy as np
import pyqtgraph as pg
from PyQt6.QtWidgets import QLabel
from scipy.signal import spectrogram

from core.RingBuffer import RingBuffer
from ui.components.plots.IPlotView import IPlotView


class Spectrogram(IPlotView):

    def __init__(self, buffer: RingBuffer, sample_rate: float, parent=None):
        super().__init__(buffer, sample_rate, "Spectogram (STFT)", "Time [s]", "Frequency  [Hz]", parent)

        # STFT parameters.
        # TODO make parametes safe for input (e.g. window overlap in %)
        self.stft_size = int(5 * self._sample_rate) # 5 seconds
        self._window = 'hamming'
        self._window_length = 1024
        self._window_overlap = 512
        self._nfft = 1024

        self._image = pg.ImageItem()
        self._plot_widget.addItem(self._image)

        colormap = pg.colormap.get('inferno')
        self._image.setLookupTable(colormap.getLookupTable())

        self._duration_label = QLabel(f"STFT length: {self.stft_size} s")
        self._info_row.addWidget(self._duration_label)


    def update_plot(self):
        # Read from the buffer.
        signal = self._buffer.read_latest(self.stft_size)
        signal_length = len(signal)

        if signal_length == 0:
            return

        ## Calculate the STFT and display the spectrogram.
        f, t, Sxx = spectrogram(signal, fs=self._sample_rate, window=self._window,
                                nperseg=self._window_length, noverlap=self._window_overlap, nfft=self._nfft)

        Sxx_db = 10 * np.log10(Sxx + 1e-10)

        self._image.setImage(Sxx_db.T, autoLevels=True)
        self._image.setRect((0, 0, t[-1], f[-1]))
