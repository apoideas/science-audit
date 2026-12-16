from collections import Counter
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from scripts import atlas
from scripts.case_figures import inputs
from scripts.pollen import score


class AtlasTests(unittest.TestCase):
    def test_inventory(self):
        report = atlas.validate_sources()
        self.assertEqual(
            [report[k] for k in ("profiles", "findings", "serious", "bibliography")],
            [10, 32, 55, 385],
        )
        self.assertEqual(
            Counter(k.split(":")[0] for k in report["labels"]),
            dict(eq=8, tbl=6, fig=327, prop=1, **{"def": 1}),
        )

    def test_results_hierarchy(self):
        items = atlas.validate_sources()["navigation"]
        self.assertEqual(len(items), 378)
        self.assertEqual(sum(len(r["issues"]) for r in items), 434)
        self.assertEqual(len({r["doi"] for r in items}), 377)

    def test_reject_misplaced_sections_and_citations(self):
        original = Path.read_text
        for before, after, message in [
            ("## Mao et al.", "# Mao et al.", "hierarchy"),
            (
                "### Proportional standard deviations",
                "**Proportional standard deviations**",
                "Incomplete case review",
            ),
            ("[@e21]", "[@e43]", "E21 missing"),
        ]:
            with self.subTest(before=before):

                def modify(path, *args, **kwargs):
                    text = original(path, *args, **kwargs)
                    if path.name in ("06_mao.md", "16_register.md"):
                        return (
                            text.replace(before, after).replace(
                                "[@e259]", "[@e259] [@e21]"
                            )
                            if before == "[@e21]"
                            else text.replace(before, after)
                        )
                    return text

                with patch.object(Path, "read_text", modify):
                    with self.assertRaisesRegex(ValueError, message):
                        atlas.validate_sources()

    def test_omitted_finding_and_doi_drift(self):
        original = atlas.read
        for field, message in (
            ("findings", "Incomplete case review"),
            ("doi", "DOI mismatch"),
        ):
            with self.subTest(field=field):

                def corrupt(path):
                    data = original(path)
                    if path.name == "finding-index.json":
                        data["profiles"][0][field] = (
                            [] if field == "findings" else "wrong"
                        )
                    return data

                with patch.object(atlas, "read", side_effect=corrupt):
                    with self.assertRaisesRegex(ValueError, message):
                        atlas.validate_sources()

    def test_unlabelled_display(self):
        original = Path.read_text

        def modify(path, *args, **kwargs):
            text = original(path, *args, **kwargs)
            return text + "\n$$\nx=y\n$$\n" if path.name == "06_mao.md" else text

        with patch.object(Path, "read_text", modify):
            with self.assertRaisesRegex(ValueError, "Unnumbered display"):
                atlas.validate_sources()

    def test_diagnostics(self):
        data = inputs()
        self.assertEqual(data, json.loads(Path("docs/case-data.json").read_text()))
        self.assertEqual(data["bee"]["implied"], [24, 22, 23, 21, 24, 23])
        self.assertEqual(data["silkworm"]["p_values"], [0.05748, 0.00230])
        self.assertEqual(data["rice"]["shared"], "319856266")
        self.assertLess(data["cricket"]["upper"], data["cricket"]["lower"])
        self.assertEqual(data["pollen"]["matches"], 149)
        self.assertEqual(data["pollen"]["detections"], 154)
        self.assertEqual(
            score([("61.3", "1.226"), ("9.85", "0.99"), ("", "")], [2, 10, 1]), 2
        )
