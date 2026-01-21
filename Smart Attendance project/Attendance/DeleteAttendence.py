import os
import glob
import tkinter as tk
from tkinter import messagebox, Listbox, Scrollbar, MULTIPLE, scrolledtext

ATTENDANCE_DIR = "Attendance"

def log(msg):
    """Append a message to the GUI log box with timestamp."""
    now = datetime.now().strftime("%H:%M:%S")
    log_box.configure(state='normal')
    log_box.insert(tk.END, f"[{now}] {msg}\n")
    log_box.see(tk.END)
    log_box.configure(state='disabled')

def clear_ui():
    """Clear previous session list and logs."""
    listbox.delete(0, tk.END)
    log_box.configure(state='normal')
    log_box.delete('1.0', tk.END)
    log_box.configure(state='disabled')

def list_sheets():
    """Return sorted list of attendance .xlsx files."""
    pattern = os.path.join(ATTENDANCE_DIR, "Attendance_*.xlsx")
    return sorted(glob.glob(pattern))

def delete_selected():
    selected = listbox.curselection()
    if not selected:
        messagebox.showinfo("Info", "No sheet selected.")
        return

    for idx in selected[::-1]:  # reverse to prevent index issues
        file_path = file_paths[idx]
        file_name = os.path.basename(file_path)
        confirm = messagebox.askyesno("Confirm Deletion", f"Delete sheet “{file_name}”?")
        if confirm:
            try:
                os.remove(file_path)
                listbox.delete(idx)
                file_paths.pop(idx)
                log(f"Deleted: {file_name}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete {file_name}:\n{e}")

def delete_all():
    if not file_paths:
        messagebox.showinfo("Info", "No attendance sheets to delete.")
        return

    confirm = messagebox.askyesno("Confirm", "Are you sure you want to DELETE ALL attendance sheets?")
    if not confirm:
        return

    for i in range(len(file_paths)-1, -1, -1):
        file_path = file_paths[i]
        file_name = os.path.basename(file_path)
        try:
            os.remove(file_path)
            listbox.delete(i)
            file_paths.pop(i)
            log(f"Deleted: {file_name}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete {file_name}:\n{e}")

def quit_app():
    root.destroy()

def populate_listbox():
    clear_ui()
    os.makedirs(ATTENDANCE_DIR, exist_ok=True)
    global file_paths
    file_paths = list_sheets()

    if not file_paths:
        messagebox.showinfo("Info", "No attendance sheets found.")
        return

    for path in file_paths:
        listbox.insert(tk.END, os.path.basename(path))

# === GUI Setup ===
from datetime import datetime

root = tk.Tk()
root.title("Delete Attendance Sheets")
root.geometry("600x500")
root.resizable(False, False)

frame = tk.Frame(root)
frame.pack(pady=10)

scrollbar = Scrollbar(frame)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

listbox = Listbox(
    frame,
    width=60,
    height=15,
    selectmode=MULTIPLE,
    yscrollcommand=scrollbar.set
)
listbox.pack(side=tk.LEFT)
scrollbar.config(command=listbox.yview)

# Buttons
button_frame = tk.Frame(root)
button_frame.pack(pady=10)

tk.Button(
    button_frame, text="Delete Selected", command=delete_selected,
    bg="orange", fg="black", width=15
).grid(row=0, column=0, padx=5)

tk.Button(
    button_frame, text="Delete All", command=delete_all,
    bg="red", fg="white", width=15
).grid(row=0, column=1, padx=5)

tk.Button(
    button_frame, text="Quit", command=quit_app,
    width=15, bg="gray", fg="white"
).grid(row=0, column=2, padx=5)

# Log panel
tk.Label(root, text="Logs:").pack()
log_box = scrolledtext.ScrolledText(root, width=70, height=8, state='disabled')
log_box.pack(pady=(0,10))

# Initialize
file_paths = []
populate_listbox()

root.mainloop()
