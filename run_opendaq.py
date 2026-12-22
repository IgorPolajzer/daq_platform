import argparse
import logging
import time

import numpy as np

from core.RingBuffer import RingBuffer
from data_types.SourceStatus import SourceStatus
from data_types.constants import BUFFER_SECONDS
from sources.OpenDaqSource import OpenDaqSource

STATS_INTERVAL_S = 1.0
PLOT_SECONDS = 2.0
PLOT_INTERVAL_MS = 50


def choose(items: list, what: str, accept=lambda item: None):
    """Print a numbered list and return the picked item. accept() returns an error text to ask again."""
    for i, item in enumerate(items, 1):
        print(f"  [{i}] {item}")

    while True:
        answer = input(f"Select {what} [1-{len(items)}]: ").strip()
        if not (answer.isdigit() and 1 <= int(answer) <= len(items)):
            print("  Not a valid number.")
            continue

        item = items[int(answer) - 1]
        error = accept(item)
        if error is None:
            return item
        print(f"  {error}")


def choose_device():
    while True:
        print("Searching for devices...")
        devices = OpenDaqSource.discover()
        if devices:
            return choose(devices, "a device")

        if input("No devices found. Enter to search again, q to quit: ").strip().lower() == "q":
            return None


def choose_signal(source: OpenDaqSource) -> None:
    def select(signal):
        try:
            source.select_signal(signal)
        except ValueError as e:
            return str(e)
        return None

    signal = choose(source.signals, "a signal", accept=select)
    if not signal.active:
        print("  Note: this signal is inactive and may deliver no data.")


def print_stats(source: OpenDaqSource, buffer: RingBuffer) -> None:
    print("Reading. Press Ctrl+C to stop.")
    unit = f"[{source.unit}]" if source.unit else ""
    header = (f"  {'min ' + unit:>14}  {'max ' + unit:>14}  {'RMS ' + unit:>14}  {'peak ' + unit:>14}"
              f"  {'rate [S/s]':>10}")
    show_header = True
    last_total = buffer.total_written
    last_time = time.monotonic()

    while source.is_running:
        time.sleep(STATS_INTERVAL_S)
        now = time.monotonic()
        total = buffer.total_written

        new_samples = total - last_total
        rate = new_samples / (now - last_time)
        last_total, last_time = total, now

        if source.status != SourceStatus.CONNECTED:
            print(f"  {source.status.value}...")
            show_header = True
            continue
        if new_samples == 0:
            print("  no data")
            show_header = True
            continue

        # Only this interval's samples, not older data still in the buffer.
        block = buffer.read_latest(new_samples)

        rms = np.sqrt(np.mean(block.astype(np.float64) ** 2))
        peak = np.max(np.abs(block))
        # Column names again after status lines, so the numbers stay readable.
        if show_header:
            print(header)
            show_header = False
        print(f"  {block.min():14.5f}  {block.max():14.5f}  {rms:14.5f}  {peak:14.5f}  {rate:10.0f}")


def plot(source: OpenDaqSource, buffer: RingBuffer) -> None:
    # Imported here so the default mode works without matplotlib.
    import matplotlib

    # Own window everywhere. IDE plot panes (PyCharm) only show a still image.
    matplotlib.use("TkAgg")
    import matplotlib.pyplot as plt
    from matplotlib.animation import FuncAnimation

    n = int(PLOT_SECONDS * source.sample_rate)
    t = np.arange(n) / source.sample_rate - PLOT_SECONDS

    fig, ax = plt.subplots()
    line, = ax.plot(t, np.zeros(n))
    ax.set_title(source.name)
    ax.set_xlabel("Time [s]")
    ax.set_ylabel(source.unit or "Value")
    ax.grid(True)

    def update(_frame):
        status = "" if source.status == SourceStatus.CONNECTED else f" ({source.status.value}...)"
        ax.set_title(source.name + status)
        data = buffer.read_latest(n)
        line.set_data(t[n - len(data):], data)
        if len(data):
            low, high = float(data.min()), float(data.max())
            margin = (high - low) * 0.1 or 1e-6
            ax.set_ylim(low - margin, high + margin)
        return line,

    _animation = FuncAnimation(fig, update, interval=PLOT_INTERVAL_MS, cache_frame_data=False)
    plt.show()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--plot", action="store_true", help="show a live graph")
    args = parser.parse_args()

    logging.basicConfig(level=logging.WARNING, format="%(levelname)s: %(message)s")

    device = choose_device()
    if device is None:
        return

    print(f"Connecting to {device.name}...")
    try:
        source = OpenDaqSource(device)
    except ConnectionError as e:
        print(e)
        return

    try:
        choose_signal(source)
        buffer = RingBuffer(capacity=int(BUFFER_SECONDS * source.sample_rate))
        source.start(buffer.write)

        if args.plot:
            plot(source, buffer)
        else:
            print_stats(source, buffer)

        if source.error:
            print(f"Stopped: {source.error}")
    except KeyboardInterrupt:
        pass
    finally:
        source.close()
        print("Disconnected.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
