import cv2
import os
import time
import threading
import tkinter as tk
from tkinter import messagebox, scrolledtext
from tkinter import ttk  # <-- Added
from datetime import datetime

# Paths
BASE_DIR = r'C:\Users\promi\Desktop\Smart Attendance project\Students_Details'
CASCADE_PATH = R'C:\Users\promi\Desktop\Smart Attendance project\Data\haarcascade_frontalface_default.xml'

# Initialize GUI
root = tk.Tk()
root.title("Face Capture Registration")
root.geometry("500x550")  # Increased height to fit semester field
root.resizable(False, False)

# Labels & Inputs
tk.Label(root, text="Roll No:").pack(pady=(10, 0))
entry_roll = tk.Entry(root, width=40)
entry_roll.pack()

tk.Label(root, text="Name:").pack(pady=(10, 0))
entry_name = tk.Entry(root, width=40)
entry_name.pack()

tk.Label(root, text="Department:").pack(pady=(10, 0))
entry_department = tk.Entry(root, width=40)
entry_department.pack()

# Semester dropdown
tk.Label(root, text="Semester:").pack(pady=(10, 0))
semester_options = [f"{i}" for i in range(1, 9)]  # 1 to 8
combo_sem = ttk.Combobox(root, values=semester_options, state="readonly", width=37)
combo_sem.pack()
combo_sem.set("Select Semester")

# Log Box
tk.Label(root, text="Logs:").pack(pady=(10, 0))
log_box = scrolledtext.ScrolledText(root, width=60, height=10, state='disabled')
log_box.pack(pady=(0, 10))

def log(msg):
    log_box.configure(state='normal')
    now = datetime.now().strftime("%H:%M:%S")
    log_box.insert(tk.END, f"[{now}] {msg}\n")
    log_box.see(tk.END)
    log_box.configure(state='disabled')
    root.update()

def clear_logs():
    log_box.configure(state='normal')
    log_box.delete('1.0', tk.END)
    log_box.configure(state='disabled')

def clear_inputs():
    entry_roll.delete(0, tk.END)
    entry_name.delete(0, tk.END)
    entry_department.delete(0, tk.END)
    combo_sem.set("Select Semester")

def capture_faces(roll, name, department, semester):
    face_cascade = cv2.CascadeClassifier(CASCADE_PATH)
    if face_cascade.empty():
        log("ERROR: Cannot load cascade file.")
        messagebox.showerror("Error", "Cascade not found.")
        return False

    for folder in os.listdir(BASE_DIR):
        if '-' not in folder:
            continue
        if folder.rsplit('-', 1)[0] == roll:
            log("ERROR: Duplicate roll number.")
            messagebox.showerror("Duplicate", f"Roll No. {roll} already exists.")
            return False

    folder_name = f"{roll}-{name}"
    student_dir = os.path.join(BASE_DIR, folder_name)
    os.makedirs(student_dir, exist_ok=True)

    with open(os.path.join(student_dir, "info.txt"), "w") as f:
        f.write(f"Department: {department}\n")
        f.write(f"Semester: {semester}\n")

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        log("ERROR: Cannot access webcam.")
        messagebox.showerror("Error", "Webcam not found.")
        return False

    count = 0
    tracker = None
    initialized = False
    last_time = time.perf_counter()
    detect_interval = 10
    frame_count = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame_count += 1
        if not initialized or frame_count % detect_interval == 0:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.3, 5)
            if len(faces) == 1:
                (x, y, w, h) = faces[0]
                try:
                    tracker = cv2.TrackerCSRT_create()
                except AttributeError:
                    tracker = cv2.legacy.TrackerCSRT_create()
                tracker.init(frame, (x, y, w, h))
                initialized = True
                log("INFO: Face locked.")
            else:
                initialized = False
                tracker = None
                cv2.putText(frame, "Show ONLY one face", (10, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

        if initialized and tracker:
            success, box = tracker.update(frame)
            if success:
                x, y, w, h = [int(v) for v in box]
                pad_w, pad_h = int(0.2*w), int(0.2*h)
                x, y = max(0, x - pad_w), max(0, y - pad_h)
                w = min(frame.shape[1] - x, w + 2*pad_w)
                h = min(frame.shape[0] - y, h + 2*pad_h)

                now = time.perf_counter()
                if now - last_time >= 0.05 and count < 100:
                    last_time = now
                    face_roi = frame[y:y+h, x:x+w]
                    gray_roi = cv2.cvtColor(face_roi, cv2.COLOR_BGR2GRAY)
                    detected_faces = face_cascade.detectMultiScale(gray_roi, 1.3, 5)

                    if len(detected_faces) >= 1:
                        count += 1
                        filename = os.path.join(student_dir, f"{count}.jpg")
                        cv2.imwrite(filename, face_roi)
                        log(f"Captured image {count}/100")

                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                cv2.putText(frame, f"{count}/100", (10, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)
            else:
                initialized = False
                tracker = None
                cv2.putText(frame, "Face lost. Reposition.", (10, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

        cv2.imshow("Capture Faces", frame)
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q') or count >= 100:
            break

    cap.release()
    cv2.destroyAllWindows()
    log(f"INFO: Done. {count} images saved in {student_dir}")
    messagebox.showinfo("Completed", f"Captured {count} images in:\n{student_dir}")
    return True

def start_capture():
    clear_logs()
    log("INFO: Starting face capture...")
    log("INFO: Show one face. Press 'q' to quit early.")
    roll = entry_roll.get().strip()
    name = entry_name.get().strip()
    dept = entry_department.get().strip()
    sem = combo_sem.get().strip()

    if not roll or not name or not dept or sem == "Select Semester":
        log("ERROR: All fields are required.")
        messagebox.showerror("Input Error", "Please fill in all fields.")
        return

    threading.Thread(target=lambda: (capture_faces(roll, name, dept, sem) and clear_inputs()), daemon=True).start()

# Buttons
tk.Button(root, text="Start Face Capture", command=start_capture, width=20,
          bg="green", fg="white", font=("Arial", 12)).pack(pady=10)
tk.Button(root, text="Quit",               command=root.destroy,  width=20,
          bg="gray",  fg="white", font=("Arial", 10)).pack(pady=10)

root.mainloop()
