"""Regression tests for configurable analyses, including live release reconciliation."""

import csv
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from ento_audit.explore import Plan, analyze, normalize_doi, write_analysis

ROOT = Path(__file__).resolve().parents[1]


class AnalysisProfiles(unittest.TestCase):
    def test_default_and_minor(self):
        full, papers = analyze(ROOT / "configs/all.toml")
        self.assertEqual(len(papers), 2000)
        self.assertEqual(full["unique_dois"], 1996)
        self.assertEqual(len(full["shared_dois"]), 4)
        self.assertEqual(
            full["inputs"]["E"]["excluded_controls"],
            {"synthetic_control": 10, "retracted_control": 15},
        )
        self.assertEqual(
            full["inputs"]["M"]["excluded_controls"],
            {"synthetic_control": 5, "retracted_control": 3},
        )
        report, subset = analyze(ROOT / "configs/level3-minor.toml")
        self.assertEqual(
            [f"{p['cohort']}{p['citation_rank']}" for p in subset],
            ["E246", "E632", "E876", "M955"],
        )
        self.assertEqual(
            report["totals"], dict(empirical=2000, selected=4, fraction=0.002)
        )
        for group in report["groups"].values():
            self.assertEqual(sum(r["selected"] for r in group), 4)
            self.assertEqual(sum(r["empirical"] for r in group), 2000)

    def test_comparison_index(self):
        _, high = analyze(ROOT / "configs/level3-minor.toml")
        report, comparisons = analyze(ROOT / "configs/comparisons.toml")
        self.assertEqual(report["totals"]["selected"], 60)
        self.assertEqual([r["selected"] for r in report["groups"]["cohort"]], [30, 30])
        _, selected = analyze(ROOT / "configs/minor.toml")
        index = json.loads((ROOT / "docs/finding-index.json").read_text())["minor"]
        self.assertEqual(
            [(p["cohort"] + str(p["citation_rank"]), p["doi"]) for p in selected],
            [(r["rank"], r["doi"]) for r in index],
        )
        self.assertTrue(
            {p["doi"] for p in comparisons + high} <= {r["doi"] for r in index}
        )

    def test_invalid_settings(self):
        for opts in [
            {"group_by": ["journal", "journal"]},
            {"group_by": ["typo"]},
            {"block_width": False},
            {"block_width": 0},
            {"limit_per_cohort": 0},
            {"limit_per_cohort": True},
            {"filters": {"require_headline": "false"}},
            {"filters": {"level": [3]}},
            {"filters": {"tiers": ["L3"]}},
            {"filters": {"levels": [True]}},
            {"filters": {"levels": []}},
            {"filters": {"levels": [4]}},
            {"filters": {"rank_min": 10, "rank_max": 9}},
            {"filters": {"year_min": 2010, "year_max": 2009}},
            {"cohorts": {}},
            {"cohorts": {"Bad name": "file.json"}},
        ]:
            with self.subTest(opts=opts), self.assertRaises(ValueError):
                Plan.model_validate({"cohorts": {"A": "a.json"}, **opts})

    def test_doi_forms(self):
        for prefix in ("doi: ", "HTTPS://DX.DOI.ORG/", " https://doi.org/", ""):
            self.assertEqual(normalize_doi(prefix + "10.1234/Ab/c "), "10.1234/ab/c")
        for bad in ("SYNTH/example/10.1234/x", "10.1234/", "10.1234/x y"):
            with self.assertRaises(ValueError):
                normalize_doi(bad)


