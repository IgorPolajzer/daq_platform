from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QGuiApplication
from PyQt6.QtWidgets import QFileDialog, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from ui.SourceMenu import SourceMenu


class StartScreen(QWidget):
    import_signal_requested = pyqtSignal(str)
    read_microphone_requested = pyqtSignal(object)
    read_serial_requested = pyqtSignal(str, int, int)
    read_opendaq_requested = pyqtSignal(object)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("DAQ Platform")
        self.resize(600, 450)
        self._center_on_screen()
        self.setObjectName("screen")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        title = QLabel("DAQ Platform")
        title.setObjectName("heading")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        subtitle = QLabel("Signal acquisition & analysis")
        subtitle.setObjectName("subtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        import_button = QPushButton("Import signal")
        import_button.setMinimumHeight(40)
        import_button.setCursor(Qt.CursorShape.PointingHandCursor)
        import_button.clicked.connect(self._on_import_clicked)

        record_button = QPushButton("Read signal")
        record_button.setObjectName("secondaryButton")
        record_button.setMinimumHeight(40)
        record_button.setCursor(Qt.CursorShape.PointingHandCursor)
        record_button.clicked.connect(self._on_record_clicked)

        footer = QLabel("Made by Igor Polajžer")
        footer.setObjectName("caption")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)

        card = QWidget()
        card.setObjectName("card")
        card.setFixedWidth(340)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(40, 40, 40, 32)
        card_layout.setSpacing(10)
        card_layout.addWidget(title)
        card_layout.addWidget(subtitle)
        card_layout.addSpacing(20)
        card_layout.addWidget(import_button)
        card_layout.addWidget(record_button)

        card_row = QHBoxLayout()
        card_row.addStretch()
        card_row.addWidget(card)
        card_row.addStretch()

        layout = QVBoxLayout(self)
        layout.addStretch()
        layout.addLayout(card_row)
        layout.addStretch()
        layout.addWidget(footer)
        layout.addSpacing(16)


    def _on_record_clicked(self):
        source_menu = SourceMenu(self)

        source_menu.microphone_selected.connect(self._emit_microphone)
        source_menu.serial_selected.connect(self._emit_serial)
        source_menu.opendaq_selected.connect(self.read_opendaq_requested.emit)

        source_menu.exec()


    def _emit_microphone(self, data: object):
        self.read_microphone_requested.emit(data)


    def _emit_serial(self, port: str, baud_rate: int, sample_rate: int):
        self.read_serial_requested.emit(port, baud_rate, sample_rate)


    def _on_import_clicked(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Import signal", "", "Audio files (*.wav)")
        if file_path:
            self.import_signal_requested.emit(file_path)


    def _center_on_screen(self):
        screen_geometry = QGuiApplication.primaryScreen().availableGeometry()
        x = screen_geometry.x() + (screen_geometry.width() - self.width()) // 2
        y = screen_geometry.y() + (screen_geometry.height() - self.height()) // 2
        self.move(x, y)
