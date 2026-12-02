"""
Course: Python Programming
File: main.py
Made by: Fernando Arguello, Diedericks Gadea
Date Creation: 11/15/2026
Latest Update: 12/01/2026
Description: Entry point of the application: creates the window and starts it.
"""

from gui import App


def main():
    app = App()     # builds the window (the data is loaded inside App)
    app.mainloop()  # keeps the window open and waits for the clicks


if __name__ == "__main__":
    main()
