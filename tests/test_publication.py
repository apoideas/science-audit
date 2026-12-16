import unittest
from unittest.mock import patch
from scripts import publication


class PublicationTests(unittest.TestCase):
    def test_catalogue_binding(self):
        records = publication.check_articles()
        self.assertEqual(len(records), 89)
        self.assertTrue(records["E876"]["pdf"])
        self.assertIsNone(records["M955"]["pdf"])

    def test_detect_altered_article(self):
        with patch.object(publication, "digest", return_value="changed"):
            with self.assertRaisesRegex(ValueError, "attribution or bytes"):
                publication.check_articles()

    def test_require_reviewed_dois(self):
        with patch.object(
            publication.atlas,
            "read",
            side_effect=[{}, {"profiles": [{"rank": "E1", "doi": "other"}]}],
        ):
            with self.assertRaisesRegex(ValueError, "inventory differs"):
                publication.check_articles()
