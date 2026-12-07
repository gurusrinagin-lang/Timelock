
import tkinter as tk
from tkinter import ttk
import subprocess
import sys
import os

from database import get_usage
from restriction_manager import APP_LIMITS


class TimeLockGUI:

    def __init__(self, root):
        self.root = root
        self.root.title("TimeLock | Usage Dashboard")
        self.root.geometry("850x600")
        self.root.configure(bg="#101827")
        self.root.resizable(False, False)

        self.tracker = None

        self.build_interface()
        self.refresh_data()

        self.root.protocol("WM_DELETE_WINDOW", self.close_app)

    def build_interface(self):

        header = tk.Frame(self.root, bg="#17243a", height=100)
        header.pack(fill="x")

        tk.Label(
            header,
            text="TIMELOCK",
            font=("Arial", 25, "bold"),
            fg="#60a5fa",
            bg="#17243a"
        ).pack(pady=(18, 2))

        tk.Label(
            header,
            text="Intelligent Application Usage Monitoring",
            font=("Arial", 10),
            fg="white",
            bg="#17243a"
        ).pack()

        self.status = tk.Label(
            self.root,
            text="● STOPPED",
            font=("Arial", 12, "bold"),
            fg="#f87171",
            bg="#101827"
        )
        self.status.pack(pady=15)

        controls = tk.Frame(self.root, bg="#101827")
        controls.pack()

        self.start_button = tk.Button(
            controls,
            text="START MONITORING",
            command=self.start_monitoring,
            bg="#2563eb",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=20,
            pady=10,
            relief="flat"
        )
        self.start_button.pack(side="left", padx=10)

        self.stop_button = tk.Button(
            controls,
            text="STOP MONITORING",
            command=self.stop_monitoring,
            bg="#dc2626",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=20,
            pady=10,
            relief="flat",
            state="disabled"
        )
        self.stop_button.pack(side="left", padx=10)

        tk.Label(
            self.root,
            text="APPLICATION USAGE",
            font=("Arial", 15, "bold"),
            fg="white",
            bg="#101827"
        ).pack(anchor="w", padx=45, pady=(30, 10))

        self.app_frame = tk.Frame(
            self.root,
            bg="#17243a",
            padx=20,
            pady=15
        )
        self.app_frame.pack(fill="both", padx=40)

        self.footer = tk.Label(
            self.root,
            text="TimeLock • Real-time application monitoring",
            font=("Arial", 9),
            fg="#94a3b8",
            bg="#101827"
        )
        self.footer.pack(side="bottom", pady=15)

    def start_monitoring(self):

        self.tracker = subprocess.Popen(
        [sys.executable, "usage_tracker.py"],
        cwd=os.path.dirname(os.path.abspath(__file__)),
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)
)

        self.status.config(text="● MONITORING ACTIVE", fg="#4ade80")
        self.start_button.config(state="disabled")
        self.stop_button.config(state="normal")

    def stop_monitoring(self):

        if self.tracker and self.tracker.poll() is None:
            self.tracker.terminate()
            self.tracker.wait(timeout=3)

        self.tracker = None
        self.status.config(text="● STOPPED", fg="#f87171")
        self.start_button.config(state="normal")
        self.stop_button.config(state="disabled")

    def refresh_data(self):

        for widget in self.app_frame.winfo_children():
            widget.destroy()

        records = get_usage()

        if not records:
            tk.Label(
                self.app_frame,
                text="No application usage recorded yet.",
                fg="white",
                bg="#17243a",
                font=("Arial", 11)
            ).pack(pady=15)

        for app_name, seconds in records:

            limit = APP_LIMITS.get(app_name.lower())
            minutes = int(seconds // 60)
            remaining_seconds = int(seconds % 60)

            row = tk.Frame(self.app_frame, bg="#17243a")
            row.pack(fill="x", pady=8)

            tk.Label(
                row,
                text=app_name,
                fg="white",
                bg="#17243a",
                font=("Arial", 11, "bold"),
                width=22,
                anchor="w"
            ).pack(side="left")

            tk.Label(
                row,
                text=f"{minutes}m {remaining_seconds}s",
                fg="#60a5fa",
                bg="#17243a",
                font=("Arial", 10),
                width=12
            ).pack(side="left")

            if limit:
                percentage = min(seconds / limit * 100, 100)

                bar = ttk.Progressbar(
                    row,
                    length=160,
                    maximum=100,
                    value=percentage
                )
                bar.pack(side="left", padx=10)

                tk.Label(
                    row,
                    text=f"Limit: {limit // 60} min",
                    fg="#cbd5e1",
                    bg="#17243a",
                    font=("Arial", 9)
                ).pack(side="left")

            else:
                tk.Label(
                    row,
                    text="No limit set",
                    fg="#94a3b8",
                    bg="#17243a",
                    font=("Arial", 9)
                ).pack(side="left", padx=10)

        if self.tracker and self.tracker.poll() is not None:
            self.tracker = None
            self.status.config(text="● STOPPED", fg="#f87171")
            self.start_button.config(state="normal")
            self.stop_button.config(state="disabled")

        self.root.after(2000, self.refresh_data)

    def close_app(self):

        if self.tracker and self.tracker.poll() is None:
            self.tracker.terminate()
            self.tracker.wait(timeout=3)

        self.root.destroy()


if __name__ == "__main__":
    window = tk.Tk()
    app = TimeLockGUI(window)
    window.mainloop()