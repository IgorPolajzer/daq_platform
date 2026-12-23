"""RingBuffer and the timestamp helpers.

Run from the repo root:  python -m unittest tests/test_RingBuffer.py
"""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.DeviceClock import DeviceClock  # noqa: E402
from core.RingBuffer import RingBuffer  # noqa: E402
from core.Timestamps import linear_timestamps  # noqa: E402


def block(start: int, count: int):
    values = np.arange(start, start + count, dtype=np.float32)
    return values, values.astype(np.int64) * 1000


class TestRingBuffer(unittest.TestCase):

    def test_values_and_timestamps_stay_paired_across_wrap(self):
        buffer = RingBuffer(capacity=10)
        for start in range(0, 28, 7):
            buffer.write(*block(start, 7))

        values, stamps = buffer.read_latest_with_time(10)
        np.testing.assert_array_equal(values, np.arange(18, 28))
        np.testing.assert_array_equal(stamps, values.astype(np.int64) * 1000)

    def test_block_larger_than_capacity_keeps_the_newest(self):
        buffer = RingBuffer(capacity=10)
        buffer.write(*block(0, 25))

        values, stamps = buffer.read_latest_with_time(100)
        np.testing.assert_array_equal(values, np.arange(15, 25))
        np.testing.assert_array_equal(stamps, values.astype(np.int64) * 1000)
        self.assertEqual(buffer.total_written, 25)

    def test_read_latest_returns_values_only(self):
        buffer = RingBuffer(capacity=10)
        buffer.write(*block(0, 4))
        np.testing.assert_array_equal(buffer.read_latest(2), [2, 3])


class TestTimestamps(unittest.TestCase):

    def test_linear_timestamps(self):
        np.testing.assert_array_equal(linear_timestamps(100, 3, 1000), [100, 1_000_100, 2_000_100])

    def test_device_clock_unwraps_micros(self):
        clock = DeviceClock()
        first = clock.to_ns(2**32 - 10)
        after_wrap = clock.to_ns(5)
        self.assertEqual(after_wrap - first, 15_000)


if __name__ == "__main__":
    unittest.main()
