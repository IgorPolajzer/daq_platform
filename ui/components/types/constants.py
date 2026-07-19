
# How much history the graph shows.
INIT_DISPLAY_SECONDS = 5

# Buffer holds this many seconds of audio history.
BUFFER_SECONDS = 60

# Available fft sizes in the ControlPanel.
# All sizes must be to the power of 2 to adhere to fft splitting the computation in half recursively.
FFT_SIZES = [256, 512, 1024, 2048, 4096, 8192]