"""Aggregate task records with Pandas and export labelled vector charts."""
from datetime import timedelta
import pandas as pd
from reportlab.graphics import renderSVG
from reportlab.graphics.shapes import Drawing, Line, Rect, String
from reportlab.lib.colors import HexColor
from tasks import CATEGORIES, overdue

def analyze(rows, today):
    frame = pd.DataFrame(rows, columns=["status", "completed_at", "category"])
    done = frame.status.eq("Completed")
    monday = today - timedelta(days=today.weekday())
    weeks = [monday - timedelta(weeks=i) for i in (2, 1, 0)]
    completed = frame.loc[done, "completed_at"].str.slice(0, 10)
    weekly = [int(((completed >= w.isoformat()) &
                   (completed <= min(w + timedelta(days=6), today).isoformat())).sum())
              for w in weeks]
    workload = frame.loc[~done, "category"].value_counts().reindex(CATEGORIES, fill_value=0)
    return dict(total=len(rows), done=int(done.sum()), overdue=sum(overdue(t, today) for t in rows),
                weekly=dict(zip([w.isoformat() for w in weeks], weekly)),
                workload=workload.to_dict())


def chart(path, title, subtitle, data, axis, color):
    drawing = Drawing(640, 295)
    def label(x, y, value, size=12, font="Helvetica", anchor="start"):
        drawing.add(String(x, y, str(value), fontName=font, fontSize=size,
                           textAnchor=anchor, fillColor=HexColor("#173348")))
    drawing.add(Rect(0, 0, 640, 295, fillColor=HexColor("#f6f9fb"), strokeColor=None))
    label(24, 257, title, 23, "Helvetica-Bold")
    label(24, 232, subtitle)
    label(24, 201, "Tasks", 10)
    drawing.add(Line(48, 56, 604, 56, strokeColor=HexColor("#8196a2")))
    peak = max(1, max(data.values()))
    for i, (name, count) in enumerate(data.items()):
        x = 48 + (i + 0.5) * 556 / len(data)
        height = 116 * count / peak
        drawing.add(Rect(x-28, 56, 56, height, fillColor=HexColor(color), strokeColor=None))
        label(x, 64+height, count, 13, "Helvetica-Bold", "middle")
        label(x, 37, name, anchor="middle")
    label(326, 12, axis, 10, anchor="middle")
    renderSVG.drawToFile(drawing, str(path))


def report(rows, today, directory):
    s = analyze(rows, today)
    total, done = s["total"], s["done"]
    print(f"Total {total} | Completed {done} | Unfinished {total-done} | Overdue {s['overdue']}")
    print(f"Completion rate {done/total:.1%}" if total else "No tasks yet.")
    print("Weekly completions:", s["weekly"])
    print("Unfinished by category:", s["workload"])
    directory.mkdir(parents=True, exist_ok=True)
    chart(directory/"weekly.svg", "Weekly completions", f"Three calendar weeks through {today}",
          s["weekly"], "Week beginning Monday", "#216e9b")
    chart(directory/"workload.svg", "Unfinished workload", f"Pending and in-progress tasks as of {today}",
          s["workload"], "Category", "#218474")
    print(f"Charts saved in {directory}")
