from sources.IDataSource import IDataSource
import sounddevice as sd

from sources.constants import REQUESTED_SAMPLE_RATE, REQUESTED_BLOCKSIZE


class MicrophoneSource(IDataSource):
    def __init__(self, device=None, sample_rate=REQUESTED_SAMPLE_RATE, blocksize=REQUESTED_BLOCKSIZE,
                 dtype='float32', name='Microphone'):

        # Set the sample rate to the OS default device. Gets overridden on start.
        device_info = sd.query_devices(kind='input')
        self.sample_rate = device_info['default_samplerate']

        # Sample rate which was requested explicitly.
        self._requested_sample_rate = sample_rate

        # Streaming meta data.
        self._stream = None
        self.blocksize = blocksize
        self.dtype = dtype
        self.channels = 1

        # Device data.
        self.device = device
        self.name = name


    def start(self, on_data):
        def callback(indata, frames, time_info, status):
            if status.input_overflow:
                pass                  # TODO: count this (Day 3 metrics)
            data_block = indata[:, 0].copy()
            on_data(data_block)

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