import logging
from fractions import Fraction
import threading
from typing import Callable

import numpy as np
import opendaq as daq

from core.Timestamps import NS_PER_SECOND
from data_types.Anotations import run_in_thread
from data_types.SourceStatus import SourceStatus
from data_types.opendaq.OpenDaqDeviceInfo import OpenDaqDeviceInfo
from data_types.opendaq.OpenDaqSignalInfo import OpenDaqSignalInfo
from sources.IDataSource import IDataSource
from sources.constants import (OPENDAQ_NETWORK_PROTOCOL, OPENDAQ_READ_BLOCKSIZE,
                               OPENDAQ_READ_TIMEOUT_MS)

logger = logging.getLogger(__name__)


class OpenDaqSource(IDataSource):
    """Reads one signal of an openDAQ device over the network."""

    _instance = None # openDAQ instance.
    _instance_lock = threading.Lock()

    def __init__(self, device: OpenDaqDeviceInfo | str):
        """device: one of discover(), or a connection string to connect to directly."""
        self._running = False
        self._thread = None
        self._reader = None
        self._device = None
        self._signal = None
        self._time_base = None

        # Set when the read thread fails.
        self.error: str | None = None
        self._status = SourceStatus.CONNECTED

        connection_string = device if isinstance(device, str) else device.connection_string
        self._device = self._connect(connection_string)

        # Same name as in the device list.
        info = self._device.info
        self.device_name = device.name if isinstance(device, OpenDaqDeviceInfo) else str(info.name)
        self.serial_number = str(info.serial_number)

        # Readable signals.
        self._signals = [s for s in self._device.signals_recursive if s.domain_signal is not None]
        self.signals = [self._describe(s) for s in self._signals]

        self.sample_rate = None
        self.signal_name = None
        self.unit = ""
        self.channels = 1
        self.name = f"openDAQ {self.device_name}"


    @classmethod
    def instance(cls) -> daq.IInstance:
        with cls._instance_lock:
            if cls._instance is None:
                cls._instance = daq.Instance()

            return cls._instance


    @staticmethod
    def discover() -> list[OpenDaqDeviceInfo]:
        """All devices openDAQ finds that it can connect to."""
        devices = []

        for info in OpenDaqSource.instance().available_devices:
            raw_connection_string = str(info.connection_string)

            # Network devices.
            capabilities = {cap.protocol_name: str(cap.connection_string) for cap in info.server_capabilities}
            connection_string = capabilities.get(OPENDAQ_NETWORK_PROTOCOL)

            # Local devices connect by their own string. "daq://" never connects.
            if connection_string is None and not raw_connection_string.startswith("daq://"):
                connection_string = raw_connection_string

            if connection_string is None:
                logger.warning("Skipping %s: it offers no native configuration (only %s)",
                               info.name, ", ".join(capabilities) or "nothing")
                continue

            devices.append(OpenDaqDeviceInfo(
                name=str(info.name),
                serial_number=str(info.serial_number),
                connection_string=connection_string))

        return devices


    def select_signal(self, signal: str | OpenDaqSignalInfo) -> None:
        """Pick the signal to read, by name, global ID or one of `signals`. Not while running."""
        if self._running:
            raise RuntimeError("Stop the source before selecting another signal")

        key = signal.global_id if isinstance(signal, OpenDaqSignalInfo) else signal
        matches = [s for s in self._signals if s.global_id == key or s.name == key]

        if not matches:
            raise LookupError(f"Signal {key!r} not found. Available: {', '.join(s.name for s in self._signals)}")
        if len(matches) > 1:
            raise LookupError(f"Several signals are named {key!r}, select by global ID: "
                              f"{', '.join(s.global_id for s in matches)}")

        chosen = matches[0]
        sample_rate = self._read_sample_rate(chosen)
        if sample_rate is None:
            raise ValueError(f"Signal {chosen.name} has no constant sample rate and can't be read")

        self._signal = chosen
        self._time_base = self._read_time_base(chosen)
        self.has_absolute_time = bool(str(chosen.domain_signal.descriptor.origin or ""))
        self.sample_rate = sample_rate
        self.signal_name = str(chosen.name)
        self.unit = self._read_unit(chosen)
        self.name = f"openDAQ {self.device_name} - {self.signal_name}"


    def start(self, on_data: Callable[[np.ndarray, np.ndarray], None]) -> None:
        if self._signal is None:
            raise RuntimeError("Select a signal before starting")

        # Fresh reader, so data from while stopped isn't replayed.
        self._reader = daq.StreamReader(self._signal, value_type=daq.SampleType.Float32,
                                        domain_type=daq.SampleType.Int64,
                                        timeout_type=daq.ReadTimeoutType.Any)
        self.error = None
        self._running = True
        self._thread = self._read_loop(on_data)


    def stop(self) -> None:
        self._running = False

        if self._thread is not None and self._thread is not threading.current_thread():
            self._thread.join()
            self._thread = None

        self._reader = None


    def close(self) -> None:
        """Stop and disconnect from the device. The source can't be used after this."""
        self.stop()
        self._remove_device()
        self._signals = []
        self._signal = None


    @property
    def is_running(self) -> bool:
        return self._running


    @property
    def status(self) -> SourceStatus:
        return self._status


    @run_in_thread
    def _read_loop(self, on_data):
        while self._running:
            try:
                data_block, ticks, status = self._reader.read_with_domain(OPENDAQ_READ_BLOCKSIZE,
                                                                          OPENDAQ_READ_TIMEOUT_MS,
                                                                          return_status=True)
            except RuntimeError as e:
                self._fail(f"Reading {self.signal_name} failed: {e}")
                return

            # Signal changed in a way the reader can't convert.
            if not status.valid:
                self._fail(f"Reader for {self.signal_name} became invalid")
                return

            # Descriptor changed (also re-sent after a reconnect). The views can't handle a new rate.
            if status.read_status == daq.ReadStatus.Event:
                new_rate = self._read_sample_rate(self._signal)
                if new_rate != self.sample_rate:
                    self._fail(f"Sample rate changed from {self.sample_rate:g} Hz to {new_rate} Hz")
                    return
                self._time_base = self._read_time_base(self._signal)

            if len(data_block) > 0:
                self._status = SourceStatus.CONNECTED
                on_data(data_block, self._to_ns(ticks))
                continue

            # No data: the SDK reconnects by itself. We only report it, or stop if it gives up.
            connection = self._connection_status()
            if connection == "Reconnecting":
                self._status = SourceStatus.RECONNECTING
            elif connection == "Unrecoverable":
                self._fail(f"Lost the connection to {self.device_name}. Start reading again.")
                return


    def _fail(self, message: str):
        logger.error(message)
        self.error = message
        self._running = False


    def _connection_status(self) -> str:
        # "Connected", "Reconnecting" or "Unrecoverable". Local devices have no such status.
        statuses = dict(self._device.connection_status_container.statuses.items())
        config = statuses.get("ConfigurationStatus")
        return config.name if config is not None else "Connected"


    def _remove_device(self):
        if self._device is None:
            return
        try:
            self.instance().remove_device(self._device)
        except RuntimeError as e:
            logger.warning("Removing the openDAQ device failed: %s", e)
        self._device = None


    def _connect(self, connection_string: str) -> daq.IDevice:
        try:
            device = self.instance().add_device(connection_string)
        except RuntimeError as e:
            raise ConnectionError(
                f"Could not connect to {connection_string}: {e}. "
                "Check that the device is reachable and that no other program "
                "(e.g. DewesoftX) is connected to it.") from e

        logger.info("Connected via %s", connection_string)
        return device


    def _describe(self, signal) -> OpenDaqSignalInfo:
        return OpenDaqSignalInfo(
            name=str(signal.name),
            global_id=str(signal.global_id),
            unit=self._read_unit(signal),
            sample_rate=self._read_sample_rate(signal),
            active=bool(signal.active))


    @staticmethod
    def _read_sample_rate(signal) -> float | None:
        descriptor = signal.domain_signal.descriptor
        rule = descriptor.rule

        if rule.type != daq.DataRuleType.Linear:
            return None

        resolution = descriptor.tick_resolution
        delta = rule.parameters["delta"]
        return resolution.denominator / (resolution.numerator * delta)


    def _to_ns(self, ticks: np.ndarray) -> np.ndarray:
        origin_ns, ns_per_tick, denominator = self._time_base
        # Split, so ticks * ns_per_tick can't overflow int64.
        whole, rest = np.divmod(ticks, denominator)
        return origin_ns + whole * ns_per_tick + rest * ns_per_tick // denominator


    @staticmethod
    def _read_time_base(signal) -> tuple[int, int, int]:
        # Time = origin + ticks * tick_resolution.
        descriptor = signal.domain_signal.descriptor
        origin = str(descriptor.origin or "").rstrip("Z")
        origin_ns = int(np.datetime64(origin, "ns").astype(np.int64)) if origin else 0
        resolution = descriptor.tick_resolution
        ns_per_tick = Fraction(int(resolution.numerator) * NS_PER_SECOND, int(resolution.denominator))
        return origin_ns, ns_per_tick.numerator, ns_per_tick.denominator


    @staticmethod
    def _read_unit(signal) -> str:
        unit = signal.descriptor.unit
        return str(unit.symbol) if unit is not None else ""
