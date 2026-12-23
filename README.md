# Modular Real-Time DAQ & Signal Analysis Platform

A desktop application (PyQt6 + pyqtgraph) that acquires a signal and visualizes it in real time as a time-domain waveform, an FFT spectrum, and a spectrogram (STFT). Signals come from a microphone, a WAV file, a serial (USB) device, or an [openDAQ](https://opendaq.com) device.

For openDAQ devices there is also a command-line script, `run_opendaq.py`, that needs no GUI.

## Architecture

```
IDataSource          RingBuffer          Processing          Visualization
├─ MicrophoneSource  thread-safe         ├─ TimeDomain       pyqtgraph plots
├─ FileSource        circular buffer     ├─ FrequencyDomain  updated by QTimer
├─ SerialSource      write() / read()    └─ Spectrogram      at ~30 FPS
└─ OpenDaqSource
        │                  │                     │                  │
        └──── on_data ─────┘                     └── read_latest ───┘
```

Sources push samples into the ring buffer; each view pulls the latest samples it needs on its own schedule. Source, buffer, and views never call each other directly, they're wired together in `MainWindow`.

## Features

- Microphone capture, WAV file playback, serial (USB) input and openDAQ devices through a common `IDataSource` interface
- Thread-safe ring buffer decoupling acquisition from processing
- Time-domain view with RMS, peak, and crest factor
- FFT view with selectable size and window function
- Spectrogram (STFT) view with configurable window, overlap, and NFFT
- Live control panel for all of the above
- CSV export of the buffered signal, with relative or absolute (UTC) time
- Real-time acquisition metrics: measured sample rate, buffer usage, overflow count

## openDAQ devices

`OpenDaqSource` reads one signal from an openDAQ device over the network, e.g. a Dewesoft SiriusX connected by USB or Ethernet.

- **Device and signal are chosen by the user.** Discovery lists every device openDAQ finds (this also includes openDAQ's simulated devices and the PC's audio inputs), then the device's signals.
- **Protocol:** network devices connect over openDAQ's native configuration protocol (`daq.nd://`).
- **Only signals with a constant sample rate** can be read (e.g. the SiriusX `AI` channels). Signals such as CAN or CPU load are listed but can't be selected.
- **Unplug and replug:** openDAQ reconnects by itself. While it does, the status shows *Reconnecting*, and reading continues when the device is back. If openDAQ gives up, reading stops with an error.
- If connecting fails, check that no other program (e.g. DewesoftX) is connected to the device.

In the app: **Read signal → openDAQ device**, wait for the search, pick a device and a signal, and confirm. The connection status is shown in the window's status bar.

## Running

Requires **Python 3.14**.

```bash
py -3.14 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Run from the repository root.

## openDAQ command-line script

`run_opendaq.py` reads one openDAQ signal without the GUI. Start it with `run_opendaq.bat`, which sets up its own environment (`.venv-cli`, Python 3.14) on the first run.

It asks for a device and a signal, then prints min, max, RMS, peak and sample rate once a second. Stop with Ctrl+C.

```bash
run_opendaq.bat           # statistics
run_opendaq.bat --plot    # live graph
```
