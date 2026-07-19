
# How much history the graph shows.
INIT_DISPLAY_SECONDS = 5

# Buffer holds this many seconds of audio history.
BUFFER_SECONDS = 60

# Available fft sizes in the ControlPanel.
# All sizes must be to the power of 2 to adhere to fft splitting the computation in half recursively.
FFT_SIZES = [256, 512, 1024, 2048, 4096, 8192]

# Geometry of the window-shape inset.
INSET_WINDOW_WIDTH = 100
INSET_WINDOW_HEIGHT = 50
INSET_WINDOW_MARGIN = 8

# The inset draws a fixed-size preview; the shape is independent of the FFT size.
INSET_WINDOW_SAMPLES = 256