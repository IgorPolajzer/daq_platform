from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QMainWindow, QWidget, QGridLayout

from core.RingBuffer import RingBuffer
from sources.IDataSource import IDataSource
from ui.components.controls.ControlPanel import ControlPanel
from ui.components.plots.FrequencyDomain import FrequencyDomain
from ui.components.plots.Spectrogram import Spectrogram
from ui.components.plots.TimeDomain import TimeDomain

# ~30 FPS.
UPDATE_INTERVAL_MS = 33

class MainWindow(QMainWindow):

    def __init__(self, source: IDataSource, buffer: RingBuffer):
        super().__init__()
        self._source = source

        # Styles
        self.setStyleSheet("IPlotView { border: 2.5px solid #555; }")

        self.setWindowTitle("DAQ Platform")
        self.resize(1000, 500)

        # Init the plots.
        time_domain = TimeDomain(buffer, source.sample_rate)
        frequency_domain = FrequencyDomain(buffer, source.sample_rate)
        spectrogram = Spectrogram(buffer, source.sample_rate)
        control_panel = ControlPanel()

        # Connect the control panel.
        control_panel.time_domain_changed.connect(time_domain.set_display_seconds)
        control_panel.fft_size_changed.connect(frequency_domain.set_fft_size)
        control_panel.fft_window_changed.connect(frequency_domain.set_window)
        control_panel.stft_window_changed.connect(spectrogram.set_window)
        control_panel.stft_time_domain_changed.connect(spectrogram.set_display_seconds)
        control_panel.stft_window_length_changed.connect(spectrogram.set_window_length)
        control_panel.stft_nfft_changed.connect(spectrogram.set_nfft)
        control_panel.stft_overlap_changed.connect(spectrogram.set_overlap)

        # Main widget.
        central = QWidget()

        # Grid widget.
        layout = QGridLayout(central)
        layout.addWidget(time_domain, 0, 0)
        layout.addWidget(frequency_domain, 0, 1)
        layout.addWidget(spectrogram, 1, 0)
        layout.addWidget(control_panel, 1, 1)  # bottom right

        self.setCentralWidget(central)

        # Connect the plots to a QTimer (enable refresh rate).
        self._timer = QTimer(self)
        self._timer.timeout.connect(time_domain.update_plot)
        self._timer.timeout.connect(frequency_domain.update_plot)
        self._timer.timeout.connect(spectrogram.update_plot)
        self._timer.start(UPDATE_INTERVAL_MS)


    def closeEvent(self, event):
        self._timer.stop()
        self._source.stop()
        super().closeEvent(event)
