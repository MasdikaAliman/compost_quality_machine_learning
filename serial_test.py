import serial
import time
from icecream import ic
MY_PORT = "/dev/ttyUSB0"
MY_BAUDRATE = 115200
RECONNECT_DELAY = 2.0

ser = None
value_sensor = list
def connect_serial():
    global ser
    try:
        print(f"Trying to Connect at {MY_PORT} and BaudRate: {MY_BAUDRATE}")
        ser = serial.Serial(MY_PORT, MY_BAUDRATE, timeout=1)
        print("Connected!")
    except serial.SerialException as e:
        print("Failed to connect:", e)
        ser = None
        time.sleep(RECONNECT_DELAY)

def main():
    global ser
    connect_serial()
    
    while True:
        if ser is None or not ser.is_open:
            print("Serial not connected. Attempting to reconnect...")
            connect_serial()
            continue

        try:
            # Cek jika ser tidak None sebelum akses
            if ser is not None and ser.in_waiting > 0:
                recv_line = ser.readline().decode(errors='ignore').strip()
                print(f"Received: {recv_line}")
                if recv_line:
                    parts = recv_line.split(',')
                    if len(parts) == 3:
                       value_sensor = list(map(float, parts)) 
                       ic(value_sensor)

        except (serial.SerialException, OSError):
            print("Connection Lost. Attempting to reconnect...")
            try:
                ser.close()
            except:
                pass
            ser = None
            time.sleep(RECONNECT_DELAY)

        except KeyboardInterrupt:
            print("Stopped by user.")
            break

    if ser and ser.is_open:
        ser.close()

if __name__ == "__main__":
    main()
