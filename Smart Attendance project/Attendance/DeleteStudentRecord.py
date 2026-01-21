import os
import shutil
import tkinter as tk
from tkinter import messagebox, scrolledtext, Listbox, MULTIPLE, Scrollbar
from datetime import datetime

# Set your Students_Details path here
BASE_DIR = r'C:\Users\promi\Desktop\Smart Attendance project\Students_Details'

def log(msg):
    now = datetime.now().strftime("%H:%M:%S")
    log_box.configure(state='normal')
    log_box.insert(tk.END, f"[{now}] {msg}\n")
    log_box.see(tk.END)
    log_box.configure(state='disabled')

def delete_selected():
    selected_indices = listbox.curselection()
    if not selected_indices:
        messagebox.showinfo("Info", "No student selected.")
        return

    for idx in selected_indices[::-1]:  # Reverse order to prevent index shifting
        student = listbox.get(idx)
        path = os.path.join(BASE_DIR, student)
        confirm = messagebox.askyesno("Confirm Deletion", f"Delete record for “{student}”?")
        if confirm:
            try:
                shutil.rmtree(path)
                listbox.delete(idx)
                log(f"Deleted: {student}")
            except Exception as e:
                messagebox.showerror("Error", f"Error deleting {student}:\n{e}")
        else:
            log(f"Skipped: {student}")

def delete_all():
    if listbox.size() == 0:
        messagebox.showinfo("Info", "No student records to delete.")
        return

    confirm = messagebox.askyesno("Confirm", "Are you sure you want to DELETE ALL student records?")
    if not confirm:
        return

    for idx in range(listbox.size() - 1, -1, -1):
        student = listbox.get(idx)
        path = os.path.join(BASE_DIR, student)
        try:
            shutil.rmtree(path)
            listbox.delete(idx)
            log(f"Deleted: {student}")
        except Exception as e:
            messagebox.showerror("Error", f"Error deleting {student}:\n{e}")

def quit_app():
    root.destroy()

def populate_listbox():
    if not os.path.exists(BASE_DIR):
        messagebox.showerror("Error", f"Directory not found:\n{BASE_DIR}")
        return

    students = sorted(
        d for d in os.listdir(BASE_DIR)
        if os.path.isdir(os.path.join(BASE_DIR, d))
    )

    if not students:
        messagebox.showinfo("Info", "No student records found.")
        return

    for student in students:
        listbox.insert(tk.END, student)

# GUI Setup
root = tk.Tk()
root.title("Delete Student Records")
root.geometry("600x500")
root.resizable(False, False)

# List of students + scrollbar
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
btn_frame = tk.Frame(root)
btn_frame.pack(pady=10)

tk.Button(
    btn_frame, text="Delete Selected", command=delete_selected,
    bg="orange", fg="black", width=15
).grid(row=0, column=0, padx=5)
tk.Button(
    btn_frame, text="Delete All", command=delete_all,
    bg="red", fg="white", width=15
).grid(row=0, column=1, padx=5)
tk.Button(
    btn_frame, text="Quit", command=quit_app,
    width=15, bg="gray", fg="white"
).grid(row=0, column=2, padx=5)


# Log panel
tk.Label(root, text="Logs:").pack()
log_box = scrolledtext.ScrolledText(root, width=70, height=8, state='disabled')
log_box.pack(pady=10)

# Load initial list
populate_listbox()

root.mainloop()
