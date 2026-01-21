import tkinter as tk
from tkinter import messagebox
import subprocess
import sys
import threading

# Adjust these if your scripts are located elsewhere
MODULES = {
    "Routine Builder": "C:\\Users\\promi\\Desktop\\Smart Attendance project\\Attendance\\RoutineBuilder.py",
    "Add Student Record": "C:\\Users\\promi\\Desktop\\Smart Attendance project\\Attendance\\AddStudentRecord.py",
    "Delete Student Record": "C:\\Users\\promi\\Desktop\\Smart Attendance project\\Attendance\\DeleteStudentRecord.py",
    "Smart Attendance": "C:\\Users\\promi\\Desktop\\Smart Attendance project\\Attendance\\Smart_Attendence.py",
    "Delete Attendance": "C:\\Users\\promi\\Desktop\\Smart Attendance project\\Attendance\\DeleteStudentRecord.py"
}



class FrontGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Management System - Home")
        self.root.geometry("400x400")
        self.root.resizable(False, False)

        tk.Label(root, text="Welcome to Student Management System", font=("Arial", 14)).pack(pady=20)

        self.buttons_frame = tk.Frame(root)
        self.buttons_frame.pack(pady=10)

        for idx, (name, script) in enumerate(MODULES.items()):
            btn = tk.Button(self.buttons_frame, text=name, width=25, height=2,
                            command=lambda s=script, n=name: self.launch_module(s, n))
            btn.grid(row=idx, column=0, pady=5)

        tk.Button(root, text="Exit", width=25, height=2, bg="red", fg="white", command=self.quit_app).pack(pady=20)

    def launch_module(self, script, name):
        # Confirm launch
        if not messagebox.askyesno("Confirm", f"Do you want to open '{name}' module?"):
            return

        self.root.withdraw()  # Hide main window while module runs

        def run_module():
            try:
                # Use same Python executable
                proc = subprocess.Popen([sys.executable, script])
                proc.wait()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to run {name}:\n{e}")
            finally:
                # Show the main window again after module closes
                self.root.deiconify()

        threading.Thread(target=run_module, daemon=True).start()

    def quit_app(self):
        if messagebox.askyesno("Exit", "Are you sure you want to exit?"):
            self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = FrontGUI(root)
    root.mainloop()
