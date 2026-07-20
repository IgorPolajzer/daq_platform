import numpy as np
import pyqtgraph as pg
from PyQt6.QtWidgets import QLabel
from scipy.signal import spectrogram

from core.RingBuffer import RingBuffer
from ui.components.plots.IPlotView import IPlotView
from ui.components.plots.WindowInset import WindowInset
from data_types.WindowFunction import WindowFunction
from data_types.constants import INIT_DISPLAY_SECONDS


class Spectrogram(IPlotView):

    def __init__(self, buffer: RingBuffer, sample_rate: float, parent=None):
        super().__init__(buffer, sample_rate, "Spectogram (STFT)", "Time [s]", "Frequency  [Hz]", parent)

        # STFT parameters.
        self.stft_size = int(INIT_DISPLAY_SECONDS * self._sample_rate)
        self._window_function = WindowFunction.HAMMING
        self._window_length = 1024
        self._overlap_percent = 50
        self._window_overlap = self._overlap_samples()
        self._nfft = 1024

        self._image = pg.ImageItem()
        self._plot_widget.addItem(self._image)

        colormap = pg.colormap.get('inferno')
        self._image.setLookupTable(colormap.getLookupTable())

        # Window preview.
        self._window_inset = WindowInset(self._plot_widget)
        self._rebuild_window()

        self._duration_label = QLabel(f"STFT length: {INIT_DISPLAY_SECONDS} s")
        self._duration_label.setObjectName("caption")
        self._info_row.addWidget(self._duration_label)


    def update_plot(self):
        # Read from the buffer.
        signal = self._buffer.read_latest(self.stft_size)
        signal_length = len(signal)

        if signal_length < self._window_length or signal_length == 0:
            return

        ## Calculate the STFT and display the spectrogram.
        # scipy requires nfft >= nperseg, so an nfft below the window length is padded up.
        f, t, Sxx = spectrogram(signal, fs=self._sample_rate, window=self._window,
                                nperseg=self._window_length, noverlap=self._window_overlap,
                                nfft=max(self._nfft, self._window_length))

        Sxx_db = 10 * np.log10(Sxx + 1e-10)

        self._image.setImage(Sxx_db.T, autoLevels=True)
        self._image.setRect((0, 0, t[-1], f[-1]))


    def set_display_seconds(self, seconds: int):
        self.stft_size = int(seconds * self._sample_rate)
        self._duration_label.setText(f"STFT length: {seconds} s")


    def set_window(self, window: WindowFunction):
        self._window_function = window
        self._rebuild_window()


    def set_window_length(self, window_length: int):
        self._window_length = window_length
        self._window_overlap = self._overlap_samples()
        self._rebuild_window()


    def set_nfft(self, nfft: int):
        self._nfft = nfft


    def set_overlap(self, overlap_percent: int):
        self._overlap_percent = overlap_percent
        self._window_overlap = self._overlap_samples()


    def _overlap_samples(self):
        # scipy requires noverlap < nperseg, so 100 % is capped just below a full window.
        return min(self._window_length * self._overlap_percent // 100, self._window_length - 1)


    def _rebuild_window(self):
        self._window = self._window_function.determine_window()(self._window_length)
        self._window_inset.set_window(self._window_function)
