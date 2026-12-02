# TaskTrack capstone report

## 1. Design and planning

A student needs to choose the next task, locate an existing assignment, and see whether completions are keeping up with outstanding work. TaskTrack connects these activities through a local menu and one JSON list.

**Workflow:** Open file → display or search tasks → add, update or delete → validate → save → return to menu. The report option reads the current saved records, groups them with Pandas, and writes two browser-readable charts.

| Field | Design decision |
|---|---|
| id, title | Stable unique identifier permits repeated titles. A title must contain visible text. |
| category | Study, Work, Personal and Other group commitments by area. Each task counts once. |
| priority, due_date | Within unfinished tasks, earliest due date comes first. High, Medium and Low break date ties. Due dates use YYYY-MM-DD. |
| status | Pending, In Progress or Completed. Completed tasks appear last. |
| created_at, completed_at | Local timestamps record creation and completion. Reopening clears completion, so the report reflects current status. |

## 2. Implementation and storage

The menu calls shared task rules for edits and storage validation. A successful edit replaces the JSON file via a temporary file in the same directory. The application adopts the edited list only after saving succeeds. The demo trace records adding and searching for “Practice piano”, restarting, deleting it and completing T07.

## 3. Results on 2 December 2026

| Measure | Before completing T07 | After completing T07 |
|---|---:|---:|
| Completed / total | 6 / 12 | 7 / 12 |
| Completion rate | 50.0% | 58.3% |
| Overdue unfinished tasks | 2 | 1 |
| Study tasks still open | 3 | 2 |
| Completions in weeks starting Nov 16, Nov 23, Nov 30 | 2, 0, 4 | 2, 0, 5 |

The empty middle week remains visible. The final week includes only Monday through Wednesday, so comparing it with a full week requires care. Before the update, Study accounted for half of the six unfinished tasks. Completing T07 put Study and Personal level at two each. The fictional records illustrate changes in task counts. They contain no time or effort measurements.

## 4. Verification

| Input or scenario | Expected outcome | Observed |
|---|---|---|
| Fixed 12-record sample | Counts match the baseline above | Pass |
| Empty list | Weekly counts all zero | Pass |
| Blank title, impossible date, unknown category, priority or status | Reject edit | Pass |
| Unfinished item due today | First flagged overdue tomorrow | Pass |
| Complete and reopen T07 | Increase weekly count then restore baseline | Pass |
| Two tasks with the same title | Different IDs | Pass |
| Missing file, add, search, restart, unknown ID, cancel and confirm deletion | Correct record persists until confirmed deletion | Pass |
| Malformed JSON at startup | Report error and preserve bytes | Pass |
| Simulated save failure during deletion | Display original record and preserve file | Pass |

See evidence/tests.txt for the test runner output and evidence/demo.txt for the menu transcript.

## 5. Demonstration and scope

Open the paired charts under evidence/before and evidence/after to compare the two states. Follow the README to repeat the demonstration. The application supports one local user and one active session per file. Completion history follows the current task records, so deletion removes a task from historical counts and reopening removes its previous completion.
