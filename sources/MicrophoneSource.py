from sources.IDataSource import IDataSource
import sounddevice as sd

# Requested rate, not guaranteed — stream reports the actual rate on start (see self.sample_rate).
# Human hearing ~20 kHz → Nyquist requires >40 kHz → margin gives the anti-aliasing
# filter a realizable transition band → 44.1 kHz (also hardware-native, no OS resampling).
REQUESTED_SAMPLE_RATE = 44100

# ~11.6 ms per callback at 44.1 kHz.
# Ceiling: must arrive well under the ~33 ms (30 FPS) GUI frame period so redraws see fresh data.
# Floor: smaller blocks tighten the callback deadline → dropout risk under Python overhead.
# 512 = loosest deadline that still feeds every frame.
REQUESTED_BLOCKSIZE = 512


class MicrophoneSource(IDataSource):
    def __init__(self, device=None, sample_rate=REQUESTED_SAMPLE_RATE, blocksize=REQUESTED_BLOCKSIZE,
                 dtype='float32', name='Microphone'):

        # Set the sample rate to the OS default device. Gets overriden on start.
        device_info = sd.query_devices(kind='input')
        self.sample_rate = device_info['default_samplerate']

        # Sample rate which was requested explicitly.
        self._requested_sample_rate = sample_rate

        # Straming meta data.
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
            data_to_write = indata[:, 0].copy()
            print(data_to_write)
            on_data(data_to_write)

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