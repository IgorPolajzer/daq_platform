import threading

import numpy as np

class RingBuffer:

    def __init__(self, capacity: int, dtype=np.float32):
        self._capacity = capacity
        self._dtype = dtype

        self._data = np.empty(capacity, dtype=dtype)
        self._timestamps = np.empty(capacity, dtype=np.int64)

        self._write_pos = 0
        self._total_written = 0

        self._lock = threading.Lock()


    def write(self, data_block: np.ndarray, timestamps: np.ndarray):
        with self._lock:
            block_size = len(data_block)

            if block_size >= self._capacity:
                # Only the last capacity samples survive.
                self._data[:] = data_block[-self._capacity:]
                self._timestamps[:] = timestamps[-self._capacity:]
                self._write_pos = 0
                self._total_written += block_size
                return

            end_position = self._write_pos + block_size
            remaining_space = self._capacity - self._write_pos

            if block_size <= remaining_space:
                self._data[self._write_pos:end_position] = data_block
                self._timestamps[self._write_pos:end_position] = timestamps
            else:
                # A part of the block.
                self._data[self._write_pos:] = data_block[:remaining_space]
                self._timestamps[self._write_pos:] = timestamps[:remaining_space]

                # The wrap around.
                self._data[:block_size - remaining_space] = data_block[remaining_space:]
                self._timestamps[:block_size - remaining_space] = timestamps[remaining_space:]

            self._write_pos = end_position % self._capacity
            self._total_written += block_size


    def read_latest(self, n: int) -> np.ndarray:
        with self._lock:
            return self._latest(self._data, n)


    def read_latest_with_time(self, n: int) -> tuple[np.ndarray, np.ndarray]:
        """Values and their timestamps (int64 ns since the Unix epoch)."""
        with self._lock:
            return self._latest(self._data, n), self._latest(self._timestamps, n)


    def _latest(self, array: np.ndarray, n: int) -> np.ndarray:
        fill = min(self._total_written, self._capacity)
        n = min(n, fill)
        start = self._write_pos - n

        if start >= 0:
            data = array[start:self._write_pos]
        else:
            tail = array[start:]
            head = array[:self._write_pos]
            data = np.concatenate((tail, head))

        return data.copy()

    @property
    def total_written(self):
        return self._total_written

    @property
    def capacity(self):
        return self._capacity