class RegistryFixtures(unittest.TestCase):
    def setUp(self):
        td = TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.root = Path(td.name)
        self.plan = self.root / "plan.toml"
        self.source = self.root / "source.json"
        self.output = self.root / "result"
        self.base = dict(
            cohort="library",
            citation_rank=8,
            doi="10.1234/ABC",
            title="First, trial",
            journal="Example",
            publication_year=2014,
            cited_by_count=0,
            final_triage_tier="clean",
            final_evidence_level=0,
            adjudicated_by="manual",
        )
        self.source.write_text(json.dumps([self.base]))
        self.plan.write_text('[cohorts]\nA="source.json"\n')

    def test_limit_after_headline_filter_and_sort(self):
        self.source.write_text(
            json.dumps(
                [
                    dict(
                        self.base,
                        citation_rank=i,
                        doi=f"10.1234/{i}",
                        top_finding_headline=title,
                    )
                    for i, title in [(8, "last"), (1, "  "), (2, None), (5, "first")]
                ]
            )
        )
        self.plan.write_text(
            "limit_per_cohort=1\n"
            + self.plan.read_text()
            + "[filters]\nrequire_headline=true\n"
        )
        report, selected = analyze(self.plan)
        self.assertEqual([p["citation_rank"] for p in selected], [5])
        self.assertEqual(report["totals"], dict(empirical=4, selected=1, fraction=0.25))

    def test_ranges_blocks_and_overlap(self):
        other = self.root / "other.json"
        other.write_text(
            json.dumps(
                [
                    dict(
                        self.base, cohort="library2", doi="10.1234/x", citation_rank=9
                    ),
                    dict(
                        self.base,
                        cohort="library2",
                        doi="https://doi.org/10.1234/abc",
                        citation_rank=7,
                    ),
                    dict(
                        self.base,
                        cohort="library2",
                        doi="10.1234/y",
                        citation_rank=6,
                        publication_year=2013,
                    ),
                ]
            )
        )
        self.plan.write_text("""block_width=4
group_by=["rank_block","journal"]
[cohorts]
A="source.json"
B="other.json"
[filters]
rank_min=6
rank_max=8
year_min=2014
year_max=2014
""")
        report, papers = analyze(self.plan)
        self.assertEqual([r["citation_rank"] for r in papers], [8, 7])
        self.assertEqual(
            report["groups"]["rank_block"],
            [
                dict(value=5, empirical=3, selected=2, fraction=2 / 3),
                dict(value=9, empirical=1, selected=0, fraction=0),
            ],
        )
        self.assertEqual(len(report["shared_dois"]["10.1234/abc"]), 2)

    def test_reject_malformed_before_selection(self):
        self.plan.write_text(self.plan.read_text() + "[filters]\nyear_min=2020\n")
        for override in (
            {"doi": "doi:10.1234/abc"},
            {"citation_rank": 8},
            {"cohort": "other"},
            {"cohort": "retracted_control"},
            {"publication_year": False},
            {"final_evidence_level": 4},
            {"final_triage_tier": "other"},
        ):
            row = {**self.base, "doi": "10.1234/test", "citation_rank": 10, **override}
            self.source.write_text(json.dumps([self.base, row]))
            with self.subTest(override=override), self.assertRaises(ValueError):
                analyze(self.plan)

    def test_roundtrip_and_empty_selection(self):
        first = write_analysis(self.plan, self.output)
        table = self.output / "papers.csv"
        report = self.output / "analysis.json"
        self.assertEqual(
            first["config_sha256"], sha256(self.plan.read_bytes()).hexdigest()
        )
        self.assertEqual(
            first["inputs"]["A"]["sha256"], sha256(self.source.read_bytes()).hexdigest()
        )
        self.assertEqual(
            first["papers_csv_sha256"], sha256(table.read_bytes()).hexdigest()
        )
        self.assertEqual(json.loads(report.read_bytes()), first)
        self.assertEqual(
            list(csv.DictReader(table.read_text().splitlines()))[0]["title"],
            "First, trial",
        )
        original = report.read_bytes()
        write_analysis(self.plan, self.output)
        self.assertEqual(original, report.read_bytes())
        self.plan.write_text(self.plan.read_text() + "[filters]\nrank_max=7\n")
        empty = write_analysis(self.plan, self.output)
        self.assertEqual(empty["totals"], dict(empirical=1, selected=0, fraction=0))
        self.assertEqual(len(table.read_text().splitlines()), 1)

    def test_repeated_input_or_destination_conflict(self):
        self.plan.write_text(self.plan.read_text() + 'B="source.json"\n')
        with self.assertRaisesRegex(ValueError, "duplicate registry"):
            analyze(self.plan)
        self.source.rename(self.root / "analysis.json")
        self.plan.write_text('[cohorts]\nA="analysis.json"\n')
        with self.assertRaisesRegex(ValueError, "replace an input"):
            write_analysis(self.plan, self.root)
