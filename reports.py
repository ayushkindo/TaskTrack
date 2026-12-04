"""Count tasks with Pandas and draw four charts with Matplotlib."""
import pandas as pd
from tasks import PRIORITIES, STATUSES


def analyze(tasks):
    table = pd.DataFrame(tasks, columns=["category", "priority", "status", "completed_at"])
    done = table[table["status"] == "Completed"]
    categories = table["category"].value_counts().sort_index()
    return {
        "total": len(table),
        "percent": 100 * len(done) / len(table) if len(table) else 0,
        "status": table["status"].value_counts().reindex(STATUSES, fill_value=0),
        "priority": table["priority"].value_counts().reindex(PRIORITIES, fill_value=0),
        "category": categories,
        "completed_by_category": done["category"].value_counts().reindex(categories.index, fill_value=0),
        "dates": done["completed_at"].str.slice(0, 10).value_counts().sort_index(),
    }


def report(tasks):
    counts = analyze(tasks)
    print("PRODUCTIVITY REPORT")
    print("Total tasks:", counts["total"])
    for status, number in counts["status"].items():
        print(f"{status}: {number}")
    print(f"Completion percentage: {counts['percent']:.0f}%")
    for label, key in [("All tasks by category", "category"),
                       ("Completed by category", "completed_by_category"),
                       ("Priority", "priority")]:
        values = [f"{name} {number}" for name, number in counts[key].items()]
        print(label + ": " + (", ".join(values) or "No tasks"))


def charts(tasks, directory):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    counts = analyze(tasks)
    figure, axes = plt.subplots(2, 2, figsize=(10, 7), layout="constrained")
    status, category, priority, trend = axes.flat
    status.set_title("Task status")
    positive = counts["status"][counts["status"] > 0]
    if len(positive):
        status.pie(positive, labels=positive.index, autopct="%1.0f%%",
                   colors=["#96cef0", "#edbd68", "#77c7a1"])
    else:
        status.text(0.5, 0.5, "No tasks yet", ha="center")
    for axis, key, heading in [(category, "category", "Tasks by category"),
                                (priority, "priority", "Tasks by priority")]:
        data = counts[key]
        bars = axis.bar(data.index, data.values, color="#3977a0")
        axis.bar_label(bars)
        axis.set(title=heading, ylabel="Tasks")
        axis.yaxis.get_major_locator().set_params(integer=True)
    daily = counts["dates"]
    if len(daily):
        dates = pd.to_datetime(daily.index)
        trend.step(dates, daily.cumsum(), where="post", color="#21785f")
        trend.plot(dates, daily.cumsum(), "o", color="#21785f")
        from matplotlib.dates import AutoDateLocator, ConciseDateFormatter
        locator = AutoDateLocator(minticks=2, maxticks=4, interval_multiples=False)
        trend.xaxis.set_major_locator(locator)
        trend.xaxis.set_major_formatter(ConciseDateFormatter(locator))
    else:
        trend.text(0.5, 0.5, "No completions yet", transform=trend.transAxes, ha="center")
    trend.set(title="Task completions over time", xlabel="Completion date", ylabel="Total completed", ylim=(0, None))
    trend.yaxis.get_major_locator().set_params(integer=True)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "productivity.png"
    try:
        figure.savefig(path, dpi=125)
    finally:
        plt.close(figure)
    print("Charts saved to", path)
