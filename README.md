# Modular Real-Time DAQ & Signal Analysis Platform

A desktop application (PyQt6 + pyqtgraph) that acquires an audio-rate signal, either live from a microphone or streamed from a WAV file, and visualizes it in real time as a time-domain waveform, an FFT spectrum, and a spectrogram (STFT).

## Architecture

```
IDataSource          RingBuffer          Processing          Visualization
├─ MicrophoneSource  thread-safe         ├─ TimeDomain       pyqtgraph plots
├─ FileSource        circular buffer     ├─ FrequencyDomain  updated by QTimer
└─ (future sources)  write() / read()    └─ Spectrogram      at ~30 FPS
        │                  │                     │                  │
        └──── on_data ─────┘                     └── read_latest ───┘
```

Sources push samples into the ring buffer; each view pulls the latest samples it needs on its own schedule. Source, buffer, and views never call each other directly, they're wired together in `MainWindow`.

## Features

- Live microphone capture or WAV file playback through a common `IDataSource` interface
- Thread-safe ring buffer decoupling acquisition from processing
- Time-domain view with RMS, peak, and crest factor
- FFT view with selectable size and window function
- Spectrogram (STFT) view with configurable window, overlap, and NFFT
- Live control panel for all of the above
- CSV export of the buffered signal
- Real-time acquisition metrics: measured sample rate, buffer usage, overflow count

## Running

```bash
pip install -r requirements.txt
python main.py
```
