from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QComboBox, QFormLayout, QHBoxLayout, QLabel, QProgressBar, QPushButton, QSlider, QTabWidget, QVBoxLayout,
    QWidget, )

from data_types.ExportTime import ExportTime
from data_types.WindowFunction import WindowFunction
from data_types.constants import INIT_DISPLAY_SECONDS, BUFFER_SECONDS
from ui.components.controls.constants import FFT_SIZES
from ui.theme import Colors


class ControlPanel(QWidget):
    time_domain_changed = pyqtSignal(int)
    time_domain_y_range_changed = pyqtSignal(int)
    fft_size_changed = pyqtSignal(int)
    fft_window_changed = pyqtSignal(WindowFunction)
    stft_window_changed = pyqtSignal(WindowFunction)
    stft_time_domain_changed = pyqtSignal(int)
    stft_window_length_changed = pyqtSignal(int)
    stft_nfft_changed = pyqtSignal(int)
    stft_overlap_changed = pyqtSignal(int)
    export_csv_clicked = pyqtSignal(ExportTime)

    def __init__(self, buffer, parent: "MainWindow", absolute_time_available: bool = True):
        super().__init__(parent)
        self.setObjectName("panel")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self._buffer = buffer
        self._absolute_time_available = absolute_time_available

        # Tabs.
        tabs = QTabWidget()
        tabs.addTab(self._build_time_domain_tab(), "Time domain")
        tabs.addTab(self._build_fft_tab(), "FFT")
        tabs.addTab(self._build_stft_tab(), "STFT")
        tabs.addTab(self._build_export_tab(), "Export")
        tabs.addTab(self._build_metrics_tab(), "Metrics")

        parent.updated_metrics.connect(self.update_metrics)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.addWidget(tabs)


    def _build_time_domain_tab(self):
        tab = QWidget()
        layout = QFormLayout(tab)

        # Time domain setting.
        self._time_domain_slider = QSlider(Qt.Orientation.Horizontal)
        self._time_domain_slider.setRange(1, BUFFER_SECONDS)
        self._time_domain_slider.setValue(INIT_DISPLAY_SECONDS)
        self._time_domain_slider.setTickInterval(1)
        self._time_domain_slider.setTickPosition(QSlider.TickPosition.TicksBelow)

        time_domain_label = QLabel(f"{INIT_DISPLAY_SECONDS} s")
        self._time_domain_slider.valueChanged.connect(lambda value: time_domain_label.setText(f"{value} s"))
        self._time_domain_slider.valueChanged.connect(self.time_domain_changed)

        # Y-axis range setting.
        self._time_domain_y_range_slider = QSlider(Qt.Orientation.Horizontal)
        self._time_domain_y_range_slider.setRange(1, 1000)
        self._time_domain_y_range_slider.setValue(1)
        self._time_domain_y_range_slider.setTickInterval(1)
        self._time_domain_y_range_slider.setTickPosition(QSlider.TickPosition.TicksBelow)

        y_range_label = QLabel("± 1")
        self._time_domain_y_range_slider.valueChanged.connect(lambda value: y_range_label.setText(f"± {value}"))
        self._time_domain_y_range_slider.valueChanged.connect(self.time_domain_y_range_changed)

        # Append settings.
        layout.addRow("Displayed seconds:", self._time_domain_slider)
        layout.addRow("", time_domain_label)
        layout.addRow("Amplitude range:", self._time_domain_y_range_slider)
        layout.addRow("", y_range_label)

        return tab


    def _build_fft_tab(self):
        tab = QWidget()
        layout = QFormLayout(tab)

        # FFT size setting.
        self._fft_size_combo = QComboBox()
        for size in FFT_SIZES:
            self._fft_size_combo.addItem(str(size), size)
        self._fft_size_combo.setCurrentText("4096")
        self._fft_size_combo.currentIndexChanged.connect(lambda: self.fft_size_changed.emit(self._fft_size_combo.currentData()))

        # Window type setting.
        self._window_combo = QComboBox()
        for window in WindowFunction:
            self._window_combo.addItem(window.value, window)
        self._window_combo.setCurrentText(WindowFunction.HAMMING.value)
        self._window_combo.currentIndexChanged.connect(lambda: self.fft_window_changed.emit(self._window_combo.currentData()))

        # Append settings.
        layout.addRow("FFT size:", self._fft_size_combo)
        layout.addRow("Window function:", self._window_combo)

        return tab


    def _build_stft_tab(self):
        tab = QWidget()
        layout = QFormLayout(tab)

        # Window type setting.
        self._stft_window_combo = QComboBox()
        for window in WindowFunction:
            self._stft_window_combo.addItem(window.value, window)
        self._stft_window_combo.setCurrentText(WindowFunction.HAMMING.value)
        self._stft_window_combo.currentIndexChanged.connect(lambda: self.stft_window_changed.emit(self._stft_window_combo.currentData()))

        # Window length setting (nperseg).
        self._stft_window_length_combo = QComboBox()
        for size in FFT_SIZES:
            self._stft_window_length_combo.addItem(str(size), size)
        self._stft_window_length_combo.setCurrentText("1024")
        self._stft_window_length_combo.currentIndexChanged.connect(lambda: self.stft_window_length_changed.emit(self._stft_window_length_combo.currentData()))

        # FFT length setting (nfft).
        self._stft_nfft_combo = QComboBox()
        for size in FFT_SIZES:
            self._stft_nfft_combo.addItem(str(size), size)
        self._stft_nfft_combo.setCurrentText("1024")
        self._stft_nfft_combo.currentIndexChanged.connect(lambda: self.stft_nfft_changed.emit(self._stft_nfft_combo.currentData()))

        nfft_note = QLabel("An FFT length below the window length is padded up to the window length.")
        nfft_note.setObjectName("caption")
        nfft_note.setWordWrap(True)
        self._stft_nfft_combo.setToolTip(nfft_note.text())

        # Window overlap setting.
        self.stft_overlap_slider = QSlider(Qt.Orientation.Horizontal)
        self.stft_overlap_slider.setRange(0, 90)
        self.stft_overlap_slider.setValue(50)
        self.stft_overlap_slider.setTickInterval(1)
        self.stft_overlap_slider.setTickPosition(QSlider.TickPosition.TicksBelow)

        overlap_label = QLabel("50 %")
        self.stft_overlap_slider.valueChanged.connect(lambda value: overlap_label.setText(f"{value} %"))
        self.stft_overlap_slider.valueChanged.connect(self.stft_overlap_changed)

        # Displayed seconds setting.
        self._stft_time_domain_slider = QSlider(Qt.Orientation.Horizontal)
        self._stft_time_domain_slider.setRange(1, BUFFER_SECONDS)
        self._stft_time_domain_slider.setValue(INIT_DISPLAY_SECONDS)
        self._stft_time_domain_slider.setTickInterval(1)
        self._stft_time_domain_slider.setTickPosition(QSlider.TickPosition.TicksBelow)

        stft_time_domain_label = QLabel(f"{INIT_DISPLAY_SECONDS} s")
        self._stft_time_domain_slider.valueChanged.connect(lambda value: stft_time_domain_label.setText(f"{value} s"))
        self._stft_time_domain_slider.valueChanged.connect(self.stft_time_domain_changed)

        # Append settings.
        layout.addRow("Window function:", self._stft_window_combo)
        layout.addRow("Window length:", self._stft_window_length_combo)
        layout.addRow("FFT length:", self._stft_nfft_combo)
        layout.addRow("", nfft_note)
        layout.addRow("Window overlap:", self.stft_overlap_slider)
        layout.addRow("", overlap_label)
        layout.addRow("Displayed seconds:", self._stft_time_domain_slider)
        layout.addRow("", stft_time_domain_label)

        return tab


    def _build_export_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Time column of the export. Absolute only if the source has real clock times.
        time_mode = QComboBox()
        for mode in ExportTime:
            time_mode.addItem(mode.value, mode)

        if not self._absolute_time_available:
            time_mode.model().item(time_mode.findData(ExportTime.ABSOLUTE)).setEnabled(False)

        export_button = QPushButton("Export CSV")
        export_button.clicked.connect(lambda: self.export_csv_clicked.emit(time_mode.currentData()))

        export_row = QHBoxLayout()
        export_row.addWidget(time_mode)
        export_row.addWidget(export_button)

        note = QLabel("This will export a CSV of the signal snapshot which is currently in the buffer.")
        note.setObjectName("caption")
        note.setWordWrap(True)

        layout.addLayout(export_row)
        layout.addWidget(note)
        layout.addStretch()

        return tab

    def _build_metrics_tab(self):
        tab = QWidget()
        layout = QFormLayout(tab)

        self._sampling_rate_label = QLabel("--")
        self._sampling_rate_label.setObjectName("metricValue")

        self._buffer_fill_bar = QProgressBar()
        self._buffer_fill_bar.setRange(0, 100)
        self._buffer_fill_bar.setFormat("%p%")

        self._overflow_count_label = QLabel("0")
        self._overflow_count_label.setObjectName("metricValue")

        overflow_note = QLabel(
            "Input overflow events count how many times the audio driver reported dropped samples "
            "— 0 means no data has been lost."
        )
        overflow_note.setObjectName("caption")
        overflow_note.setWordWrap(True)

        # Append metrics.
        layout.addRow("Measured sample rate:", self._sampling_rate_label)
        layout.addRow("Buffer usage:", self._buffer_fill_bar)
        layout.addRow("Input overflow events:", self._overflow_count_label)
        layout.addRow("", overflow_note)

        return tab


    def update_metrics(self, sample_rate: int, buffer_fill_percent: int, overflow_count: int):
        self._sampling_rate_label.setText(f"{sample_rate:,} Hz")
        self._buffer_fill_bar.setValue(buffer_fill_percent)
        self._overflow_count_label.setText(str(overflow_count))

        warning_color = Colors.ACCENT if overflow_count > 0 else Colors.TEXT_PRIMARY
        self._overflow_count_label.setStyleSheet(f"color: {warning_color};")


    @property
    def fft_size(self) -> int:
        return self._fft_size_combo.currentData()

    @property
    def window_function(self) -> WindowFunction:
        return self._window_combo.currentData()

    @property
    def stft_window_function(self) -> WindowFunction:
        return self._stft_window_combo.currentData()

    @property
    def stft_window_length(self) -> int:
        return self._stft_window_length_combo.currentData()

    @property
    def stft_nfft(self) -> int:
        return self._stft_nfft_combo.currentData()

    @property
    def stft_overlap(self) -> int:
        return self.stft_overlap_slider.value()

    @property
    def stft_time_domain_slider(self) -> int:
        return self._stft_time_domain_slider.value()

    @property
    def time_domain_slider(self) -> int:
        return self._time_domain_slider.value()

    @property
    def time_domain_y_range_slider(self) -> int:
        return self._time_domain_y_range_slider.value()
