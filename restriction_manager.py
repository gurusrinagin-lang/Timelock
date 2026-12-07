
import tkinter as tk
from tkinter import ttk

import psutil
import win32gui
import win32process
import win32con
import pywintypes

from database import get_usage


# Application time limits (seconds)
APP_LIMITS = {
    "chrome.exe": 420,
    "msedge.exe": 420,
    "whatsapp.root.exe": 420,
    "notepad.exe": 420,
    "code.exe": 420,
    "explorer.exe": 420
}

# Track applications already handled
close_requested = set()
warning_dismissed = set()


# Check application time limit
def is_limit_exceeded(app_name, usage_seconds):

    if not app_name:
        return False

    limit = APP_LIMITS.get(app_name.lower())

    if limit is None:
        return False

    return usage_seconds >= limit


# Display Windows warning popup
def show_warning(app_name):

    decision = {"close": False}
    remaining = 30

    root = tk.Tk()
    root.title("TimeLock - Usage Warning")
    root.geometry("420x230")
    root.resizable(False, False)
    root.attributes("-topmost", True)

    root.configure(bg="#172033")

    title = tk.Label(
        root,
        text="TIME LIMIT EXCEEDED!",
        font=("Arial", 16, "bold"),
        fg="#f87171",
        bg="#172033"
    )
    title.pack(pady=(20, 10))

    message = tk.Label(
        root,
        text=(
            f"You have exceeded your allowed time for {app_name}.\n"
            "Please save your work."
        ),
        font=("Arial", 10),
        fg="white",
        bg="#172033",
        justify="center"
    )
    message.pack(pady=5)

    countdown = tk.Label(
        root,
        text="",
        font=("Arial", 12, "bold"),
        fg="#fbbf24",
        bg="#172033"
    )
    countdown.pack(pady=12)

    def finish(close_app):

        decision["close"] = close_app
        root.destroy()

    def update_countdown():

        nonlocal remaining

        if remaining <= 0:
            finish(True)
            return

        countdown.config(
            text=f"Close request in {remaining} seconds"
        )

        remaining -= 1

        root.after(1000, update_countdown)

    buttons = tk.Frame(root, bg="#172033")
    buttons.pack(pady=8)

    close_button = tk.Button(
        buttons,
        text="Close Now",
        command=lambda: finish(True),
        bg="#dc2626",
        fg="white",
        padx=15,
        pady=7
    )
    close_button.pack(side="left", padx=8)

    cancel_button = tk.Button(
        buttons,
        text="Cancel Closing",
        command=lambda: finish(False),
        bg="#334155",
        fg="white",
        padx=15,
        pady=7
    )
    cancel_button.pack(side="left", padx=8)

    root.protocol(
        "WM_DELETE_WINDOW",
        lambda: finish(False)
    )

    update_countdown()
    root.mainloop()

    return decision["close"]


# Send a normal close request to the selected application
def close_application(app_name):

    app_name = app_name.lower()

    if app_name not in APP_LIMITS:
        return False

    close_sent = False

    def close_window(hwnd, extra):

        nonlocal close_sent

        try:

            if not win32gui.IsWindowVisible(hwnd):
                return

            _, process_id = (
                win32process.GetWindowThreadProcessId(hwnd)
            )

            if process_id <= 0:
                return

            process = psutil.Process(process_id)

            if process.name().lower() == app_name:

                print(
                    "Sending close request to:",
                    win32gui.GetWindowText(hwnd)
                )

                win32gui.PostMessage(
                    hwnd,
                    win32con.WM_CLOSE,
                    0,
                    0
                )

                # PostMessage succeeded without raising an error
                close_sent = True

        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess,
            ValueError,
            pywintypes.error
        ):
            pass

    win32gui.EnumWindows(close_window, None)

    if not close_sent:
        print("No matching application window found.")

    return close_sent


# Check usage and apply restriction
def check_and_restrict(app_name):

    if not app_name:
        return

    app_key = app_name.lower()

    if app_key not in APP_LIMITS:
        return

    if (
        app_key in close_requested
        or app_key in warning_dismissed
    ):
        return

    records = get_usage()

    usage_seconds = 0

    for name, seconds in records:

        if name.lower() == app_key:
            usage_seconds = seconds
            break

    if is_limit_exceeded(app_key, usage_seconds):

        print(f"\n{app_name} time limit exceeded!")

        # Display warning popup
        should_close = show_warning(app_name)

        if should_close:

            if close_application(app_key):
                close_requested.add(app_key)
            else:
                warning_dismissed.add(app_key)

        else:

            print("Application closing cancelled.")
            warning_dismissed.add(app_key)


# Reset restriction tracking
def reset_restrictions():

    close_requested.clear()
    warning_dismissed.clear()


# Testing
if __name__ == "__main__":

    print("Testing TimeLock Restriction Manager...")

    print(
        "Chrome:",
        is_limit_exceeded("chrome.exe", 400)
    )

    print(
        "Notepad:",
        is_limit_exceeded("notepad.exe", 200)
    )

    print(
        "WhatsApp:",
        is_limit_exceeded("WhatsApp.Root.exe", 500)
    )
