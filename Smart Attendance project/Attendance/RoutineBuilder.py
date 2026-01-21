import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

# Folder path to store routines
ROUTINE_DIR = r"C:\Users\promi\OneDrive\Desktop\project\Routine_Details"
os.makedirs(ROUTINE_DIR, exist_ok=True)

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
PERIODS = [f"Period {i}" for i in range(1, 8)]  # 7 periods

DEPARTMENTS = [
    "Bengali",
    "Chemistry",
    "Commerce",
    "Computer Science",
    "English",
    "Geography",
    "Information Technology",
    "International Relation",
    "Journalism",
    "Mathematics",
    "Philosophy",
    "Physics",
    "Political Science",
    "Statistic",
    "ECE"
]

class RoutineBuilder:
    def __init__(self, master):
        self.master = master
        master.title("Build Routine")
        master.geometry("1100x550")
        master.resizable(False, False)

        self.entries = {}  # {(day, period): Entry}

        # === Top Input Section ===
        top_frame = tk.Frame(master)
        top_frame.pack(pady=10)

        tk.Label(top_frame, text="Department:").grid(row=0, column=0, padx=5)
        self.department_var = tk.StringVar()
        ttk.Combobox(top_frame, textvariable=self.department_var, values=DEPARTMENTS, width=25).grid(row=0, column=1, padx=5)

        tk.Label(top_frame, text="Semester:").grid(row=0, column=2, padx=5)
        self.semester_var = tk.StringVar()
        ttk.Combobox(top_frame, textvariable=self.semester_var, values=[str(i) for i in range(1, 9)], width=5).grid(row=0, column=3, padx=5)

        # === Routine Table ===
        table_frame = tk.Frame(master)
        table_frame.pack()

        tk.Label(table_frame, text="Day/Period", borderwidth=1, relief="solid", width=12, bg="#ddd").grid(row=0, column=0)
        for col, period in enumerate(PERIODS, 1):
            tk.Label(table_frame, text=period, borderwidth=1, relief="solid", width=15, bg="#ddd").grid(row=0, column=col)

        for row, day in enumerate(DAYS, 1):
            tk.Label(table_frame, text=day, borderwidth=1, relief="solid", width=12, bg="#eee").grid(row=row, column=0)
            for col in range(1, 8):
                entry = tk.Entry(table_frame, width=15)
                entry.grid(row=row, column=col)
                self.entries[(day, col)] = entry

        # === Buttons ===
        button_frame = tk.Frame(master)
        button_frame.pack(pady=10)

        tk.Button(button_frame, text="Save Routine", command=self.save_routine, bg="green", fg="white", width=15).grid(row=0, column=0, padx=10)
        tk.Button(button_frame, text="Load Routine", command=self.load_routine, bg="blue", fg="white", width=15).grid(row=0, column=1, padx=10)
        tk.Button(button_frame, text="Clear All", command=self.clear_all, bg="red", fg="white", width=15).grid(row=0, column=2, padx=10)

    def save_routine(self):
        dept = self.department_var.get().strip()
        sem = self.semester_var.get().strip()

        if not dept or not sem:
            messagebox.showerror("Input Error", "Please select both Department and Semester.")
            return

        routine_data = {}
        for day in DAYS:
            routine_data[day] = {}
            for p in range(1, 8):
                value = self.entries[(day, p)].get().strip()
                routine_data[day][str(p)] = value if value else "null"

        file_name = f"{dept}_{sem}.json"
        file_path = os.path.join(ROUTINE_DIR, file_name)

        try:
            with open(file_path, 'w') as f:
                json.dump(routine_data, f, indent=4)
            messagebox.showinfo("Success", f"Routine saved to:\n{file_path}")
        except Exception as e:
            messagebox.showerror("Save Error", f"Failed to save routine:\n{e}")

    def load_routine(self):
        dept = self.department_var.get().strip()
        sem = self.semester_var.get().strip()

        if not dept or not sem:
            messagebox.showerror("Input Error", "Please select both Department and Semester to load routine.")
            return

        file_name = f"{dept}_{sem}.json"
        file_path = os.path.join(ROUTINE_DIR, file_name)

        if not os.path.exists(file_path):
            messagebox.showwarning("Not Found", "No saved routine found for selected Department and Semester.")
            return

        try:
            with open(file_path, 'r') as f:
                routine_data = json.load(f)

            for day in DAYS:
                for p in range(1, 8):
                    value = routine_data.get(day, {}).get(str(p), "null")
                    self.entries[(day, p)].delete(0, tk.END)
                    self.entries[(day, p)].insert(0, "" if value == "null" else value)

            messagebox.showinfo("Loaded", f"Routine loaded for {dept} Semester {sem}.")
        except Exception as e:
            messagebox.showerror("Load Error", f"Failed to load routine:\n{e}")

    def clear_all(self):
        for entry in self.entries.values():
            entry.delete(0, tk.END)

# === Run App ===
if __name__ == "__main__":
    root = tk.Tk()
    app = RoutineBuilder(root)
    root.mainloop()
