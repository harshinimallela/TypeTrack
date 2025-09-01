import tkinter as tk
from pynput import keyboard
import time
import matplotlib.pyplot as plt
from collections import Counter
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import csv
import os
from datetime import datetime
import json

# Global variables
start_time = None
key_log = []
running = True
CSV_FILE = "typing_log.csv"

# Function to handle key presses
def on_press(key):
    global start_time
    if start_time is None:
        start_time = time.time()
    
    try:
        k = key.char  # Single character keys
    except AttributeError:
        k = str(key)  # Special keys
    
    key_log.append(k)

# Function to calculate WPM
def calculate_wpm():
    if not start_time:
        return 0.0
    duration = (time.time() - start_time) / 60  # minutes
    typed_text = "".join([k for k in key_log if len(k) == 1])
    word_count = len(typed_text.split())
    return word_count / duration if duration > 0 else 0.0

# Update WPM label and chart
def update_dashboard():
    if running:
        # Update WPM
        wpm = calculate_wpm()
        wpm_label.config(text=f"Current WPM: {wpm:.2f}")

        # Update frequency chart
        typed_text = "".join([k for k in key_log if len(k) == 1])
        freq = Counter(typed_text)

        ax.clear()
        if freq:
            ax.bar(freq.keys(), freq.values(), color="skyblue")
            ax.set_title("Character Frequency")
        canvas.draw()

        # Schedule next update
        root.after(1000, update_dashboard)

# Function to save results to CSV
def save_to_csv(total_keys, words, wpm, freq):
    file_exists = os.path.isfile(CSV_FILE)

    with open(CSV_FILE, mode="a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        # Write header if file is new
        if not file_exists:
            writer.writerow(["Timestamp", "Total Keys", "Words", "WPM", "Character Frequency"])

        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            total_keys,
            words,
            f"{wpm:.2f}",
            json.dumps(freq)  # store dict as JSON
        ])

# Function to stop listener and show final results
def stop_and_show():
    global running
    running = False
    listener.stop()
    end_time = time.time()
    duration = (end_time - start_time) / 60 if start_time else 0

    typed_text = "".join([k for k in key_log if len(k) == 1])
    words = typed_text.split()
    word_count = len(words)

    wpm = word_count / duration if duration > 0 else 0
    freq = Counter(typed_text)

    print(f"Total keys pressed: {len(key_log)}")
    print(f"Words typed: {word_count}")
    print(f"Typing speed: {wpm:.2f} WPM")

    # Save session to CSV
    save_to_csv(len(key_log), word_count, wpm, freq)

    print(f"✅ Session saved to {CSV_FILE}")

    root.destroy()

# GUI setup
root = tk.Tk()
root.title("Typing Activity Recorder")
root.geometry("600x500")

label = tk.Label(root, text="Typing Activity Recorder\n\nClose this window to stop recording", font=("Arial", 10))
label.pack(pady=10)

wpm_label = tk.Label(root, text="Current WPM: 0.00", font=("Arial", 12, "bold"), fg="blue")
wpm_label.pack(pady=10)

# Matplotlib Figure inside Tkinter
fig, ax = plt.subplots(figsize=(5, 3))
canvas = FigureCanvasTkAgg(fig, master=root)
canvas.get_tk_widget().pack(pady=10)

# Start listener in background
listener = keyboard.Listener(on_press=on_press)
listener.start()

# Start updating dashboard
update_dashboard()

# Stop recording when window is closed
root.protocol("WM_DELETE_WINDOW", stop_and_show)
root.mainloop()
