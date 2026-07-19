import numpy as np
import pyqtgraph as pg
from PyQt6.QtWidgets import QWidget, QLabel, QHBoxLayout, QVBoxLayout
from scipy.signal import spectrogram

from core.RingBuffer import RingBuffer


class Spectrogram(QWidget):

    def __init__(self, buffer: RingBuffer, sample_rate: float, parent=None):
        super().__init__(parent)
        self._buffer = buffer
        self._sample_rate = sample_rate

        # STFT parameters.
        # TODO make parametes safe for input (e.g. window overlap in %)
        self.stft_size = int(5 * self._sample_rate) # 5 seconds
        self._window = 'hamming'
        self._window_length = 1024
        self._window_overlap = 512
        self._nfft = 1024

        self._plot_widget = pg.PlotWidget()
        self._plot_widget.setLabel('top', "Spectogram (STFT)")
        self._plot_widget.setLabel('bottom', "Time [s]")
        self._plot_widget.setLabel('left', "Frequency  [Hz]")
        self._plot_widget.setMouseEnabled(x=False, y=False)

        self._image = pg.ImageItem()
        self._plot_widget.addItem(self._image)

        colormap = pg.colormap.get('inferno')
        self._image.setLookupTable(colormap.getLookupTable())

        self._duration_label = QLabel(f"STFT length: {self.stft_size} s")

        info_row = QHBoxLayout()
        info_row.addWidget(self._duration_label)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._plot_widget)
        layout.addLayout(info_row)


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
