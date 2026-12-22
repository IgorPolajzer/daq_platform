from abc import ABC, abstractmethod
from typing import Callable
import numpy as np


class IDataSource(ABC):
    sample_rate: float
    measured_sample_rate: float
    channels: int
    name: str
    input_overflow = 0

    def start(self, on_data: Callable[[np.ndarray], None]) -> None:
        """Begin streaming. Raises on failure."""

    def stop(self) -> None:
        """Idempotent. Returns only when no more callbacks will fire."""

    def close(self) -> None:
        """Stop and release the source for good (e.g. disconnect a device). Idempotent."""
        self.stop()

    def calculate_sampling_rate(self):
        """Calculate the sampling rate."""

    @property
    @abstractmethod
    def is_running(self) -> bool: ...


