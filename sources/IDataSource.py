from abc import ABC, abstractmethod
from typing import Callable
import numpy as np


class IDataSource(ABC):
    # facts, valid after construction/open
    sample_rate: float
    channels: int
    name: str
    input_overflow = 0

    def start(self, on_data: Callable[[np.ndarray], None]) -> None:
        """Begin streaming. Raises on failure."""

    def stop(self) -> None:
        """Idempotent. Returns only when no more callbacks will fire."""


    @property
    @abstractmethod
    def is_running(self) -> bool: ...


