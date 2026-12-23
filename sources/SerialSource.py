import time

import numpy as np
import serial

from core.DeviceClock import DeviceClock
from data_types.Anotations import run_in_thread
from data_types.constants import DEFAULT_BAUDRATE
from sources.IDataSource import IDataSource
from sources.constants import REQUESTED_BLOCKSIZE, EMIT_DEADLINE


class SerialSource(IDataSource):
    def __init__(self, port: str, sample_rate: int, baudrate: int = DEFAULT_BAUDRATE, blocksize=REQUESTED_BLOCKSIZE, name = "Serial (USB)",
                 dtype=np.float32):
        self.port = port
        self.baudrate = baudrate
        self.sample_rate = sample_rate
        self.dtype = dtype

        self.channels = 1
        self.name = name
        self._blocksize = blocksize

        self._reading = False
        self._thread = None


    def start(self, on_data):
        self._reading = True
        self._thread = self._read_serial(on_data)


    def stop(self):
        self._reading = False
        if self._thread is not None:
            self._thread.join()
            self._thread = None


    @run_in_thread
    def _read_serial(self, on_data):
        last_emit = time.monotonic()
        # Device micros() (32-bit, wraps every ~71 min), anchored to the PC clock at the first sample.
        clock = DeviceClock()

        with serial.Serial(self.port, self.baudrate, timeout=1) as ser:
            while self._reading:
                data_block = np.empty(self._blocksize, dtype=self.dtype)
                time_block = np.empty(self._blocksize, dtype=np.int64)

                idx = 0
                while idx < len(data_block) and self._reading:
                    line = ser.readline().decode("utf-8", errors="ignore").strip()
                    if line:
                        parsed_value = self._parse_line(line)

                        if parsed_value is None:
                            continue

                        # Check if the block is full or the set emit deadline has passed.
                        # Reset the state in such scenarios
                        deadline_passed = (time.monotonic() - last_emit >= EMIT_DEADLINE) and idx > 0

                        if deadline_passed:
                            on_data(data_block[:idx].copy(), time_block[:idx].copy())
                            idx = 0
                            last_emit = time.monotonic()

                        data_block[idx] = parsed_value[1]
                        time_block[idx] = clock.to_ns(parsed_value[0])
                        idx += 1

                if idx == len(data_block):
                    on_data(data_block, time_block)


    def _parse_line(self, line):
        try:
            array = line.split(",")
            return int(array[0]), int(array[1])
        except Exception as e:
            return None


    def calculate_sampling_rate(self) :
        deltas = self.calculate_delta_t()
        median_dt_us = float(np.median(deltas))
        return int(1_000_000.0 / median_dt_us)  # micros() -> Hz


    def calculate_jitter(self):
        deltas = self.calculate_delta_t()
        return float(np.std(deltas))


    def calculate_delta_t(self):
        with serial.Serial(self.port, self.baudrate, timeout=1) as ser:
            timestamps = np.empty(self._blocksize, dtype=np.uint32)

            idx = 0
            while idx < self._blocksize:
                line = ser.readline().decode("ascii", errors="ignore").strip()
                if not line:
                    continue
                parsed = self._parse_line(line)
                if parsed is None:
                    continue
                timestamps[idx] = np.uint32(parsed[0])
                idx += 1

            deltas = np.diff(timestamps)  # uint32 arithmetic: rollover cancels
            return deltas[deltas > 0]  # drop any pathological zero/invalid



    @property
    def is_running(self) -> bool:
        return self._reading
