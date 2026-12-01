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

        form = ttk.LabelFrame(outer, text="Add an assignment", padding=12)
        form.pack(fill="x", pady=(0, 12))
        ttk.Label(form, text="Assignment name:").grid(row=0, column=0, sticky="w")
        self.name_entry = ttk.Entry(form, width=29)
        self.name_entry.grid(row=1, column=0, padx=(0, 12), sticky="ew")
        ttk.Button(form, text="Add Assignment", command=self.add_assignment).grid(row=1, column=1)

        ttk.Label(outer, text="My assignments", font=("Arial", 12, "bold")).pack(anchor="w")
        self.task_list = tk.Listbox(outer, height=12)
        self.task_list.pack(fill="both", expand=True, pady=8)
        self.refresh_list()

    def add_assignment(self):
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showwarning("Missing assignment", "Please enter an assignment name.")
            return
        task = {"name": name}
        self.assignments.append(task)
        self.name_entry.delete(0, tk.END)
        self.refresh_list()

    def refresh_list(self):
        self.task_list.delete(0, tk.END)
        for task in self.assignments:
            self.task_list.insert(tk.END, task["name"])


if __name__ == "__main__":
    root = tk.Tk()
    AssignmentTracker(root)
    root.mainloop()
