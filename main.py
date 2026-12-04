"""TaskTrack command-line application."""
import argparse
from datetime import date
from pathlib import Path

from reports import charts as draw_charts, report
from storage import load, save
from tasks import CATEGORIES, PRIORITIES, STATUSES, create, edit, ordered, overdue

MENU = "1 Add | 2 Update | 3 Delete | 4 Search | 5 Display | 6 Report | 7 Charts | 0 Exit"
FIELDS = {"title": "Task name", "description": "Description", "category": "/".join(CATEGORIES),
          "priority": "/".join(PRIORITIES), "due_date": "Due date (YYYY-MM-DD)",
          "status": "/".join(STATUSES)}


def display(rows):
    if not rows:
        print("No matching tasks.")
    for t in ordered(rows):
        flag = " OVERDUE" if overdue(t, date.today()) else ""
        print(f"{t['id']} | {t['title']} | {t['category']} | {t['priority']} | "
              f"{t['due_date']} | {t['status']}{flag}")
        if t["description"]:
            print("   ", t["description"])


def change(rows, action):
    if action == "1":
        values = {}
        for field, prompt in FIELDS.items():
            values[field] = input(prompt + ": ").strip()
        return rows + [create(**values)]
    target = input("Task ID: ").strip()
    task = next((t for t in rows if t["id"] == target), None)
    if task is None:
        raise ValueError("Unknown task ID. Choose Display to see IDs.")
    if action == "3":
        if input(f"Delete {task['title']}? [y/N] ").strip().lower() != "y":
            return None
        return [t for t in rows if t["id"] != target]
    print("Press Enter to keep the current value.")
    values = {}
    for field, prompt in FIELDS.items():
        value = input(f"{prompt} [{task[field]}]: ").strip()
        if value:
            values[field] = value
    updated = edit(task, **values)
    return [updated if t["id"] == target else t for t in rows]


def run(path, charts, sample):
    try:
        if sample and not path.exists():
            rows = load(Path(__file__).parent/"samples"/"tasks.json")
            if not rows:
                raise ValueError("Sample records are missing.")
            save(path, rows)
        rows = load(path)
    except (ValueError, OSError) as exc:
        print(f"Cannot open task file {path}: {exc}")
        return 1
    print("TaskTrack")
    while True:
        try:
            print(MENU)
            action = input("> ").strip()
            if action == "0":
                return 0
            if action in ("1", "2", "3"):
                updated = change(rows, action)
                if updated is None:
                    print("Cancelled.")
                else:
                    save(path, updated)
                    rows = updated
                    print("Saved.")
            elif action == "4":
                query = input("Title or category contains: ").strip().casefold()
                display([t for t in rows if any(query in t[k].casefold() for k in ("title","category"))])
            elif action == "5":
                display(rows)
            elif action == "6":
                report(rows)
            elif action == "7":
                draw_charts(rows, charts)
            else:
                print("Choose a number from 0 to 7.")
        except (ValueError, OSError) as exc:
            print(f"Action failed: {exc}")
        except (EOFError, KeyboardInterrupt):
            print("\nExiting TaskTrack.")
            return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data/tasks.json"))
    parser.add_argument("--charts", type=Path, default=Path("charts"))
    parser.add_argument("--sample", action="store_true", help="Seed a new data file with 5 sample tasks.")
    args = parser.parse_args()
    raise SystemExit(run(args.data, args.charts, args.sample))
