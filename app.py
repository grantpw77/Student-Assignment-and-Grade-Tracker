"""Student Assignment and Grade Tracker — Sprint 2 incremental build."""
import tkinter as tk
from tkinter import ttk, messagebox
import json
from pathlib import Path


class AssignmentTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Assignment and Grade Tracker")
        self.root.geometry("760x490")
        self.assignments = []
        self.data_file = Path(__file__).with_name("assignments.json")
        self.load_assignments()

        outer = ttk.Frame(root, padding=18)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="Student Assignment and Grade Tracker",
                  font=("Arial", 18, "bold")).pack(anchor="w", pady=(0, 12))

        form = ttk.LabelFrame(outer, text="Add an assignment", padding=12)
        form.pack(fill="x", pady=(0, 12))
        ttk.Label(form, text="Assignment name:").grid(row=0, column=0, sticky="w")
        self.name_entry = ttk.Entry(form, width=29)
        self.name_entry.grid(row=1, column=0, padx=(0, 12), sticky="ew")
        ttk.Label(form, text="Class:").grid(row=0, column=1, sticky="w")
        self.class_entry = ttk.Entry(form, width=18)
        self.class_entry.grid(row=1, column=1, padx=(0, 12), sticky="ew")
        ttk.Label(form, text="Due date (YYYY-MM-DD):").grid(row=0, column=2, sticky="w")
        self.date_entry = ttk.Entry(form, width=17)
        self.date_entry.grid(row=1, column=2, padx=(0, 12), sticky="ew")
        ttk.Button(form, text="Add Assignment", command=self.add_assignment).grid(row=1, column=3)
        form.columnconfigure(0, weight=1)

        ttk.Label(outer, text="My assignments", font=("Arial", 12, "bold")).pack(anchor="w")
        columns = ("assignment", "class", "due", "status")
        self.tree = ttk.Treeview(outer, columns=columns, show="headings", height=10)
        for key, heading, width in (("assignment", "Assignment", 215), ("class", "Class", 155),
                                    ("due", "Due Date", 115), ("status", "Status", 95)):
            self.tree.heading(key, text=heading)
            self.tree.column(key, width=width, anchor="w")
        self.tree.pack(fill="both", expand=True, pady=8)
        actions = ttk.Frame(outer)
        actions.pack(fill="x", pady=(4, 0))
        ttk.Button(actions, text="Mark Completed", command=self.mark_completed).pack(side="left", padx=(0, 8))
        ttk.Button(actions, text="Delete Selected", command=self.delete_selected).pack(side="left", padx=(0, 8))
        ttk.Label(actions, text="Show:").pack(side="left", padx=(14, 4))
        self.filter_choice = ttk.Combobox(actions, values=["All", "Pending", "Completed"],
                                          state="readonly", width=12)
        self.filter_choice.set("All")
        self.filter_choice.pack(side="left")
        self.filter_choice.bind("<<ComboboxSelected>>", lambda event: self.refresh_list())
        self.refresh_list()

    def add_assignment(self):
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showwarning("Missing assignment", "Please enter an assignment name.")
            return
        from datetime import datetime
        class_name = self.class_entry.get().strip() or "General"
        due = self.date_entry.get().strip()
        if due:
            try:
                datetime.strptime(due, "%Y-%m-%d")
            except ValueError:
                messagebox.showwarning("Invalid date", "Use YYYY-MM-DD for the due date.")
                return
        task = {"name": name, "class": class_name, "due": due, "completed": False}
        self.assignments.append(task)
        self.name_entry.delete(0, tk.END)
        self.class_entry.delete(0, tk.END)
        self.date_entry.delete(0, tk.END)
        self.save_assignments()
        self.refresh_list()

    def get_selected_index(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Select an assignment", "Select an assignment from the list first.")
            return None
        return int(selected[0])

    def mark_completed(self):
        index = self.get_selected_index()
        if index is None:
            return
        self.assignments[index]["completed"] = True
        self.save_assignments()
        self.refresh_list()

    def delete_selected(self):
        index = self.get_selected_index()
        if index is None:
            return
        del self.assignments[index]
        self.save_assignments()
        self.refresh_list()

    def refresh_list(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for index, task in enumerate(self.assignments):
            chosen = self.filter_choice.get()
            if chosen == "Pending" and task["completed"]:
                continue
            if chosen == "Completed" and not task["completed"]:
                continue
            self.tree.insert("", "end", iid=str(index), values=(
                task["name"], task["class"], task["due"] or "Not set",
                "Completed" if task["completed"] else "Pending"))

    def save_assignments(self):
        try:
            self.data_file.write_text(json.dumps(self.assignments, indent=2), encoding="utf-8")
        except OSError as error:
            messagebox.showerror("Save failed", str(error))

    def load_assignments(self):
        if not self.data_file.exists():
            return
        try:
            data = json.loads(self.data_file.read_text(encoding="utf-8"))
            if not isinstance(data, list):
                raise ValueError("Expected a list of assignments")
            self.assignments = data
        except (OSError, ValueError, TypeError) as error:
            messagebox.showwarning("Could not load assignments", str(error))


if __name__ == "__main__":
    root = tk.Tk()
    AssignmentTracker(root)
    root.mainloop()
