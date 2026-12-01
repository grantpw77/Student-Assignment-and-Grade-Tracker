"""Student Assignment and Grade Tracker — Sprint 2 incremental build."""
import tkinter as tk
from tkinter import ttk, messagebox


class AssignmentTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Assignment and Grade Tracker")
        self.root.geometry("760x490")
        self.assignments = []

        outer = ttk.Frame(root, padding=18)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="Student Assignment and Grade Tracker",
                  font=("Arial", 18, "bold")).pack(anchor="w", pady=(0, 12))
        ttk.Label(outer, text="Welcome! This application will help students organize coursework.").pack(anchor="w")
        ttk.Label(outer, text="Sprint 2, Stage 1: Create the application window and layout.").pack(anchor="w", pady=12)


if __name__ == "__main__":
    root = tk.Tk()
    AssignmentTracker(root)
    root.mainloop()
