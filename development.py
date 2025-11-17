import tkinter as tk
import serial
import joblib
from tkinter import scrolledtext
import threading
import time
from icecream import ic
import pandas as pd

model = joblib.load("best_model_pupuk.pkl")
scaler = joblib.load("scaled_input.pkl")
my_classes = {0: "Bad Quality", 1 : "Good Quality"}
color_classes = {0 : "red" , 1 : "green"}
ser = None 
reading = False

def log(msg):
    log_box.insert(tk.END , msg + "\n")
    log_box.see(tk.END)

def parse_data(data):
    try:
        data_sensor = list(item for item in data.split(","))
        # ic(data_sensor)
        temp = float(data_sensor[0])
        humid = float(data_sensor[1])
        ph = float(data_sensor[2])
        ic(temp, humid, ph)
        temp_label_var.set(f"{temp:.2f} °C")
        humid_label_var.set(f"{humid:.2f} %")
        ph_label_var.set(f"{ph:.2f}")

        
        data_df = pd.DataFrame([[temp, humid, ph]], columns=['Temperature (℃)', 'Moisture content (%)', 'pH'])        
        
        fiture_scaled = scaler.transform(data_df)
        ic(fiture_scaled)
        prediction = model.predict(fiture_scaled)
        ic(prediction)
        predict_label_var.set(f"{my_classes[prediction[0]]}")
        predict_label.config(fg=color_classes[prediction[0]])
        
    except Exception as e:
        log(f"Parse error: {e}")


def read_data():
    global reading, ser
    while reading:
    
        try:
            if ser is not None and ser.in_waiting > 0:
                    recv_line = ser.readline().decode(errors='ignore').strip()
                    log(f"Received: {recv_line}")
                    parse_data(recv_line)

        except serial.SerialException as e:
            log(f"Error: {e}")
            stop_reading()

        except KeyboardInterrupt:
            print("Stopped by user.")
            break

def connect_serial():
    global ser, reading
    try:
        input_port = port_entry.get()
        input_baud_rate = int(baud_entry.get())
        ser = serial.Serial(port=input_port, baudrate= input_baud_rate)
        reading = True
        log("Connected to serial...")
        threading.Thread(target=read_data, daemon=True).start()
        connect_btn.config(state="disabled")
        disconnect_btn.config(state="normal")
    except serial.SerialException as e:
        log(f"Failed to Connected: {e}")
        ser = None
        reading = False
  
    
def stop_reading():
    global reading
    reading = False
    if ser:
        ser.close()
    connect_btn.config(state="normal")
    disconnect_btn.config(state="disabled")
 
    log("Disconnected....")


# GUI SETUP
# --- GUI Setup ---
root = tk.Tk()
root.title("Kompos Quality KNN")
root.geometry("650x400")
root.configure(padx=10, pady=10)

font_label = ("Courier New", 10, "bold")
font_data = ("Arial", 11, "bold")

# --- Serial Settings Frame ---
serial_frame = tk.LabelFrame(root, text="Serial Connection")
serial_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=5, pady=5)

tk.Label(serial_frame, text="Port:", font=font_label,).grid(row=0, column=0, padx=5, pady=5)
port_entry = tk.Entry(serial_frame, width=15)
port_entry.insert(0, "/dev/ttyUSB0")  # adjust for Windows as needed
port_entry.grid(row=0, column=1, padx=5)

tk.Label(serial_frame, text="Baudrate:", font=font_label).grid(row=0, column=2, padx=5)
baud_entry = tk.Entry(serial_frame, width=10)
baud_entry.insert(0, "115200")
baud_entry.grid(row=0, column=3, padx=5)

connect_btn = tk.Button(serial_frame, text="Connect", command=connect_serial)
connect_btn.grid(row=0, column=4, padx=10)
disconnect_btn = tk.Button(serial_frame, text="Disconnect", command=stop_reading, state="disabled")
disconnect_btn.grid(row=0, column=5, padx=5)

# --- Sensor Data Frame ---
sensor_frame = tk.LabelFrame(root, text="Sensor Readings")
sensor_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

temp_label_var = tk.StringVar(value="--")
humid_label_var = tk.StringVar(value="--")
ph_label_var = tk.StringVar(value="--")

tk.Label(sensor_frame, text="Temperature:", font=font_label).grid(row=0, column=0, sticky="e", padx=5, pady=5)
tk.Label(sensor_frame, textvariable=temp_label_var, font=font_data, fg="blue").grid(row=0, column=1, sticky="w")

tk.Label(sensor_frame, text="Humidity:", font=font_label).grid(row=1, column=0, sticky="e", padx=5, pady=5)
tk.Label(sensor_frame, textvariable=humid_label_var, font=font_data, fg="blue").grid(row=1, column=1, sticky="w")

tk.Label(sensor_frame, text="pH Value:", font=font_label).grid(row=2, column=0, sticky="e", padx=5, pady=5)
tk.Label(sensor_frame, textvariable=ph_label_var, font=font_data, fg="blue").grid(row=2, column=1, sticky="w")

# --- Prediction Frame ---
predict_frame = tk.LabelFrame(root, text="Prediction Result")
predict_frame.grid(row=1, column=1, sticky="nsew", padx=5, pady=5)

predict_label_var = tk.StringVar(value="--")
tk.Label(predict_frame, text="Result:", font=font_label).grid(row=0, column=0, padx=5, pady=10)
predict_label = tk.Label(predict_frame, textvariable=predict_label_var, font=font_data, fg="green")
predict_label.grid(row=0, column=1)

# --- Log Frame ---
log_frame = tk.LabelFrame(root, text="System Log")
log_frame.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=5, pady=5)

log_box = scrolledtext.ScrolledText(log_frame, width=80, height=10, font=("Courier", 9))
log_box.grid(row=0, column=0, padx=5, pady=5)

root.grid_rowconfigure(2, weight=1)
root.grid_columnconfigure(0, weight=1)

root.mainloop()

