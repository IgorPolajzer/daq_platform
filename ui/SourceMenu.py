import sounddevice as sd
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QIntValidator
from PyQt6.QtWidgets import (
    QComboBox,
    QDialog,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QRadioButton,
    QVBoxLayout,
)
from serial.tools import list_ports

from data_types.constants import DEFAULT_BAUDRATE
from sources.SerialSource import SerialSource


class SourceMenu(QDialog):
    microphone_selected = pyqtSignal(object)
    serial_selected = pyqtSignal(str, int, int)
    sample_rate_calculated = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Select a physical source")
        self.setObjectName("screen")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setMinimumWidth(460)

        title = QLabel("Select a physical source")
        title.setObjectName("heading")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        subtitle = QLabel("Choose where the signal should be read from")
        subtitle.setObjectName("subtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Microphone option.
        self._microphone_radio = QRadioButton("Microphone")
        self._microphone_radio.setChecked(True)
        self._microphone_radio.toggled.connect(self._update_enabled_state)

        self._microphone_combo = QComboBox()
        self._populate_microphone_devices()

        # Serial (USB) option.
        self._serial_radio = QRadioButton("Serial (USB)")
        self._serial_radio.toggled.connect(self._update_enabled_state)

        self._serial_combo = QComboBox()
        self._populate_serial_ports()

        self._baudrate_input = QLineEdit(str(DEFAULT_BAUDRATE))
        self._baudrate_input.setValidator(QIntValidator(1, 100_000_000, self))
        self._baudrate_input.setPlaceholderText("Baudrate")
        self._baudrate_input.setFixedWidth(100)

        self._baudrate_unit_label = QLabel("Bd")

        baudrate_row = QHBoxLayout()
        baudrate_row.setSpacing(6)
        baudrate_row.addWidget(self._baudrate_input)
        baudrate_row.addWidget(self._baudrate_unit_label)
        baudrate_row.addStretch()

        self._sample_rate = None
        self._sample_rate_input = QLineEdit()
        self._sample_rate_input.setValidator(QIntValidator(1, 100_000_000, self))
        self._sample_rate_input.setPlaceholderText("Sample rate")
        self._sample_rate_input.setFixedWidth(100)

        self._sample_rate_unit_label = QLabel("Hz")

        sample_rate_row = QHBoxLayout()
        sample_rate_row.setSpacing(6)
        sample_rate_row.addWidget(self._sample_rate_input)
        sample_rate_row.addWidget(self._sample_rate_unit_label)
        sample_rate_row.addStretch()

        self._compute_sr_button = QPushButton("Compute SR")
        self._compute_sr_button.setObjectName("computeButton")
        self._compute_sr_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self._compute_sr_button.clicked.connect(self._set_serial_sample_rate)

        options = QGridLayout()
        options.setHorizontalSpacing(12)
        options.setVerticalSpacing(14)
        options.addWidget(self._microphone_radio, 0, 0)
        options.addWidget(self._microphone_combo, 0, 1, 1, 2)
        options.addWidget(self._serial_radio, 1, 0)
        options.addWidget(self._serial_combo, 1, 1)
        options.addLayout(baudrate_row, 2, 1, 1, 2)
        options.addLayout(sample_rate_row, 3, 1, 1, 2)
        options.addWidget(self._compute_sr_button, 3, 3)
        options.setColumnStretch(1, 1)

        cancel_button = QPushButton("Cancel")
        cancel_button.setObjectName("secondaryButton")
        cancel_button.setCursor(Qt.CursorShape.PointingHandCursor)
        cancel_button.clicked.connect(self.reject)

        confirm_button = QPushButton("Confirm")
        confirm_button.setCursor(Qt.CursorShape.PointingHandCursor)
        confirm_button.clicked.connect(self._on_confirm)

        buttons = QHBoxLayout()
        buttons.addWidget(cancel_button)
        buttons.addWidget(confirm_button)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 32, 32, 28)
        layout.setSpacing(10)
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(16)
        layout.addLayout(options)
        layout.addSpacing(20)
        layout.addLayout(buttons)

        self._update_enabled_state()


    def _populate_microphone_devices(self):
        for index, device in enumerate(sd.query_devices()):
            if device['max_input_channels'] > 0:
                self._microphone_combo.addItem(device['name'], index)

        if self._microphone_combo.count() == 0:
            self._microphone_combo.addItem("No input devices found", None)


    def _populate_serial_ports(self):
        ports = sorted(list_ports.comports(), key=lambda p: (p.description == "n/a", p.device))
        for port in ports:
            self._serial_combo.addItem(f"{port.device} — {port.description}", port.device)

        if self._serial_combo.count() == 0:
            self._serial_combo.addItem("No serial ports found", None)


    def _update_enabled_state(self):
        microphone_active = self._microphone_radio.isChecked()
        self._microphone_combo.setEnabled(microphone_active)
        self._serial_combo.setEnabled(not microphone_active)
        self._baudrate_input.setEnabled(not microphone_active)
        self._sample_rate_input.setEnabled(not microphone_active)
        self._compute_sr_button.setEnabled(not microphone_active)


    def _on_confirm(self):
        if self._microphone_radio.isChecked():
            self.microphone_selected.emit(self._microphone_combo.currentData())
        else:
            baudrate = int(self._baudrate_input.text() or DEFAULT_BAUDRATE)

            sample_rate_text = self._sample_rate_input.text()
            if not sample_rate_text:
                QMessageBox.warning(self, "Missing sample rate", "Sample rate must be specified.")
                return

            self.serial_selected.emit(self._serial_combo.currentData() or "", baudrate, int(sample_rate_text))

        self.accept()


    def _set_serial_sample_rate(self):
        baudrate = int(self._baudrate_input.text() or DEFAULT_BAUDRATE)
        serial_source = SerialSource(self._serial_combo.currentData() or "", None, baudrate)
        calculated_sample_rate = serial_source.calculate_sampling_rate()
        self._sample_rate_input.setText(str(calculated_sample_rate))

        self.sample_rate_calculated.emit(calculated_sample_rate)