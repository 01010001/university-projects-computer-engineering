from tkinter import filedialog, messagebox
import os

def open_file(code_input):
    file_path = filedialog.askopenfilename(filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")])
    if file_path:
        with open(file_path, "r") as f:
            code_input.delete("1.0", "end")
            code_input.insert("1.0", f.read())

def save_file(code_input):
    file_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")])
    if file_path:
        with open(file_path, "w") as f:
            f.write(code_input.get("1.0", "end"))
