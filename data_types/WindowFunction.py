from enum import Enum
from typing import Callable

import numpy as np


class WindowFunction(Enum):
    HANN = "Hann"
    HAMMING = "Hamming"
    BLACKMAN = "Blackman"
    RECTANGULAR = "Rectangular"


    def determine_window(self) -> Callable[[int], np.ndarray]:
        if self is WindowFunction.HANN:
            return np.hanning
        elif self is WindowFunction.HAMMING:
            return np.hamming
        elif self is WindowFunction.BLACKMAN:
            return np.blackman
        elif self is WindowFunction.RECTANGULAR:
            return np.ones