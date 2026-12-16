import ast
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from ento_audit import release
from ento_audit.checks.stats_forensics import run_p_clustering_check, run_statcheck
from ento_audit.v3 import integrity
from ento_audit.v3.prepare_and_tier0_v3 import prepare_split_tier2_queues

ROOT = Path(__file__).resolve().parents[1]


class ReleaseTests(unittest.TestCase):
    def test_snapshot(self):
        report = release.summary(ROOT / "audits")
        self.assertEqual(report, json.loads((ROOT / "docs/summary.json").read_text()))
        self.assertEqual(report["distinct_dois"], 1996)
        self.assertEqual(report["synthetic_l3"], 12)

    def test_digest(self):
        record = {"paper": "α"}
        record["evidence_sha256"] = release.evidence_digest(record)
        self.assertEqual(release.evidence_digest(record), record["evidence_sha256"])
        record["paper"] = "β"
        self.assertNotEqual(release.evidence_digest(record), record["evidence_sha256"])

    def test_csv_drift(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / next(iter(release.COHORTS))
            path.mkdir()
            for filename in ("registry.json", "registry.csv"):
                data = (ROOT / "audits" / path.name / filename).read_bytes()
                if filename.endswith(".csv"):
                    data = data.replace(b"2102", b"2103", 1)
                (path / filename).write_bytes(data)
            with self.assertRaisesRegex(ValueError, "CSV differs"):
                release.check_cohort(path)

    def test_scripts(self):
        paths = list((ROOT / "audits").glob("*/l3_cases/*/verify.py"))
        self.assertEqual(len(paths), 6)
        for path in paths:
            prefix = "ento" if path.parents[2].name.startswith("ento") else "ns"
            template = (
                ROOT
                / "src/ento_audit/v3/verifiers"
                / f"{prefix}_{path.parent.name[:2]}.py"
            )
            self.assertEqual(path.read_bytes(), template.read_bytes())
            subprocess.run(
                [sys.executable, str(path)], capture_output=True, check=True, timeout=60
            )


class PipelineTests(unittest.TestCase):
    def test_harness_syntax(self):
        for path in (ROOT / "workflows/v3").glob("*.py"):
            compile(
                path.read_text(),
                str(path),
                "exec",
                flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT,
            )

    def test_statcheck(self):
        for literal, expected in [
            ("0.5 × 10^−3", 0.0005),
            ("2 x 10^-3", 0.002),
            ("2e-3", 0.002),
            (".02", 0.02),
        ]:
            result = run_statcheck(f"t(12) = 0.1, p = {literal}")
            self.assertEqual(result["details"][0]["reported_p"], expected)
        self.assertEqual(
            run_statcheck("t(12) = 0.1, p = 2.2")["total_stats_checked"], 0
        )
        self.assertEqual(
            run_p_clustering_check("p = .045 × 10^-2 and p = 4.6e-2")["p_040_to_049"], 1
        )

    def test_identity(self):
        row = {"opaque_id": "X"}
        with self.assertRaises(ValueError):
            integrity.index([row, row], "T0")
        with self.assertRaises(ValueError):
            integrity.index([row], "T1", "triage_tier")
        with self.assertRaises(ValueError):
            integrity.require_ids([], ["X"], "T1")
        with self.assertRaises(ValueError):
            integrity.checked_result(row, "Y")

    def test_lock(self):
        rows = [{"doi": "ABC"}, {"doi": "def"}]
        integrity.require_locked(rows, {"abc", "def"}, 2)
        with self.assertRaises(ValueError):
            integrity.require_locked(rows, {"abc"}, 2)
        with self.assertRaises(ValueError):
            integrity.require_locked(rows * 2, {"abc", "def"}, 4)

    def test_replaced_paper(self):
        rows = [{"doi": "a", "citation_rank": 1}, {"doi": "b", "citation_rank": 2}]
        integrity.check_ranked_release(rows, rows, 2)
        with self.assertRaises(ValueError):
            integrity.check_ranked_release(rows[::-1], rows, 2)
        with self.assertRaises(ValueError):
            integrity.empirical_by_doi(rows + [{"doi": " A "}])

    def test_missing_sample(self):
        queue = {"total_papers": 1, "queue_2a_flash": [], "queue_2b_pro": []}
        with self.assertRaisesRegex(ValueError, "calibration"):
            integrity.validate_queues(
                queue, {"X": {"triage_tier": "clean"}}, {}, {}, {"X": {}}
            )

    def test_escalations(self):
        queue = {
            "total_papers": 1,
            "queue_2a_flash_count": 1,
            "queue_2b_pro_count": 0,
            "skipped_minor_clean": 0,
            "queue_2a_flash": [
                {
                    "opaque_id": "X",
                    "tier1_triage": "clean",
                    "packet_path": "p",
                    "text_path": "t",
                }
            ],
            "queue_2b_pro": [],
        }
        first = {"X": {"triage_tier": "clean"}}
        flash = {"X": {"final_triage_tier": "L3_misconduct"}}
        with self.assertRaises(ValueError):
            integrity.validate_queues(
                queue, first, {}, {}, {"X": {"packet_path": "p", "text_path": "t"}}
            )
        with self.assertRaises(ValueError):
            integrity.validate_queues(
                queue, first, flash, {}, {"X": {"packet_path": "p", "text_path": "t"}}
            )
        integrity.validate_queues(
            queue,
            first,
            flash,
            {"X": {}},
            {"X": {"packet_path": "p", "text_path": "t"}},
        )

    def test_omitted_mandatory_review(self):
        queue = {"total_papers": 1, "queue_2a_flash": [], "queue_2b_pro": []}
        with self.assertRaisesRegex(ValueError, "mandatory"):
            integrity.validate_queues(
                queue, {"X": {"triage_tier": "L3_misconduct"}}, {}, {}, {"X": {}}
            )

    def test_checkpoint_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            figure = Path(tmp) / "image.png"

            def key(prompt="p"):
                return integrity.checkpoint_path(
                    Path(tmp),
                    {"opaque_id": "X", "selective_figures": [str(figure)]},
                    prompt,
                    {},
                    "flash",
                )

            figure.write_bytes(b"a")
            old = key()
            self.assertNotEqual(old, key("q"))
            figure.write_bytes(b"b")
            self.assertNotEqual(old, key())

    def test_photo_routing_and_refresh(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "processed").mkdir()
            oid = {"opaque_id": "X"}

            def write(name, doc):
                (root / name).write_text(json.dumps(doc))

            write("blind_manifest.json", [dict(oid, local_dir=tmp)])
            write("tier1_results.json", [dict(oid, triage_tier="clean")])
            for i in (1, 2):
                image = root / "processed" / f"main_img{i}.png"
                image.touch()
                paper = dict(
                    oid,
                    packet_path="p",
                    text_path="t",
                    tier0_flags=["subpanel_photo_dup:1"],
                    subpanel_photo_duplicates=[
                        dict(img_a=image.name, img_b=image.name)
                    ],
                )
                write("tier0_v4_summary.json", {"papers": [paper]})
                prepare_split_tier2_queues(root, root)
                queue = json.loads((root / "tier2_queue.json").read_text())
                self.assertEqual(
                    Path(queue["queue_2b_pro"][0]["selective_figures"][0]).resolve(),
                    image.resolve(),
                )
