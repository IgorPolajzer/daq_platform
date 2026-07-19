from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QMainWindow, QVBoxLayout, QWidget, QGridLayout

from core.RingBuffer import RingBuffer
from sources.IDataSource import IDataSource
from ui.components.FrequencyDomain import FrequencyDomain
from ui.components.Spectrogram import Spectrogram
from ui.components.TimeDomain import TimeDomain

# ~30 FPS.
UPDATE_INTERVAL_MS = 33

class MainWindow(QMainWindow):

    def __init__(self, source: IDataSource, buffer: RingBuffer):
        super().__init__()
        self._source = source

        # Styles
        self.setStyleSheet("IPlotView { border: 1px solid #555; }")

        self.setWindowTitle("DAQ Platform")
        self.resize(1000, 500)

        self._time_domain = TimeDomain(buffer, source.sample_rate)
        self._frequency_domain = FrequencyDomain(buffer, source.sample_rate)
        self._spectrogram = Spectrogram(buffer, source.sample_rate)

        central = QWidget()
        layout = QGridLayout(central)

        layout.addWidget(self._time_domain, 0, 0)
        layout.addWidget(self._frequency_domain, 0, 1)
        layout.addWidget(self._spectrogram, 1, 0)
        # layout.addWidget(self._controls, 1, 1)  # bottom right

        self.setCentralWidget(central)

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._time_domain.update_plot)
        self._timer.timeout.connect(self._frequency_domain.update_plot)
        self._timer.timeout.connect(self._spectrogram.update_plot)
        self._timer.start(UPDATE_INTERVAL_MS)


    def closeEvent(self, event):
        self._timer.stop()
        self._source.stop()
        super().closeEvent(event)
