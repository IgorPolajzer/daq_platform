# Requested rate, not guaranteed — stream reports the actual rate on start (see self.sample_rate).
# Human hearing ~20 kHz → Nyquist requires >40 kHz → margin gives the anti-aliasing
# filter a realizable transition band → 44.1 kHz (also hardware-native, no OS resampling).
REQUESTED_SAMPLE_RATE = 44100

# ~11.6 ms per callback at 44.1 kHz.
# Ceiling: must arrive well under the ~33 ms (30 FPS) GUI frame period so redraws see fresh data.
# Floor: smaller blocks tighten the callback deadline → dropout risk under Python overhead.
# 512 = loosest deadline that still feeds every frame.
REQUESTED_BLOCKSIZE = 512

# Serial protocol delimiter.
SERIAL_PROTOCOL_DELIMITER = ","

# Deadline for refreshing the plots even if the block isnt ucrretnly full.
EMIT_DEADLINE = 0.01

# --- openDAQ ---

OPENDAQ_NETWORK_PROTOCOL = "OpenDAQNativeConfiguration"

# Upper bound on samples per read.
OPENDAQ_READ_BLOCKSIZE = 4096

# Read timeout.
OPENDAQ_READ_TIMEOUT_MS = 100