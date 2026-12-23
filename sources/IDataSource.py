from abc import ABC, abstractmethod
from typing import Callable
import numpy as np

from data_types.SourceStatus import SourceStatus


class IDataSource(ABC):
    sample_rate: float
    measured_sample_rate: float
    channels: int
    name: str
    input_overflow = 0
    error: str | None = None  # Why the source stopped on its own.
    has_absolute_time = True

    def start(self, on_data: Callable[[np.ndarray, np.ndarray], None]) -> None:
        """Begin streaming: on_data(values, timestamps), timestamps in int64 ns since the Unix epoch. Raises on failure."""

    def stop(self) -> None:
        """Idempotent. Returns only when no more callbacks will fire."""

    def close(self) -> None:
        """Stop and release the source for good (e.g. disconnect a device). Idempotent."""
        self.stop()

    @property
    def status(self) -> SourceStatus:
        """Connection state, for sources that can lose their device."""
        return SourceStatus.CONNECTED

    def calculate_sampling_rate(self):
        """Calculate the sampling rate."""

    @property
    @abstractmethod
    def is_running(self) -> bool: ...


