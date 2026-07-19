from enum import Enum

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QComboBox, QFormLayout, QLabel, QSlider, QTabWidget, QVBoxLayout, QWidget, QHBoxLayout,
)

FFT_SIZES = [256, 512, 1024, 2048, 4096, 8192]


class WindowFunction(Enum):
    HANN = "Hann"
    HAMMING = "Hamming"
    BLACKMAN = "Blackman"
    RECTANGULAR = "Rectangular"


class ControlPanel(QWidget):
    time_domain_changed = pyqtSignal(int)
    fft_size_changed = pyqtSignal(int)
    window_changed = pyqtSignal(WindowFunction)
    stft_overlap_changed = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)

        tabs = QTabWidget()
        tabs.addTab(self._build_time_domain_tab(), "Time domain")
        tabs.addTab(self._build_fft_tab(), "FFT")
        tabs.addTab(self._build_stft_tab(), "STFT")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(tabs)


    def _build_time_domain_tab(self):
        tab = QWidget()
        layout = QFormLayout(tab)

        self._time_domain_slider = QSlider(Qt.Orientation.Horizontal)
        self._time_domain_slider.setRange(0, 60)
        self._time_domain_slider.setValue(5)
        self._time_domain_slider.setTickInterval(1)
        self._time_domain_slider.setTickPosition(QSlider.TickPosition.TicksBelow)

        time_domain_label = QLabel("5 s")
        self._time_domain_slider.valueChanged.connect(lambda value: time_domain_label.setText(f"{value} s"))
        self._time_domain_slider.valueChanged.connect(self.time_domain_changed)

        layout.addRow("Displayed seconds:", self._time_domain_slider)
        layout.addRow("", time_domain_label)

        return tab


    def _build_fft_tab(self):
        tab = QWidget()
        layout = QFormLayout(tab)

        self._fft_size_combo = QComboBox()
        for size in FFT_SIZES:
            self._fft_size_combo.addItem(str(size), size)
        self._fft_size_combo.setCurrentText("4096")
        self._fft_size_combo.currentIndexChanged.connect(
            lambda: self.fft_size_changed.emit(self._fft_size_combo.currentData()))

        self._window_combo = QComboBox()
        for window in WindowFunction:
            self._window_combo.addItem(window.value, window)
        self._window_combo.currentIndexChanged.connect(
            lambda: self.window_changed.emit(self._window_combo.currentData()))

        layout.addRow("FFT size:", self._fft_size_combo)
        layout.addRow("Window function:", self._window_combo)

        return tab


    def _build_stft_tab(self):
        tab = QWidget()
        layout = QFormLayout(tab)

        self._time_domain_slider = QSlider(Qt.Orientation.Horizontal)
        self._time_domain_slider.setRange(0, 90)
        self._time_domain_slider.setValue(50)
        self._time_domain_slider.setTickInterval(10)
        self._time_domain_slider.setTickPosition(QSlider.TickPosition.TicksBelow)

        overlap_label = QLabel("50 %")
        self._time_domain_slider.valueChanged.connect(
            lambda value: overlap_label.setText(f"{value} %"))
        self._time_domain_slider.valueChanged.connect(self.stft_overlap_changed)

        layout.addRow("Window overlap:", self._time_domain_slider)
        layout.addRow("", overlap_label)

        return tab


    @property
    def fft_size(self) -> int:
        return self._fft_size_combo.currentData()

    @property
    def window_function(self) -> WindowFunction:
        return self._window_combo.currentData()

    @property
    def stft_overlap(self) -> int:
        return self._time_domain_slider.value()

    @property
    def time_domain_slider(self) -> int:
        return self._time_domain_slider.value()
