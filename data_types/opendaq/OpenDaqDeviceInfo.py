from dataclasses import dataclass


@dataclass(frozen=True)
class OpenDaqDeviceInfo:
    """A discovered openDAQ device, with no openDAQ objects, so front ends can list and pick devices."""

    name: str
    serial_number: str
    connection_string: str

    def __str__(self) -> str:
        serial = f", serial {self.serial_number}" if self.serial_number else ""
        return f"{self.name} ({self.connection_string}{serial})"
