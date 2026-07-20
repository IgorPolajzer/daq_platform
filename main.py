import sys

from PyQt6.QtWidgets import QApplication

from core.RingBuffer import RingBuffer
from sources.FileSource import FileSource
from ui.MainWindow import MainWindow
from data_types.constants import BUFFER_SECONDS

if __name__ == '__main__':
    mic = FileSource("/home/igor/projects/daq_platform/audio_files/sine_20Hz_5s_44k_16bit.wav")

    buffer = RingBuffer(capacity=int(BUFFER_SECONDS * mic.sample_rate))
    mic.start(buffer.write)

    app = QApplication(sys.argv)

    window = MainWindow(mic, buffer)
    window.showMaximized()

    sys.exit(app.exec())
