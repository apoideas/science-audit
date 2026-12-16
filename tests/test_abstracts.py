"""The opening artwork must stay tied to the published screening entries."""

import unittest
from pathlib import Path
import json
import pymupdf
from scripts import abstracts
from scripts.check_manuscript import normalize, PAPER_PAGES


class AbstractTests(unittest.TestCase):
    def test_rank_map(self):
        with pymupdf.open(abstracts.ART) as doc:
            cells = [
                d
                for d in doc[1].get_drawings()
                if abs(d["rect"].width - 4.55) < 0.01
                and abs(d["rect"].height - 9) < 0.01
            ]
        self.assertEqual(len(cells), 2000)
        for cohort, slug in enumerate(abstracts.COHORTS):
            rows = json.loads((Path("audits") / slug / "registry.json").read_text())
            for r in rows:
                if r["citation_rank"]:
                    index = 1000 * cohort + r["citation_rank"] - 1
                    color = abstracts.BANDS[
                        abstracts.KEYS.index(r["final_triage_tier"])
                    ]
                    self.assertEqual(
                        bytes(round(255 * v) for v in cells[index]["fill"]),
                        bytes.fromhex(color),
                    )

    def test_vector_abstracts(self):
        abstracts.check()
        with pymupdf.open(abstracts.ART) as doc:
            for p, title in zip(doc, abstracts.HEADINGS, strict=True):
                self.assertIn(normalize(title), normalize(p.get_text()))
                self.assertGreater(len(p.get_drawings()), 10)
                self.assertGreater(len(p.get_text("words")), 100)
                self.assertEqual(p.get_images(), [])
            self.assertIn("0.01615", doc[5].get_text())
            self.assertIn("1,996", doc[0].get_text())
        self.assertEqual(PAPER_PAGES["E815 — Tian et al."], 112)
