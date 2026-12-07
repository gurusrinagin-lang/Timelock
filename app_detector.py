
import win32gui
import win32process
import psutil


def get_active_app():
    try:
        # Get the currently active window
        window = win32gui.GetForegroundWindow()

        # Get the process ID
        _, process_id = win32process.GetWindowThreadProcessId(window)

        # Validate the process ID
        if process_id <= 0:
            return None

        # Retrieve process information
        process = psutil.Process(process_id)

        return process.name()

    except (
        psutil.NoSuchProcess,
        psutil.AccessDenied,
        psutil.ZombieProcess,
        ValueError
    ):
        return None


if __name__ == "__main__":
    print("Currently active application:", get_active_app())

