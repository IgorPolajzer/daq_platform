import time

import numpy as np

NS_PER_SECOND = 1_000_000_000


def now_ns() -> int:
    """PC wall-clock time, ns since the Unix epoch (UTC)."""
    return time.time_ns()


def linear_timestamps(start_ns: int, count: int, sample_rate: float) -> np.ndarray:
    """Timestamps of `count` evenly spaced samples, the first at `start_ns`."""
    return start_ns + np.round(np.arange(count) * (NS_PER_SECOND / sample_rate)).astype(np.int64)
