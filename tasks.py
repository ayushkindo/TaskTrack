"""Task rules shared by the menu, storage validation and reports."""
from datetime import date, datetime
from uuid import uuid4

CATEGORIES = ("Academic", "Personal", "Project", "Other", "Study", "Work")
PRIORITIES = ("High", "Medium", "Low")
STATUSES = ("Pending", "In Progress", "Completed")


def timestamp():
    return datetime.now().isoformat(timespec="seconds")


def validate(task):
    for field in ("id", "title", "created_at", "due_date"):
        if not isinstance(task.get(field), str) or not task[field].strip():
            raise ValueError(f"{field} must contain text.")
    task.setdefault("description", "")  # Older saved tasks have no description.
    if not isinstance(task["description"], str):
        raise ValueError("Description must be text.")
    for field, choices in (("category", CATEGORIES), ("priority", PRIORITIES),
                           ("status", STATUSES)):
        if task.get(field) not in choices:
            raise ValueError(f"{field} must be one of {', '.join(choices)}.")
    try:
        due = date.fromisoformat(task["due_date"])
        if due.isoformat() != task["due_date"]:
            raise ValueError
    except ValueError:
        raise ValueError("Use a real due date in YYYY-MM-DD format.") from None
    datetime.fromisoformat(task["created_at"])
    if "completed_at" not in task:
        raise ValueError("Missing completed_at.")
    if task["status"] == "Completed":
        if not isinstance(task["completed_at"], str):
            raise ValueError("Completed tasks need a completion date.")
        datetime.fromisoformat(task["completed_at"])
    elif task["completed_at"] is not None:
        raise ValueError("Unfinished tasks must have an empty completion date.")
    return task


def create(title, category, priority, due_date, description="", status="Pending"):
    return validate(dict(id=uuid4().hex[:12], title=title.strip(), category=category,
                         priority=priority, due_date=due_date, status=status, description=description,
                         created_at=timestamp(), completed_at=timestamp() if status == "Completed" else None))


def edit(task, **changes):
    updated = {**task, **changes}
    if updated["status"] != task["status"]:
        updated["completed_at"] = timestamp() if updated["status"] == "Completed" else None
    return validate(updated)


def ordered(tasks):
    return sorted(tasks, key=lambda t: (t["status"] == "Completed", t["due_date"],
                                        PRIORITIES.index(t["priority"]), t["title"].casefold()))


def overdue(task, today):
    return task["status"] != "Completed" and task["due_date"] < today.isoformat()
