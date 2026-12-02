# TaskTrack

TaskTrack is a single-user command-line productivity tracker. Manage tasks and generate reports from the same JSON file in one application.

## Run

Extract the ZIP, open a terminal inside TaskTrack, and use Python 3.12. Create a virtual environment with `python -m venv .venv`. Activate it with `source .venv/bin/activate` on macOS/Linux or `.venv\Scripts\activate.bat` in Windows Command Prompt. Then run:

```sh
python -m pip install -r requirements.txt
python main.py --sample
```

The sample flag copies 12 fictional records into a new data file on first launch. Existing records are preserved. For a separate empty tracker, run `python main.py --data data/personal.json`. Use one session per data file. Paths are relative to the current directory.

## Demonstrate the project

1. Choose **5 Display**. Look at task T07, “Prepare lab notes”.
2. Choose **6 Report**. Open charts/weekly.svg and charts/workload.svg in a browser.
3. Choose **2 Update**, enter T07, press Enter for the first four fields, and type **Completed** at the status prompt.
4. Choose **6 Report** again. Completion rises from 6/12 to 7/12. Study's unfinished count falls from 3 to 2. The reports are regenerated on each run.
5. Choose **0 Exit**, restart with the same data path, and display the saved record.

Use **1 Add**, **3 Delete**, and **4 Search** to manage other tasks. Search matches any part of a title or category, ignoring case. Copy the full ID from Display for updates and deletion. Category, priority and status use the spelling shown in the prompts.

The sample is dated around 2 December 2026. Weekly results cover the current week through today and the two preceding Monday–Sunday weeks. Later runs show the corresponding later window. The evidence folder preserves the original demonstration.

## Files and verification

| File or directory | Purpose |
|---|---|
| main.py | One entry point, menu, validation feedback and save flow |
| tasks.py | Task fields, priority order and status transitions |
| storage.py | JSON validation and single-file atomic replacement |
| reports.py | Pandas summaries and ReportLab SVG charts |
| samples/tasks.json | Reusable sample records |
| tests/test_tracker.py | Automated checks |
| evidence/ | Actual demo trace, test output, charts before and after completion |
| REPORT.md | Design, test outcomes, interpretation and limitations |

Run `python -m unittest discover -s tests -v` from this directory. Tests use temporary data files.
