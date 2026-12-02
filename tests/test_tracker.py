import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from io import StringIO

from main import run
from reports import analyze
from storage import load, save
from tasks import create, edit, overdue

REFERENCE = date(2026, 12, 2)
SAMPLE = Path(__file__).resolve().parents[1] / "samples" / "tasks.json"


class TaskTests(unittest.TestCase):
    def setUp(self):
        self.rows = load(SAMPLE)

    def test_sample_metrics(self):
        result = analyze(self.rows, REFERENCE)
        self.assertEqual((result["total"], result["done"], result["overdue"]), (12, 6, 2))
        self.assertEqual(list(result["weekly"].values()), [2, 0, 4])
        self.assertEqual(result["workload"], {"Study": 3, "Personal": 2, "Work": 1, "Other": 0})

    def test_empty(self):
        self.assertEqual(sum(analyze([], REFERENCE)["weekly"].values()), 0)

    def test_validation(self):
        for field, value in (("title", " "), ("due_date", "2026-02-30"),
                             ("category", "???"), ("priority", "Urgent"), ("status", "Unknown")):
            with self.subTest(field=field), self.assertRaises(ValueError):
                edit(self.rows[0], **{field: value})

    def test_due_today(self):
        task = create("Quiz", "Study", "High", REFERENCE.isoformat())
        self.assertFalse(overdue(task, REFERENCE))
        self.assertTrue(overdue(task, date(2026, 12, 3)))

    def test_complete_and_reopen(self):
        with patch("tasks.timestamp", return_value="2026-12-02T10:00:00"):
            self.rows[6] = edit(self.rows[6], status="Completed")
        result = analyze(self.rows, REFERENCE)
        self.assertEqual((result["done"], result["workload"]["Study"]), (7, 2))
        self.assertEqual(list(result["weekly"].values()), [2, 0, 5])
        self.rows[6] = edit(self.rows[6], status="Pending")
        self.assertIsNone(self.rows[6]["completed_at"])
        self.test_sample_metrics()

    def test_duplicate_titles_have_distinct_ids(self):
        a, b = [create("Quiz", "Study", "Medium", "2026-12-02") for _ in range(2)]
        self.assertNotEqual(a["id"], b["id"])

    def session(self, path, inputs):
        stream = StringIO()
        with patch("builtins.input", side_effect=inputs), patch("sys.stdout", stream):
            code = run(path, path.parent/"charts", False)
        return code, stream.getvalue()

    def test_missing_file_add_search_restart_delete(self):
        with TemporaryDirectory() as d:
            path = Path(d)/"tasks.json"
            self.assertEqual(load(path), [])
            _, output = self.session(path, ["1","Practice scales","Personal","Low","2026-12-02",
                                            "4","SCALES","0"])
            self.assertIn("Practice scales", output)
            uid = load(path)[0]["id"]
            _, output = self.session(path, ["3","wrong","3",uid,"n","5","0"])
            self.assertIn("Unknown task ID", output)
            self.assertIn("Practice scales", output)
            self.session(path, ["3",uid,"y","0"])
            self.assertEqual(load(path), [])

    def test_damaged_file_preserved(self):
        with TemporaryDirectory() as d:
            path = Path(d)/"tasks.json"
            path.write_text("{broken")
            self.assertEqual(self.session(path, [])[0], 1)
            self.assertEqual(path.read_text(), "{broken")

    def test_failed_save_preserves_previous_file(self):
        with TemporaryDirectory() as d:
            path = Path(d)/"tasks.json"
            save(path, self.rows)
            with patch.object(Path, "replace", side_effect=OSError("write failed")):
                _, output = self.session(path, ["3","T01","y","5","0"])
            self.assertIn("write failed", output)
            self.assertIn("Outline capstone", output)
            self.assertEqual(load(path), self.rows)
