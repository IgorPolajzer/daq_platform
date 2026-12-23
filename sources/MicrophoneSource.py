from core.Timestamps import NS_PER_SECOND, linear_timestamps, now_ns
from sources.IDataSource import IDataSource
import sounddevice as sd

from sources.constants import REQUESTED_SAMPLE_RATE, REQUESTED_BLOCKSIZE


class MicrophoneSource(IDataSource):
    def __init__(self, device=None, sample_rate=REQUESTED_SAMPLE_RATE, blocksize=REQUESTED_BLOCKSIZE,
                 dtype='float32', name='Microphone'):

        # Device data.
        self.device = device
        self.name = name

        # Fixed across restarts; start() re-requests this rate every time.
        self._requested_sample_rate = sample_rate

        # Pre-start estimate for buffer sizing; start() overwrites with the confirmed rate.
        self.sample_rate = sample_rate

        # Streaming meta data.
        self._stream = None
        self.blocksize = blocksize
        self.dtype = dtype
        self.channels = 1


    def start(self, on_data):
        start_ns = now_ns()
        samples_read = 0

        def callback(indata, frames, time_info, status):
            nonlocal samples_read
            if status.input_overflow:
                self.input_overflow += 1

            data_block = indata[:, 0].copy()
            start = start_ns + samples_read * NS_PER_SECOND // int(self.sample_rate)
            samples_read += len(data_block)
            on_data(data_block, linear_timestamps(start, len(data_block), self.sample_rate))

        self._stream = sd.InputStream(
            device=self.device,
            samplerate=self._requested_sample_rate,
            blocksize=self.blocksize,
            channels=self.channels,
            dtype=self.dtype,
            callback=callback)

        # Start the stram.
        self._stream.start()

        # Store actual sample rate.
        self.sample_rate = self._stream.samplerate


    def stop(self):
        if self._stream is not None:

            # Stop the stream.
            self._stream.stop()

            # Close the stream.
            self._stream.close()

            self._stream = None


    @property
    def is_running(self) -> bool:
        return self._stream is not None