import platform
from pathlib import Path
if platform.system() == "Windows":
    (Path.home() / "AppData" / "Local" / "Leaf_Test_Leftover").mkdir(parents=True, exist_ok=True)
import os
import sys
import platform
import threading
import tkinter as tk
from PIL import Image, ImageTk, ImageEnhance
import leaf_

window = tk.Tk()
window.title("Leaf v0.9")
window.geometry("680x480")
window.configure(bg="#0a0a0a")

base_dir = sys._MEIPASS if getattr(sys, "frozen", False) else os.path.dirname(os.path.abspath(__file__))
image_path = os.path.join(base_dir, "leaf logo.png")
original_image = Image.open(image_path).convert("RGBA")

splash_image = original_image.resize((320, 160), Image.Resampling.LANCZOS)
splash_logo = ImageTk.PhotoImage(splash_image)

splash_label = tk.Label(window, image=splash_logo, bg="#0a0a0a", bd=0)
splash_label.place(relx=0.5, rely=0.5, anchor="center")

menu_image = original_image.resize((160, 80), Image.Resampling.LANCZOS)
menu_logo = ImageTk.PhotoImage(menu_image)

current_os = "Windows" if platform.system() == "Windows" else ("macOS" if platform.system() == "Darwin" else "Linux")
selected_os = tk.StringVar(value=current_os)
selected_hours = tk.IntVar(value=7)
found_paths = []


def update_results(bloat_box, results):
    global found_paths
    found_paths = []
    bloat_box.delete(0, tk.END)

    for path_str, size_str, _ in results:
        found_paths.append(path_str)
        bloat_box.insert(tk.END, f"[{size_str}]  {path_str}")

    if not results:
        bloat_box.insert(tk.END, "No uninstalled bloat found.")


def scan_bloat(bloat_box):
    bloat_box.delete(0, tk.END)
    bloat_box.insert(tk.END, "Scanning...")
    os_name = selected_os.get()
    hours = selected_hours.get()

    def worker():
        results = leaf_.scan_bloats(os_name, hours)
        window.after(0, lambda: update_results(bloat_box, results))

    threading.Thread(target=worker, daemon=True).start()


def delete_bloat(bloat_box):
    global found_paths
    selected_indices = bloat_box.curselection()
    if not selected_indices:
        return

    targets = [found_paths[i] for i in selected_indices]
    removed = leaf_.kill_bloat_paths(targets)

    for i in reversed(selected_indices):
        found_paths.pop(i)
        bloat_box.delete(i)

    if not found_paths:
        bloat_box.insert(tk.END, f"Removed {removed} bloat folder(s).")


def save(save_window):
    with open("Leaf_save_results.txt", "w") as f:
        if found_paths:
            for path_str in found_paths:
                f.write(path_str + "\n")
        else:
            f.write("No bloat found\n")
    save_window.destroy()


def save_results():
    save_window = tk.Toplevel(window)
    save_window.title("[Y/N]")
    save_window.geometry("300x180")
    save_window.configure(bg="#0a0a0a")

    yes_button = tk.Button(
        save_window,
        text="Yes",
        bg="#171717",
        fg="white",
        font=("Arial", 10, "bold"),
        width=10,
        height=2,
        bd=0,
        command=lambda: save(save_window),
    )
    yes_button.place(relx=0.3, rely=0.5, anchor="center")

    no_button = tk.Button(
        save_window,
        text="No",
        bg="#171717",
        fg="white",
        font=("Arial", 10, "bold"),
        width=10,
        height=2,
        bd=0,
        command=save_window.destroy,
    )
    no_button.place(relx=0.7, rely=0.5, anchor="center")


def show_main_menu():
    splash_label.destroy()

    header_logo = tk.Label(window, image=menu_logo, bg="#0a0a0a", bd=0)
    header_logo.place(x=20, y=20)

    save = tk.Button(
        window,
        text="Save Results",
        bg="#171717",
        fg="white",
        activebackground="#22c55e",
        activeforeground="#0a0a0a",
        font=("Arial", 10, "bold"),
        width=12,
        height=2,
        bd=0,
        command=save_results,
    )
    save.place(x=200, y=42)

    win_rb = tk.Radiobutton(
        window,
        text="Windows",
        variable=selected_os,
        value="Windows",
        bg="#171717",
        fg="white",
        selectcolor="#22c55e",
        activebackground="#171717",
        activeforeground="#22c55e",
        font=("Arial", 10, "bold"),
        indicatoron=0,
        width=10,
        height=2,
        bd=0,
    )
    win_rb.place(x=340, y=42)

    mac_rb = tk.Radiobutton(
        window,
        text="macOS",
        variable=selected_os,
        value="macOS",
        bg="#171717",
        fg="white",
        selectcolor="#22c55e",
        activebackground="#171717",
        activeforeground="#22c55e",
        font=("Arial", 10, "bold"),
        indicatoron=0,
        width=10,
        height=2,
        bd=0,
    )
    mac_rb.place(x=445, y=42)

    linux_rb = tk.Radiobutton(
        window,
        text="Linux",
        variable=selected_os,
        value="Linux",
        bg="#171717",
        fg="white",
        selectcolor="#22c55e",
        activebackground="#171717",
        activeforeground="#22c55e",
        font=("Arial", 10, "bold"),
        indicatoron=0,
        width=10,
        height=2,
        bd=0,
    )
    linux_rb.place(x=550, y=42)

    bloat_box = tk.Listbox(
        window,
        bg="#171717",
        fg="#22c55e",
        selectbackground="#22c55e",
        selectforeground="#0a0a0a",
        font=("Consolas", 10),
        width=63,
        height=13,
        bd=0,
        highlightthickness=1,
        highlightbackground="#22c55e",
    )
    bloat_box.place(x=20, y=195)

    scan_button = tk.Button(
        window,
        text="Scan",
        bg="#171717",
        fg="white",
        activebackground="#171717",
        activeforeground="#22c55e",
        font=("Arial", 10, "bold"),
        width=10,
        height=2,
        bd=0,
        command=lambda: scan_bloat(bloat_box),
    )
    scan_button.place(x=550, y=200)

    delete_button = tk.Button(
        window,
        text="Kill Bloat",
        bg="#171717",
        fg="white",
        activebackground="#171717",
        activeforeground="#22c55e",
        font=("Arial", 10, "bold"),
        width=10,
        height=2,
        bd=0,
        command=lambda: delete_bloat(bloat_box),
    )
    delete_button.place(x=550, y=255)

    hour_text = tk.Label(
        window,
        text="Select hours",
        bg="#171717",
        fg="white",
        highlightthickness=0,
        activebackground="#22c55e",
        font=("Arial", 9, "bold"),
    )
    hour_text.place(x=155, y=100)

    hour_slider = tk.Scale(
        window,
        from_=1,
        to=24,
        orient="horizontal",
        variable=selected_hours,
        bg="#171717",
        fg="white",
        troughcolor="#0a0a0a",
        highlightthickness=0,
        activebackground="#22c55e",
        font=("Arial", 9, "bold"),
        width=14,
        length=480,
    )
    hour_slider.place(x=155, y=125)


def fade_out(alpha=1.0):
    if alpha > 0:
        faded = ImageEnhance.Brightness(splash_image).enhance(alpha)
        faded_photo = ImageTk.PhotoImage(faded)
        splash_label.configure(image=faded_photo)
        splash_label.image = faded_photo
        window.after(30, lambda: fade_out(round(alpha - 0.05, 2)))
    else:
        show_main_menu()


window.after(1500, fade_out)
window.mainloop()
