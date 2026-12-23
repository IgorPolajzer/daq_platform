from datetime import datetime, time

import numpy as np
from PyQt6.QtCore import QTimer, pyqtSignal, Qt
from PyQt6.QtWidgets import QMainWindow, QWidget, QGridLayout, QFileDialog

from core.RingBuffer import RingBuffer
from core.Timestamps import NS_PER_SECOND
from data_types.ExportTime import ExportTime
from data_types.SourceStatus import SourceStatus
from sources.IDataSource import IDataSource
from ui.components.controls.ControlPanel import ControlPanel
from ui.components.plots.FrequencyDomain import FrequencyDomain
from ui.components.plots.Spectrogram import Spectrogram
from ui.components.plots.TimeDomain import TimeDomain

# ~30 FPS.
UPDATE_INTERVAL_MS = 33

# Sample rate calculation frequency.
SAMPLE_RATE_CALC_MS = 1000

class MainWindow(QMainWindow):
    back_requested = pyqtSignal()
    updated_metrics = pyqtSignal(int, int, int)

    def __init__(self, source: IDataSource, buffer: RingBuffer):
        super().__init__()
        self._source = source
        self._buffer = buffer
        self.total_written_before = self._buffer.total_written

        self.setWindowTitle("DAQ Platform")
        self.resize(1000, 500)

        # Init the plots.
        time_domain = TimeDomain(buffer, source.sample_rate)
        frequency_domain = FrequencyDomain(buffer, source.sample_rate)
        spectrogram = Spectrogram(buffer, source.sample_rate)
        control_panel = ControlPanel(buffer, parent=self, absolute_time_available=source.has_absolute_time)

        # Connect the control panel.
        control_panel.time_domain_changed.connect(time_domain.set_display_seconds)
        control_panel.time_domain_y_range_changed.connect(time_domain.set_y_range)
        control_panel.fft_size_changed.connect(frequency_domain.set_fft_size)
        control_panel.fft_window_changed.connect(frequency_domain.set_window)
        control_panel.stft_window_changed.connect(spectrogram.set_window)
        control_panel.stft_time_domain_changed.connect(spectrogram.set_display_seconds)
        control_panel.stft_window_length_changed.connect(spectrogram.set_window_length)
        control_panel.stft_nfft_changed.connect(spectrogram.set_nfft)
        control_panel.stft_overlap_changed.connect(spectrogram.set_overlap)
        control_panel.export_csv_clicked.connect(self.export_csv)

        # Back to the start screen.
        toolbar = self.addToolBar("Navigation")
        toolbar.addAction("Back", self._on_back_clicked)

        # Main widget.
        central = QWidget()
        central.setObjectName("screen")
        central.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        # Grid widget.
        layout = QGridLayout(central)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)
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

        # Sample rate QTimer
        self._sample_rate_timer = QTimer(self)
        self._sample_rate_timer.timeout.connect(self._update_metrics)
        self._sample_rate_timer.start(SAMPLE_RATE_CALC_MS)


    def _on_back_clicked(self):
        self.back_requested.emit()
        self.close()


    def closeEvent(self, event):
        self._timer.stop()
        self._source.close()
        super().closeEvent(event)


    def export_csv(self, time_mode: ExportTime):
        self._timer.stop()
        self._source.stop()

        data, timestamps = self._buffer.read_latest_with_time(self._buffer.total_written)

        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        path, _ = QFileDialog.getSaveFileName(
            self,
            "Export CSV",
            f"export_{timestamp}.csv",
            "CSV Files (*.csv)"
        )

        if path != "" and len(data) > 0:
            values = np.char.mod("%.7g", data)

            if time_mode is ExportTime.ABSOLUTE:
                time_column = np.datetime_as_string(timestamps.astype("datetime64[ns]"), unit="us", timezone="UTC")
                header = "time_utc,amplitude"
            else:
                # Seconds from the first sample. Gaps (e.g. a reconnect) show as jumps.
                time_column = np.char.mod("%.6f", (timestamps - timestamps[0]) / NS_PER_SECOND)
                header = "time_s,amplitude"

            np.savetxt(path, np.column_stack((time_column, values)), fmt="%s",
                       delimiter=",", header=header, comments="")


        self._source.start(self._buffer.write)
        self._timer.start(UPDATE_INTERVAL_MS)

    def _update_metrics(self):
        # Measured sampling rate.
        total_written_now = self._buffer.total_written
        elapsed_seconds = SAMPLE_RATE_CALC_MS / 1000  # Conversion to seconds.
        actual_rate = (total_written_now - self.total_written_before) / elapsed_seconds
        self.total_written_before = total_written_now

        # Buffer fill level.
        buffer_capacity = self._buffer.capacity
        fill_percent = (min(total_written_now, buffer_capacity) / buffer_capacity) * 100

        # Overflow count.
        overflow_count = self._source.input_overflow

        self.updated_metrics.emit(int(actual_rate), int(fill_percent), int(overflow_count))

        # Connection state.
        if self._source.error:
            self.statusBar().showMessage(f"Stopped: {self._source.error}")
        elif self._source.status != SourceStatus.CONNECTED:
            self.statusBar().showMessage(f"{self._source.status.value}...")
        else:
            self.statusBar().clearMessage()

