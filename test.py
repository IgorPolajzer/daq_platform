import serial

ser = serial.Serial("/dev/ttyUSB0", 115200, timeout=1)  # Replace COM5

while True:
    line = ser.readline().decode("utf-8", errors="ignore").strip()
    if line:
        print(line)