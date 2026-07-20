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
    QPushButton,
    QRadioButton,
    QVBoxLayout,
)
from serial.tools import list_ports

DEFAULT_BAUDRATE = 115200


class SourceMenu(QDialog):
    microphone_selected = pyqtSignal(object)
    serial_selected = pyqtSignal(str, int)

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

        options = QGridLayout()
        options.setHorizontalSpacing(12)
        options.setVerticalSpacing(14)
        options.addWidget(self._microphone_radio, 0, 0)
        options.addWidget(self._microphone_combo, 0, 1, 1, 2)
        options.addWidget(self._serial_radio, 1, 0)
        options.addWidget(self._serial_combo, 1, 1)
        options.addWidget(self._baudrate_input, 1, 2)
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


    def _on_confirm(self):
        if self._microphone_radio.isChecked():
            self.microphone_selected.emit(self._microphone_combo.currentData())
        else:
            baudrate = int(self._baudrate_input.text() or DEFAULT_BAUDRATE)
            self.serial_selected.emit(self._serial_combo.currentData() or "", baudrate)

        self.accept()
