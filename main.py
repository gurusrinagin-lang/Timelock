import tkinter as tk
from gui import TimeLockGUI


def main():
    root = tk.Tk()
    app = TimeLockGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()