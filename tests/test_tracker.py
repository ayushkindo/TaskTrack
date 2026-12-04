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
        result = analyze(self.rows)
        self.assertEqual(result["total"], 5)
        self.assertEqual(result["percent"], 40)
        self.assertEqual(result["status"].to_dict(), {"Pending": 2, "In Progress": 1, "Completed": 2})
        self.assertEqual(result["priority"].tolist(), [2, 2, 1])
        self.assertEqual(result["completed_by_category"]["Academic"], 2)

    def test_empty(self):
        self.assertEqual(analyze([])["percent"], 0)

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
        self.rows[1] = edit(self.rows[1], status="Completed")
        self.assertEqual(analyze(self.rows)["percent"], 60)
        self.rows[1] = edit(self.rows[1], status="Pending")
        self.assertIsNone(self.rows[1]["completed_at"])
        self.assertEqual(analyze(self.rows)["percent"], 40)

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
            _, output = self.session(path, ["1","Practice scales","Piano","Personal","Low","2026-12-02","Completed",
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
            self.assertIn("Complete Python assignment", output)
            self.assertEqual(load(path), self.rows)
