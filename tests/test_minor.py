import unittest
from pathlib import Path
from unittest.mock import patch

from ento_audit.analysis import ROUTES
from ento_audit.minor import census
from scripts import minor_sections, check_manuscript


class MinorTests(unittest.TestCase):
    def test_complete_selection(self):
        report = census()
        self.assertEqual((report["selected"], report["unique_dois"]), (313, 312))
        self.assertEqual(
            (report["with_headline"], report["without_headline"]), (220, 93)
        )
        self.assertEqual([report["stages"][s] for s in ROUTES], [93, 200, 20])
        rows = report["contexts"]
        self.assertEqual(rows["E2"]["doi"], rows["M386"]["doi"])
        for key, row in rows.items():
            with self.subTest(rank=key):
                self.assertEqual(
                    row["source_field"] == "executive_summary",
                    row["stage"] == ROUTES[0],
                )
                self.assertEqual(
                    sum(map(sum, row["matrix"])), 201 if key.startswith("E") else 112
                )
                self.assertGreater(
                    row["matrix"][ROUTES.index(row["stage"])][row["level"]], 0
                )

    def test_reference_group_independent_of_filters(self):
        row = census(Path("configs/comparisons.toml"))["contexts"]["E2"]
        self.assertEqual((row["peer_count"], row["peer_median"]), (96, 229.5))
        self.assertEqual(sum(map(sum, row["matrix"])), 30)

    def test_generated_sources(self):
        minor_sections.generate(check=True)
        original = Path.read_text

        def stale(path, *args, **kwargs):
            data = original(path, *args, **kwargs)
            return data + "edited" if path.name == "22_minor_ento.md" else data

        with (
            patch.object(Path, "read_text", stale),
            self.assertRaisesRegex(ValueError, "Stale generated source"),
        ):
            minor_sections.generate(check=True)

    def test_stale_figure_input(self):
        with (
            patch("ento_audit.minor.fingerprint", return_value="changed"),
            self.assertRaisesRegex(ValueError, "Stale context graphic for E2"),
        ):
            check_manuscript.check_minor_graphics()
