import numpy as np


class RingBuffer:

    def __init__(self, capacity: int, dtype=np.int16):
        self._capacity = capacity
        self._buffer = np.empty(capacity, dtype=dtype)

        self._head = 0
        self._tail = 0
        self._count = 0

    def enqueue(self, data):
        if self.is_full():
            # Wrap head around.
            self._head = (self._head + 1) % self._capacity
        else:
            # Increment count when only when teh buffer is not full.
            self._count += 1

        # Add element
        self._buffer[self._tail] = data
        self._tail += (self._tail + 1) % self._capacity


    def dequeue(self) -> object:
        if self.is_empty():
            raise Exception("Cannot deque from Ring Buffer as it is already empty.")

        data = self._buffer[self._head]
        self._buffer[self._head] = np.nan
        self._head = (self._head + 1) % self._capacity
        self._count -= 1

        return data


    def is_full(self):
        return self._count >= self._capacity


    def is_empty(self):
        return self._count == 0