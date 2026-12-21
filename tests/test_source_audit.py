import csv
import re
import unittest
from pathlib import Path

FOLDER = Path(__file__).parents[1] / "experiments" / "source_audit"
MARKS = {"met", "not met", "unknown", "on request"}


class SourceAuditTables(unittest.TestCase):
    def test_marks_are_complete_and_hold_no_personal_data(self):
        tables = [p for p in FOLDER.glob("*.csv") if "registry" not in p.stem]
        self.assertTrue(tables)
        for path in tables:
            text = path.read_text(encoding="utf-8")
            self.assertIsNone(re.search(r"[\w.+-]+@[\w-]+\.\w|\bUC[\w-]{22}\b", text), path.name)
            for row in csv.DictReader(text.splitlines()):
                with self.subTest(row["name"]):
                    needs = [row["S1_licence_basis"], row["S2"], row["S3"], row["S4"]]
                    tests = [v for k, v in row.items() if re.fullmatch(r"[GK]\d", k)]
                    self.assertLessEqual({row["S1"], *needs}, MARKS)
                    self.assertEqual(len(tests), 4)
                    self.assertLessEqual(set(tests), {"could", "cannot", "unknown"})
                    if "could" in tests:
                        self.assertLessEqual(set(needs), {"met", "on request"})
                    self.assertTrue(row["link"].startswith("https://"))


if __name__ == "__main__":
    unittest.main()
