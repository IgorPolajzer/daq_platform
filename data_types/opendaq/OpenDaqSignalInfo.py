from dataclasses import dataclass


@dataclass(frozen=True)
class OpenDaqSignalInfo:
    """A readable signal of a connected openDAQ device, with no openDAQ objects, so front ends can list and pick signals."""

    name: str
    global_id: str
    unit: str
    sample_rate: float | None

    # Inactive signals (channels switched off in its setup).
    active: bool

    def __str__(self) -> str:
        rate = f"{self.sample_rate:g} Hz" if self.sample_rate is not None else "no fixed rate"
        unit = f", {self.unit}" if self.unit else ""
        state = "" if self.active else ", inactive"
        return f"{self.name} ({rate}{unit}{state})"
