import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import face_recognition
import cv2
import os
import numpy as np
from datetime import datetime
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, Border, Side
from openpyxl.utils import get_column_letter
import json

# === CONFIGURATION ===
STUDENTS_DIR = 'Students_Details'
ATTENDANCE_DIR = 'Attendance'
ROUTINE_DIR = r"C:\Users\promi\OneDrive\Desktop\project\Routine_Details"
IMG_SIZE = (300, 300)
MARK_DELAY = 5  # seconds before same student can be re-marked

COLUMN_ORDER = [
    "Serial No.",
    "Period",
    "Roll No.",
    "Name",
    "Enter Time",
    "Topic",
    "Department",
    "Semester"   # NEW column added here
]

thin_side = Side(style='thin', color='000000')
cell_border = Border(top=thin_side, left=thin_side, right=thin_side, bottom=thin_side)
bold_font = Font(bold=True)

# === TKINTER SETUP ===
window = tk.Tk()
window.title("Smart Attendance System")
window.geometry("700x600")
window.resizable(False, False)

# Department and Semester selectors
top_frame = tk.Frame(window)
top_frame.pack(pady=10)

tk.Label(top_frame, text="Select Department:").grid(row=0, column=0, padx=5)
department_var = tk.StringVar()
# You can update this list as per your RoutineBuilder.py DEPARTMENTS list (sorted & updated)
DEPARTMENTS = [
    "Bengali", "Chemistry", "Computer Science", "Commarce", "English", "Geography",
    "Information Technology", "International Relation", "Journalism",
    "Mathematics", "Philosophy", "Physics", "Political Science",
    "Statistic", "ECE"
]
department_dropdown = ttk.Combobox(top_frame, textvariable=department_var, values=sorted(DEPARTMENTS), width=25)
department_dropdown.grid(row=0, column=1, padx=5)

tk.Label(top_frame, text="Select Semester:").grid(row=0, column=2, padx=5)
semester_var = tk.StringVar()
semester_dropdown = ttk.Combobox(top_frame, textvariable=semester_var, values=[str(i) for i in range(1, 9)], width=5)
semester_dropdown.grid(row=0, column=3, padx=5)

tk.Label(window, text="Select Period:").pack()
period_var = tk.StringVar()
period_dropdown = ttk.Combobox(window, textvariable=period_var, values=[str(i) for i in range(1, 9)], width=5)
period_dropdown.pack(pady=(0, 10))

tk.Label(window, text="Logs:").pack()
log_box = scrolledtext.ScrolledText(window, width=80, height=20, state='disabled')
log_box.pack(pady=(0, 10))

def log(text):
    def append_log():
        log_box.configure(state='normal')
        log_box.insert(tk.END, text + "\n")
        log_box.see(tk.END)
        log_box.configure(state='disabled')
    window.after(0, append_log)

def sort_worksheet(ws):
    rows = list(ws.iter_rows(min_row=2, values_only=True))
    sorted_rows = sorted(rows, key=lambda x: (x[1], x[2]))
    if ws.max_row >= 2:
        ws.delete_rows(2, ws.max_row - 1)
    for idx, row in enumerate(sorted_rows, start=1):
        ws.append([idx] + list(row[1:]))
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        for cell in row:
            cell.border = cell_border
    for idx, col in enumerate(ws.columns, start=1):
        max_len = max((len(str(c.value)) for c in col if c.value), default=0)
        width = max_len + 2
        header = ws.cell(row=1, column=idx).value
        if header == "Name":
            width += 10
        ws.column_dimensions[get_column_letter(idx)].width = width

def encode_faces():
    known_encodings = []
    known_rolls = []
    roll2name, roll2dept = {}, {}

    for folder in os.listdir(STUDENTS_DIR):
        full_path = os.path.join(STUDENTS_DIR, folder)
        if not os.path.isdir(full_path) or '-' not in folder:
            continue
        roll, name = folder.rsplit('-', 1)
        roll2name[roll] = name
        info_path = os.path.join(full_path, 'info.txt')
        roll2dept[roll] = open(info_path).read().strip() if os.path.exists(info_path) else "Unknown"

        for file in os.listdir(full_path):
            if not file.lower().endswith(('.jpg', '.jpeg', '.png')):
                continue
            img_path = os.path.join(full_path, file)
            image = face_recognition.load_image_file(img_path)
            encodings = face_recognition.face_encodings(image)
            if encodings:
                known_encodings.append(encodings[0])
                known_rolls.append(roll)

    return known_encodings, known_rolls, roll2name, roll2dept

