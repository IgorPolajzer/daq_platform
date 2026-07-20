from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QFileDialog, QLabel, QPushButton, QVBoxLayout, QWidget


class StartScreen(QWidget):
    import_signal_requested = pyqtSignal(str)
    record_signal_requested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("DAQ Platform")
        self.resize(600, 450)

        title = QLabel("DAQ Platform")
        title.setStyleSheet("font-size: 28px; font-weight: bold;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        import_button = QPushButton("Import signal")
        import_button.clicked.connect(self._on_import_clicked)

        record_button = QPushButton("Record signal")
        record_button.clicked.connect(self.record_signal_requested)

        layout = QVBoxLayout(self)
        layout.addStretch()
        layout.addWidget(title)
        layout.addWidget(import_button)
        layout.addWidget(record_button)
        layout.addStretch()


    def _on_import_clicked(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Import signal", "", "Audio files (*.wav *.mp3)")
        if file_path:
            self.import_signal_requested.emit(file_path)
