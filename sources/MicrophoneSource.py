from sources.IDataSource import IDataSource
import sounddevice as sd


class MicrophoneSource(IDataSource):
    def __init__(self, device=None, sample_rate=44100, dtype='int16'):
        self.sample_rate = sample_rate
        self.device = device
        self.dtype = dtype
        self.recording = False

    def start(self, on_data):
        print("Snemanje...")
        signal_length = 1 # In seconds
        sample_count = int(self.sample_rate * signal_length)

        self.recording = True
        while self.recording:
            # Should store to ring buffer
            y = sd.rec(sample_count, samplerate=self.sample_rate, channels=self.channels, dtype=self.dtype)
            sd.wait()

        print("Končano")


    def stop(self):
        self.recording = False


    @property
    def is_running(self) -> bool:
        ...