def get_topic_by_day_period(department, semester, period):
    today = datetime.now().strftime('%A')
    file_name = f"{department}_{semester}.json"
    file_path = os.path.join(ROUTINE_DIR, file_name)

    if not os.path.exists(file_path):
        return None  # Routine file not found

    try:
        with open(file_path, 'r') as f:
            routine_data = json.load(f)
        period = int(period)
        topic = routine_data.get(today, {}).get(str(period), "Unknown")
        return topic
    except Exception as e:
        log(f"Error loading routine: {e}")
        return None

def start_recognition():
    log_box.configure(state='normal')
    log_box.delete('1.0', tk.END)
    log_box.configure(state='disabled')

    dept = department_var.get().strip()
    sem = semester_var.get().strip()
    period = period_var.get().strip()

    if not dept:
        messagebox.showerror("Input Error", "Please select a Department.")
        return
    if not sem:
        messagebox.showerror("Input Error", "Please select a Semester.")
        return
    if not period:
        messagebox.showerror("Input Error", "Please select a Period.")
        return

    topic = get_topic_by_day_period(dept, sem, period)
    if topic is None:
        messagebox.showwarning("Routine Not Found", f"No routine file found for {dept} Semester {sem}.")
        return
    if topic == "null":
        messagebox.showwarning("Topic Not Found", "No topic found for this period today in the routine.")
        return


    def run_camera():
        log("Encoding student faces...")
        known_encodings, known_rolls, roll2name, roll2dept = encode_faces()
        if not known_encodings:
            log("No student face encodings found.")
            return

        cap = cv2.VideoCapture(0)
        os.makedirs(ATTENDANCE_DIR, exist_ok=True)
        last_seen = {}

        log("System ready. Auto-marking attendance...")
        log(f"Attendance for Period {period} - Topic: {topic}")
        log('Press "q" to Quit...')

        while True:
            ret, frame = cap.read()
            if not ret:
                log("Camera error.")
                break

            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            face_locations = face_recognition.face_locations(rgb_frame)
            encodings = face_recognition.face_encodings(rgb_frame, face_locations)

            ts = datetime.now()
            tstr = ts.strftime("%H:%M:%S")
            date = ts.strftime("%d-%m-%y")
            weekday = ts.strftime("%A")
            path = os.path.join(ATTENDANCE_DIR, f"Attendance_{date}({weekday}).xlsx")

            for encoding, (top, right, bottom, left) in zip(encodings, face_locations):
                matches = face_recognition.compare_faces(known_encodings, encoding, tolerance=0.5)
                face_distances = face_recognition.face_distance(known_encodings, encoding)

                if True in matches:
                    best_match = np.argmin(face_distances)
                    roll = known_rolls[best_match]
                    name = roll2name[roll]
                    dept_found = roll2dept.get(roll, "Unknown")

                    if os.path.exists(path):
                        wb = load_workbook(path)
                        ws = wb.active
                    else:
                        wb = Workbook()
                        ws = wb.active
                        ws.append(COLUMN_ORDER)
                        for c in ws[1]:
                            c.font = bold_font
                            c.border = cell_border

                    existing = [
                        r for r in ws.iter_rows(min_row=2)
                        if r[1].value == int(period) and r[2].value == roll
                    ]

                    if not existing and (roll not in last_seen or (ts - last_seen[roll]).seconds > MARK_DELAY):
                        ws.append([
                            None,
                            int(period),
                            roll,
                            name,
                            tstr,
                            topic,
                            dept_found,
                            sem  # Save semester here
                        ])
                        last_seen[roll] = ts
                        log(f"{tstr} - Attendance marked for {name} ({roll})")

                    sort_worksheet(ws)
                    wb.save(path)

                    cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
                    cv2.putText(frame, f"{roll}", (left, top - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                else:
                    cv2.rectangle(frame, (left, top), (right, bottom), (0, 0, 255), 2)
                    cv2.putText(frame, "Unknown", (left, top - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

            cv2.imshow("Smart Attendance", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                log("Quitting...")
                break

        cap.release()
        cv2.destroyAllWindows()
        window.after(0, lambda: (period_var.set(''), department_var.set(''), semester_var.set('')))

    threading.Thread(target=run_camera, daemon=True).start()

# === GUI Buttons ===
tk.Button(window, text="Start Recognition", command=start_recognition,
          width=20, bg="green", fg="white").pack(pady=5)
tk.Button(window, text="Quit", command=window.destroy,
          width=20, bg="gray", fg="white").pack(pady=5)

window.mainloop()
