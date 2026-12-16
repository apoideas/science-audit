import json
from pathlib import Path
import unittest

from ento_audit.analysis import EXPECTED_LEVEL, combine, rank_profile, split_control
from ento_audit.phase1_gate_and_lock import (
    build_zero_truncation_blinded_text,
    inject_synthetic_perturbation,
)
from ento_audit.release import summary
from scripts.worked_example import calculate
from scripts.check_manuscript import check_graphics, verify_manifest


class AnalysisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = summary(Path("audits"))
        cls.data = cls.report["pooled"]

    def test_conservation(self):
        self.assertEqual(
            self.data["empirical"] + self.data["controls"], self.data["rows"]
        )
        for key in ("by_stage", "by_level"):
            for tier, n in self.data["tier_totals"].items():
                self.assertEqual(
                    sum(row.get(tier, 0) for row in self.data[key].values()), n
                )
        self.assertEqual(
            self.data["by_level"]["3"],
            {"L2_minor": 4, "L2_serious": 23, "L3_misconduct": 10},
        )
        self.assertEqual(
            self.data["level_three_by_stage"]["Tier2A_Flash"],
            {"L2_minor": 4, "L2_serious": 23},
        )

    def test_targets(self):
        self.assertEqual(self.data["triage_matches"], 15)
        self.assertEqual(self.data["level_matches"], 14)
        self.assertEqual(self.data["distinct_donors"], 15)
        self.assertEqual(self.data["donors_in_empirical"], 0)
        for kind, target in EXPECTED_LEVEL.items():
            self.assertEqual(self.data["challenges"][kind]["runs"], 3)
            self.assertEqual(
                inject_synthetic_perturbation("", kind)[1]["expected_level"], target
            )
        with self.assertRaises(ValueError):
            inject_synthetic_perturbation("", "not-a-control")

    def test_minor_l2_matches_level_two(self):
        import copy

        groups = copy.deepcopy(self.report["cohorts"])
        control = next(iter(groups.values()))["challenges"][
            "invalid_yates_chi2_reversal"
        ][0]
        control["tier"] = "L2_minor"
        self.assertEqual(combine(groups, set())["triage_matches"], 15)
        control["tier"] = "clean"
        self.assertEqual(combine(groups, set())["triage_matches"], 14)

    def test_donor_identity(self):
        kind, doi = split_control("SYNTH/grim_impossible_pct/10.123/AB/CD")
        self.assertEqual(doi, "10.123/ab/cd")
        self.assertNotIn(
            "10.123", build_zero_truncation_blinded_text("Source 10.123/AB/CD", "", doi)
        )
        with self.assertRaises(ValueError):
            split_control("SYNTH/" + kind + "/invalid")

    def test_block_boundary(self):
        rows = [dict(cited_by_count=5, final_triage_tier="clean") for _ in range(101)]
        rows[-1]["final_triage_tier"] = "L3_misconduct"
        a, b = rank_profile(rows)
        self.assertTrue(a["split_tie"])
        self.assertEqual((b["first"], b["last"], b["l3"]), (101, 101, 1))
        self.assertFalse(b["split_tie"])

    def test_example(self):
        text, _ = inject_synthetic_perturbation("", "grim_impossible_pct")
        self.assertEqual(
            calculate(text), json.loads(Path("docs/worked-example.json").read_text())
        )
        self.assertFalse(calculate(text)["feasible"])
        self.assertTrue(calculate(text.replace("47.4%", "45.9%"))["feasible"])
        self.assertEqual(calculate(text)["two_sided_p"], 0.1645)
        with self.assertRaises(ValueError):
            calculate("not the challenge")

    def test_stale_page_check(self):
        import hashlib
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            directory = root / "output/reports"
            directory.mkdir(parents=True)
            page = directory / "page_checks.json"
            page.write_text("{}")
            record = {
                "path": page.relative_to(root).as_posix(),
                "sha256": hashlib.sha256(page.read_bytes()).hexdigest(),
            }
            (directory / "artifact_manifest.json").write_text(
                json.dumps({"entries": [record]})
            )
            verify_manifest(root)
            page.write_text("changed")
            with self.assertRaisesRegex(ValueError, "changed after validation"):
                verify_manifest(root)

    def test_figures(self):
        check_graphics()
