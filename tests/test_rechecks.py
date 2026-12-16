import unittest
from ento_audit.fulltext import reviews
from ento_audit.rechecks import report, tail
from scripts.register import register


class ReferralTests(unittest.TestCase):
    def test_evidence(self):
        data = report()
        self.assertEqual(len(reviews()), 378)
        self.assertEqual(sum(data["status"].values()), 434)
        self.assertEqual(data["status"]["unresolved"], 24)
        self.assertEqual(data["supplemental_checks"], 51)
        self.assertEqual(data["area"]["total"], 19875)
        self.assertAlmostEqual(data["M311"][2]["p"], 0.05172, places=5)
        self.assertAlmostEqual(data["E987"][2]["p"], 0.30939, places=5)
        self.assertEqual(data["area"]["unit_spacing"], 890)
        self.assertAlmostEqual(tail("Chi-square", [1.47, 6]), 0.96146, places=4)
        self.assertAlmostEqual(tail("Minimum rank p", [3, 3]), 0.1)
        with self.assertRaises(ValueError):
            tail("Pearson", [0.5, 2])

    def test_panel_transfer(self):
        result = register("docs/publication/sources/E946.pdf")
        self.assertAlmostEqual(result["held_out_r"], 0.930, places=3)
        for j, row in enumerate(result["strip_r"]):
            self.assertGreater(row[j], 0.9)
            self.assertLess(max(v for i, v in enumerate(row) if i != j), 0.2)
