import time

from core.RingBuffer import RingBuffer
from sources.MicrophoneSource import MicrophoneSource

if __name__ == '__main__':
    mic = MicrophoneSource()
    buff = RingBuffer(capacity=5)
    mic.start(buff.write)
    time.sleep(10)
    mic.stop()