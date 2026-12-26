"""Show the desktop launch question before opening Freesm."""
from pathlib import Path
import ctypes
import os
import subprocess
import sys
import tkinter as tk
from tkinter import messagebox

from PIL import Image, ImageTk

from . import paths


def run(install_dir: Path) -> int:
    window = tk.Tk()
    window.title("Atelier des Saisons")
    window.configure(bg="#181410")
    window.resizable(False, False)
    window.bind("<Escape>", lambda _event: window.destroy())
    launcher = paths.launcher_exe(install_dir)
    width = min(960, window.winfo_screenwidth() - 48)
    height = min(540, window.winfo_screenheight() - 150)
    pictures = {}
    for name in ("question", "yes", "no"):
        with Image.open(paths.resource_path(f"assets/launch-question/{name}.png")) as source:
            source.thumbnail((width, height), Image.Resampling.LANCZOS)
            pictures[name] = ImageTk.PhotoImage(source, master=window)

    image = tk.Label(window, image=pictures["question"], borderwidth=0)
    image.pack()
    controls = tk.Frame(window, bg="#181410", padx=16, pady=12)
    controls.pack(fill="x")

    def launch() -> None:
        try:
            # Freesm starts the frozen sync helper after this process exits.
            # Give it an independent PyInstaller runtime and DLL search path.
            env = {
                key: value for key, value in os.environ.items()
                if not key.upper().startswith("_PYI_")
            }
            if sys.platform == "win32" and getattr(sys, "frozen", False):
                ctypes.windll.kernel32.SetDllDirectoryW(None)
            try:
                subprocess.Popen([str(launcher)], cwd=launcher.parent, env=env)
            finally:
                if sys.platform == "win32" and getattr(sys, "frozen", False):
                    ctypes.windll.kernel32.SetDllDirectoryW(sys._MEIPASS)
        except OSError as exc:
            messagebox.showerror("Freesm Launcher", str(exc), parent=window)
            tk.Button(controls, text="Réessayer", command=launch).pack(side="left")
            return
        window.destroy()

    def answer(name: str) -> None:
        image.configure(image=pictures[name])
        for button in controls.winfo_children():
            button.destroy()
        tk.Button(controls, text="Fermer", command=window.destroy).pack(side="right")
        if name == "yes":
            window.after(1000, launch)

    tk.Button(controls, text="Oui", width=14, command=lambda: answer("yes")).pack(side="left")
    tk.Button(controls, text="Non", width=14, command=lambda: answer("no")).pack(side="right")
    window.mainloop()
    return 0
