from copy import deepcopy
import json
from pathlib import Path
import unittest

from ento_audit.fulltext import interval, ledger, probabilities, validate


class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = ledger()
        cls.articles = json.loads(Path("docs/publication/articles.json").read_text())
        cls.questions = json.loads(Path("docs/minor-issues.json").read_text())

    def test_complete_register(self):
        self.assertEqual(len(self.data), 313)
        self.assertEqual(sum(len(r["issues"]) for r in self.data.values()), 347)
        self.assertEqual(self.data["E834"]["source"]["version"], "supplementOnly")
        self.assertEqual(self.data["E834"]["issues"][0]["status"], "unresolved")
        self.assertEqual(
            self.data["E2"]["source"]["sha256"], self.data["M386"]["source"]["sha256"]
        )

    def test_reject_invalid_record(self):
        for field, value in [
            ("locator", 0),
            ("locator", 50000),
            ("issue", "another question"),
            ("status", "guilty"),
            ("note", " "),
        ]:
            with self.subTest(field=field):
                entries = deepcopy(self.data)
                entries["E142"]["issues"][0][field] = value
                with self.assertRaises(ValueError):
                    validate(entries, self.articles, self.questions)
        entries = deepcopy(self.data)
        entries["E142"]["source"]["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "archive mismatch"):
            validate(entries, self.articles, self.questions)

    def test_rounding_and_tails(self):
        self.assertEqual(interval("1.10"), (1.095, 1.105))
        summary = probabilities(self.data)
        self.assertEqual((summary["disjoint"], summary["opposite_sides"]), (13, 10))
        rows = {t["rank"]: t for t in summary["tests"]}
        self.assertAlmostEqual(rows["E236"]["upper_tail"], 0.29549, places=5)
        self.assertFalse(rows["E636"]["opposite_sides"])
        for row in rows.values():
            self.assertLess(row["bounds"][0], row["upper_tail"])
            self.assertLess(row["upper_tail"], row["bounds"][1])
