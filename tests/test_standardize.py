import json
from pathlib import Path
import unittest
from ento_audit.standardize import compare, run


class StandardizationTests(unittest.TestCase):
    def test_balanced_rates_despite_unequal_mix(self):
        # Both cohorts have 100% in the early year and 0% in the late year.
        rows = [
            dict(cohort=c, publication_year=y, final_triage_tier=t)
            for c, y, t, n in [
                ("A", 1, "L2_serious", 3),
                ("B", 1, "L2_serious", 1),
                ("A", 2, "clean", 1),
                ("B", 2, "clean", 3),
                ("B", 3, "clean", 1),
            ]
            for _ in range(n)
        ]
        r = compare(rows, ["A", "B"], ["L2_serious"])
        self.assertEqual(r["excluded"], {"A": 0, "B": 1})
        self.assertEqual(r["common_support"]["gap_pp"], 50)
        self.assertEqual(r["standardized"]["gap_pp"], 0)
        self.assertEqual(r["range_pp"], [0, 0])
        self.assertIsNone(compare(rows[:4], ["A", "B"], ["clean"])["range_pp"])

    def test_invalid_comparisons(self):
        for names, tiers in [
            (["E", "M"], ["clean"]),
            (["E", "E"], ["clean"]),
            (["E", "M"], ["unknown"]),
        ]:
            with self.assertRaises(ValueError):
                compare([], names, tiers)

    def test_published_comparison(self):
        report = run(
            Path("configs/all.toml"),
            "publication_year",
            ["L2_serious", "L3_misconduct"],
        )
        self.assertEqual(report, json.loads(Path("docs/standardized.json").read_text()))
        d = report["comparison"]
        self.assertEqual(d["standardized"]["gap_pp"], 4.474)
        self.assertEqual(d["range_pp"], [4.181, 4.804])
        self.assertEqual(sum(s["pooled_count"] for s in d["strata"]), 1994)
