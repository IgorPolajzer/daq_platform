from core.Timestamps import now_ns


class DeviceClock:
    """Turns a device's wrapping 32-bit micros() counter into ns since the Unix epoch."""

    def __init__(self):
        self._offset_ns = None
        self._last_micros = None
        self._wraps = 0

    def to_ns(self, micros: int) -> int:
        micros &= 0xFFFFFFFF
        if self._last_micros is not None and micros < self._last_micros:
            self._wraps += 1
        self._last_micros = micros

        unwrapped_ns = (self._wraps * 2**32 + micros) * 1000
        if self._offset_ns is None:
            self._offset_ns = now_ns() - unwrapped_ns
        return self._offset_ns + unwrapped_ns
