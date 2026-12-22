"""OpenDaqSource against openDAQ's reference device (daqref://), no hardware needed.

Run from the repo root:  python -m unittest tests/test_OpenDaqSource.py
"""
import os
import sys
import threading
import time
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sources.OpenDaqSource import OpenDaqSource  # noqa: E402

REF_DEVICE = "daqref://device0"
REF_SERIAL = "DevSer0"
REF_RATE = 1000.0


class Collector:
    """Thread-safe on_data callback that records the blocks it gets."""

    def __init__(self):
        self.blocks = []
        self.lock = threading.Lock()

    def __call__(self, block):
        with self.lock:
            self.blocks.append(block)

    @property
    def samples(self):
        with self.lock:
            return sum(len(b) for b in self.blocks)


class TestDiscovery(unittest.TestCase):

    def test_reference_device_listed(self):
        ref = [d for d in OpenDaqSource.discover() if d.serial_number == REF_SERIAL]
        self.assertEqual(len(ref), 1)
        self.assertEqual(ref[0].connection_string, REF_DEVICE)

    def test_no_discovery_string_offered(self):
        for d in OpenDaqSource.discover():
            self.assertFalse(d.connection_string.startswith("daq://"), d)

    def test_connect_from_discovered_info(self):
        info = next(d for d in OpenDaqSource.discover() if d.serial_number == REF_SERIAL)
        source = OpenDaqSource(info)
        try:
            self.assertEqual(source.serial_number, REF_SERIAL)
            self.assertEqual(source.device_name, info.name)
        finally:
            source.close()


class TestSignalSelection(unittest.TestCase):

    def setUp(self):
        self.source = OpenDaqSource(REF_DEVICE)

    def tearDown(self):
        self.source.close()

    def test_lists_signals_with_rate_and_unit(self):
        by_name = {s.name: s for s in self.source.signals}
        self.assertIn("AI0", by_name)
        self.assertIn("AI1", by_name)
        self.assertEqual(by_name["AI0"].sample_rate, REF_RATE)
        self.assertEqual(by_name["AI0"].unit, "V")

    def test_nothing_selected_until_asked(self):
        self.assertIsNone(self.source.sample_rate)
        with self.assertRaises(RuntimeError):
            self.source.start(Collector())

    def test_select_by_name(self):
        self.source.select_signal("AI1")
        self.assertEqual(self.source.signal_name, "AI1")
        self.assertEqual(self.source.sample_rate, REF_RATE)

    def test_select_by_info(self):
        info = self.source.signals[0]
        self.source.select_signal(info)
        self.assertEqual(self.source.signal_name, info.name)

    def test_unknown_signal_raises(self):
        with self.assertRaises(LookupError):
            self.source.select_signal("does not exist")

    def test_cannot_switch_while_running(self):
        self.source.select_signal("AI0")
        self.source.start(Collector())
        try:
            with self.assertRaises(RuntimeError):
                self.source.select_signal("AI1")
        finally:
            self.source.stop()


class TestStreaming(unittest.TestCase):

    def setUp(self):
        self.source = OpenDaqSource(REF_DEVICE)
        self.source.select_signal("AI0")

    def tearDown(self):
        self.source.close()

    def test_streams_float32_1d_blocks_at_rate(self):
        collector = Collector()
        self.source.start(collector)
        time.sleep(2.0)
        self.source.stop()

        self.assertTrue(collector.blocks)
        for block in collector.blocks:
            self.assertEqual(block.ndim, 1)
            self.assertEqual(block.dtype, np.float32)
        # ~2 s of data, generous bounds for startup latency and timer jitter.
        self.assertGreater(collector.samples, 1.2 * REF_RATE)
        self.assertLess(collector.samples, 2.6 * REF_RATE)
        self.assertIsNone(self.source.error)

    def test_no_callbacks_after_stop(self):
        collector = Collector()
        self.source.start(collector)
        time.sleep(0.5)
        self.source.stop()
        count = len(collector.blocks)
        time.sleep(0.5)
        self.assertEqual(len(collector.blocks), count)
        self.assertFalse(self.source.is_running)

    def test_stop_is_idempotent(self):
        self.source.stop()
        self.source.start(Collector())
        self.source.stop()
        self.source.stop()

    def test_restart_after_stop(self):
        # MainWindow stops and restarts the source around a CSV export.
        self.source.start(Collector())
        time.sleep(0.3)
        self.source.stop()

        collector = Collector()
        self.source.start(collector)
        time.sleep(0.5)
        self.source.stop()
        self.assertGreater(collector.samples, 0)

    def test_stop_from_inside_callback_does_not_deadlock(self):
        done = threading.Event()

        def on_data(_block):
            self.source.stop()
            done.set()

        self.source.start(on_data)
        self.assertTrue(done.wait(3.0))


class TestConnectErrors(unittest.TestCase):

    def test_bad_connection_string_raises(self):
        with self.assertRaises(ConnectionError):
            OpenDaqSource("daq.nd://127.0.0.1:1/")


if __name__ == "__main__":
    unittest.main()
