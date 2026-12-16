import unittest

from scripts.supplement import TARGET, check, records, paginate


class RegisterTests(unittest.TestCase):
    def test_register(self):
        self.assertEqual(
            check(TARGET, records()), {"papers": 2000, "minor_index": 313, "pages": 183}
        )

    def test_minor_index_targets(self):
        groups = records()
        pages, locations = paginate(groups)
        for tag, minor, rows in pages:
            if minor:
                for row in rows:
                    self.assertEqual(row["final_triage_tier"], "L2_minor")
                    page, _ = locations[tag, row["citation_rank"]]
                    cohort, index, main = pages[page - 1]
                    self.assertEqual(cohort, tag)
                    self.assertFalse(index)
                    self.assertIn(row, main)

    def test_doi_change_is_detected(self):
        groups = records()
        groups["E"][0]["doi"] = "10.0000/different"
        with self.assertRaisesRegex(ValueError, "Publisher links"):
            check(TARGET, groups)
