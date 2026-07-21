import time

import numpy as np

from data_types.Anotations import run_in_thread
from data_types.FileType import FileType
from sources.IDataSource import IDataSource

import soundfile as sf

from sources.constants import REQUESTED_BLOCKSIZE


class FileSource(IDataSource):

    def __init__(self, file_path: str, dtype=np.float32):
        self.file_path = file_path
        self.file_type = FileType.determine_file_type(file_path)
        self.dtype = dtype

        # Read the sample rate from the file meta-data.
        with sf.SoundFile(self.file_path) as f:
            self.sample_rate = f.samplerate

        self._running = False
        self._thread = None

        # Frames already played.
        self._position = 0


    def start(self, on_data):
        self._running = True

        with sf.SoundFile(self.file_path) as f:
            self.sample_rate = f.samplerate

        self._thread = self._stream(on_data)


    @run_in_thread
    def _stream(self, on_data):
        with sf.SoundFile(self.file_path) as f:
            f.seek(self._position)

            while f.tell() < len(f) and self._running == True:
                data_block = f.read(frames=REQUESTED_BLOCKSIZE, dtype=self.dtype)

                # Parse multi channel input into 1D.
                if data_block.ndim > 1:
                    data_block = data_block[:, 0] # Every row, first column.

                on_data(data_block)
                self._position += len(data_block)

                # Sleep for the duration of the read block.
                time.sleep(len(data_block) / self.sample_rate)



    def stop(self):
        self._running = False

        if self._thread is not None:
            self._thread.join()
            self._thread = None


    @property
    def is_running(self) -> bool:
        return self._running