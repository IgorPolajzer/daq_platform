import sys

from PyQt6.QtWidgets import QApplication

from core.RingBuffer import RingBuffer
from sources.MicrophoneSource import MicrophoneSource
from ui.MainWindow import MainWindow

# Buffer holds this many seconds of audio history.
BUFFER_SECONDS = 10

if __name__ == '__main__':
    mic = MicrophoneSource()

    buffer = RingBuffer(capacity=int(BUFFER_SECONDS * mic.sample_rate))
    mic.start(buffer.write)

    app = QApplication(sys.argv)

    window = MainWindow(mic, buffer)
    window.showMaximized()

    sys.exit(app.exec())
