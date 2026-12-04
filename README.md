# TaskTrack
A first-semester BCA Python project for planning daily tasks and checking progress.

## Run
Use Python 3.12. From the folder containing main.py, run:

    python -m pip install -r requirements.txt
    python main.py --sample

The first run copies five example tasks into data/tasks.json. Later sessions open your saved tasks. For a separate blank list, run `python main.py --data my_tasks.json`. Use one session per file.

## Try it
1. Enter 5 to list the records and their IDs.
2. Enter 6 for the report. The sample starts with five tasks and two completed (40%).
3. Enter 2 and select T02. Keep each detail by pressing Enter and change its status to Completed.
4. Enter 6 again. Three of five tasks are now completed (60%).
5. Enter 7 and open charts/productivity.png to see the four charts. Enter 0 to exit.

Use 1 to add, 3 to delete and 4 to search. Type choices as shown at the prompts. Priority orders tasks with the same deadline. Each task has one status: Pending (not started), In Progress (started) or Completed (finished).

## Files
- main.py handles the menu. tasks.py checks task details, and storage.py reads and writes JSON.
- reports.py uses Pandas to count tasks and Matplotlib to draw the charts.
- samples/tasks.json contains the five fictional records. The evidence folder contains the sample charts, a terminal screenshot, a demo transcript and test results.
- [Read the illustrated project report](TaskTrack-Capstone-Report.pdf) or [short summary](REPORT.md).

Run the tests with `python -m unittest discover -s tests -v`.
