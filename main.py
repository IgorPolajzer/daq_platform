import sys

from PyQt6.QtWidgets import QApplication

from core.RingBuffer import RingBuffer
from data_types.constants import BUFFER_SECONDS
from sources.FileSource import FileSource
from sources.MicrophoneSource import MicrophoneSource
from sources.SerialSource import SerialSource
from ui.MainWindow import MainWindow
from ui.StartScreen import StartScreen
from ui.theme import apply_theme


class AppController:

    def __init__(self):
        self.app = QApplication(sys.argv)
        apply_theme(self.app)

        self._start_screen = StartScreen()
        self._start_screen.import_signal_requested.connect(self._on_import)
        self._start_screen.read_microphone_requested.connect(self._on_record_microphone)
        self._start_screen.read_serial_requested.connect(self._on_record_serial)
        self._start_screen.read_opendaq_requested.connect(self._start_session)

        self._window = None


    def run(self):
        self._start_screen.show()
        return self.app.exec()


    def _on_import(self, file_path):
        self._start_session(FileSource(file_path))


    def _on_record_microphone(self, data: str):
        self._start_session(MicrophoneSource(data))


    def _on_record_serial(self, port: str, baudrate: int, sample_rate: int):
        self._start_session(SerialSource(port, sample_rate, baudrate))


    def _start_session(self, source):
        buffer = RingBuffer(capacity=int(BUFFER_SECONDS * source.sample_rate))
        source.start(buffer.write)

        self._window = MainWindow(source, buffer)
        self._window.back_requested.connect(self._on_back)
        self._start_screen.hide()
        self._window.showMaximized()


    def _on_back(self):
        self._window = None
        self._start_screen.show()


if __name__ == '__main__':
    sys.exit(AppController().run())
