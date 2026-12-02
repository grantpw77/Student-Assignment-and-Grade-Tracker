"""Student Assignment and Grade Tracker — Sprint 3.

Uses Tkinter for the desktop interface and JSON to preserve assignments.
No third-party Python packages are required.
"""

import json
import tkinter as tk
from datetime import date, datetime
from pathlib import Path
from tkinter import messagebox, ttk


def validate_due_date(value):
    """Return a YYYY-MM-DD date or an empty string; reject invalid dates."""
    value = value.strip()
    if value:
        datetime.strptime(value, "%Y-%m-%d")
    return value


def parse_grade(value):
    """Return a number from 0 to 100, or None for an ungraded assignment."""
    value = value.strip()
    if not value:
        return None
    result = float(value)
    if not 0 <= result <= 100:
        raise ValueError("Grade must be between 0 and 100.")
    return round(result, 2)


def class_average(assignments, class_name=None):
    """Compute an unweighted average of recorded assignment percentages."""
    grades = [task.get("grade") for task in assignments
              if task.get("grade") is not None
              and (class_name is None or task.get("class") == class_name)]
    return round(sum(grades) / len(grades), 1) if grades else None


def assignment_status(task, today=None):
    """Show pending, completed, or overdue based on today's date."""
    if task.get("completed", False):
        return "Completed"
    today = today or date.today()
    due = task.get("due", "")
    if due:
        try:
            if date.fromisoformat(due) < today:
                return "Overdue"
        except ValueError:
            pass
    return "Pending"


class AssignmentTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Assignment and Grade Tracker")
        self.root.geometry("1030x630")
        self.root.minsize(900, 560)
        self.assignments = []
        self.data_file = Path(__file__).with_name("assignments.json")
        self.editing_index = None
        self.load_assignments()

        outer = ttk.Frame(root, padding=18)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="Student Assignment and Grade Tracker",
                  font=("Arial", 18, "bold")).pack(anchor="w", pady=(0, 5))
        ttk.Label(outer, text="Manage coursework, deadlines, and assignment grades.").pack(anchor="w", pady=(0, 12))

        form = ttk.LabelFrame(outer, text="Assignment details", padding=12)
        form.pack(fill="x", pady=(0, 10))
        fields = [("Assignment name", "name_entry", 30),
                  ("Class", "class_entry", 18),
                  ("Due date (YYYY-MM-DD)", "date_entry", 18),
                  ("Grade % (optional)", "grade_entry", 17)]
        for column, (caption, attr, width) in enumerate(fields):
            ttk.Label(form, text=caption).grid(row=0, column=column, sticky="w", padx=(0, 10))
            entry = ttk.Entry(form, width=width)
            entry.grid(row=1, column=column, sticky="ew", padx=(0, 10))
            setattr(self, attr, entry)
            form.columnconfigure(column, weight=1)
        self.save_button = ttk.Button(form, text="Add Assignment", command=self.save_form)
        self.save_button.grid(row=1, column=4, padx=(4, 0))
        ttk.Button(form, text="Clear", command=self.clear_form).grid(row=2, column=4, sticky="e", pady=(8, 0))

        summary = ttk.Frame(outer)
        summary.pack(fill="x", pady=(0, 8))
        self.summary_label = ttk.Label(summary, text="", font=("Arial", 11))
        self.summary_label.pack(side="left")
        self.average_label = ttk.Label(summary, text="", font=("Arial", 11, "bold"))
        self.average_label.pack(side="right")

        table_frame = ttk.Frame(outer)
        table_frame.pack(fill="both", expand=True)
        columns = ("assignment", "class", "due", "grade", "status")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=11)
        for key, heading, width in (("assignment", "Assignment", 260),
                                    ("class", "Class", 180), ("due", "Due Date", 135),
                                    ("grade", "Grade", 95), ("status", "Status", 105)):
            self.tree.heading(key, text=heading)
            self.tree.column(key, width=width, anchor="w")
        self.tree.tag_configure("overdue", foreground="#B42318")
        self.tree.tag_configure("completed", foreground="#237A42")
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.tree.bind("<Double-1>", lambda _event: self.edit_selected())

        actions = ttk.Frame(outer)
        actions.pack(fill="x", pady=(12, 0))
        ttk.Button(actions, text="Mark Completed", command=self.mark_completed).pack(side="left", padx=(0, 7))
        ttk.Button(actions, text="Edit Selected", command=self.edit_selected).pack(side="left", padx=(0, 7))
        ttk.Button(actions, text="Delete Selected", command=self.delete_selected).pack(side="left", padx=(0, 15))
        ttk.Label(actions, text="Show:").pack(side="left", padx=(0, 4))
        self.filter_choice = ttk.Combobox(actions, values=["All", "Pending", "Completed", "Overdue"],
                                          state="readonly", width=11)
        self.filter_choice.set("All")
        self.filter_choice.pack(side="left", padx=(0, 12))
        self.filter_choice.bind("<<ComboboxSelected>>", lambda _event: self.refresh_list())
        ttk.Label(actions, text="Sort:").pack(side="left", padx=(0, 4))
        self.sort_choice = ttk.Combobox(actions, values=["Due date", "Assignment name", "Class", "Entry order"],
                                        state="readonly", width=17)
        self.sort_choice.set("Due date")
        self.sort_choice.pack(side="left")
        self.sort_choice.bind("<<ComboboxSelected>>", lambda _event: self.refresh_list())

        self.refresh_list()

    def read_form(self):
        name = self.name_entry.get().strip()
        if not name:
            raise ValueError("Please enter an assignment name.")
        return {"name": name,
                "class": self.class_entry.get().strip() or "General",
                "due": validate_due_date(self.date_entry.get()),
                "grade": parse_grade(self.grade_entry.get())}

    def save_form(self):
        try:
            task = self.read_form()
        except ValueError as error:
            messagebox.showwarning("Check assignment details", str(error))
            return
        if self.editing_index is None:
            task["completed"] = False
            self.assignments.append(task)
        else:
            task["completed"] = self.assignments[self.editing_index].get("completed", False)
            self.assignments[self.editing_index] = task
        self.save_assignments()
        self.clear_form()
        self.refresh_list()

    def clear_form(self):
        for entry in (self.name_entry, self.class_entry, self.date_entry, self.grade_entry):
            entry.delete(0, tk.END)
        self.editing_index = None
        self.save_button.configure(text="Add Assignment")

    def get_selected_index(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Select an assignment", "Select an assignment from the table first.")
            return None
        return int(selected[0])

    def edit_selected(self):
        index = self.get_selected_index()
        if index is None:
            return
        task = self.assignments[index]
        self.clear_form()
        for entry, value in ((self.name_entry, task.get("name", "")),
                             (self.class_entry, task.get("class", "")),
                             (self.date_entry, task.get("due", "")),
                             (self.grade_entry, "" if task.get("grade") is None else str(task["grade"]))):
            entry.insert(0, value)
        self.editing_index = index
        self.save_button.configure(text="Save Changes")
        self.name_entry.focus_set()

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
        if not messagebox.askyesno("Delete assignment", "Delete this assignment permanently?"):
            return
        del self.assignments[index]
        self.clear_form()
        self.save_assignments()
        self.refresh_list()

    def sorted_indices(self):
        indices = list(range(len(self.assignments)))
        sort = self.sort_choice.get()
        if sort == "Due date":
            indices.sort(key=lambda i: (not bool(self.assignments[i].get("due")),
                                        self.assignments[i].get("due") or "9999-12-31",
                                        self.assignments[i].get("name", "").casefold()))
        elif sort == "Assignment name":
            indices.sort(key=lambda i: self.assignments[i].get("name", "").casefold())
        elif sort == "Class":
            indices.sort(key=lambda i: (self.assignments[i].get("class", "").casefold(),
                                        self.assignments[i].get("name", "").casefold()))
        return indices

    def refresh_list(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        filter_value = self.filter_choice.get()
        for index in self.sorted_indices():
            task = self.assignments[index]
            status = assignment_status(task)
            if filter_value == "Pending" and status not in ("Pending", "Overdue"):
                continue
            if filter_value == "Completed" and status != "Completed":
                continue
            if filter_value == "Overdue" and status != "Overdue":
                continue
            grade = task.get("grade")
            self.tree.insert("", "end", iid=str(index), values=(
                task.get("name", ""), task.get("class", "General"),
                task.get("due") or "Not set", "Not graded" if grade is None else f"{grade:g}%",
                status), tags=(status.lower(),))
        total = len(self.assignments)
        completed = sum(bool(t.get("completed")) for t in self.assignments)
        overdue = sum(assignment_status(t) == "Overdue" for t in self.assignments)
        self.summary_label.configure(text=f"Assignments: {total}   Completed: {completed}   Overdue: {overdue}")
        avg = class_average(self.assignments)
        self.average_label.configure(text="Overall recorded grade average: " +
                                     ("Not available" if avg is None else f"{avg:.1f}%"))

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
            if not isinstance(data, list) or not all(isinstance(t, dict) for t in data):
                raise ValueError("Expected a list of assignment objects")
            for task in data:
                task.setdefault("grade", None)  # Supports existing Sprint 2 JSON files.
                task.setdefault("completed", False)
                task.setdefault("class", "General")
                task.setdefault("due", "")
            self.assignments = data
        except (OSError, ValueError, TypeError) as error:
            messagebox.showwarning("Could not load assignments", str(error))


if __name__ == "__main__":
    root = tk.Tk()
    AssignmentTracker(root)
    root.mainloop()
