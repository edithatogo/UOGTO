import os
import sys
import unittest
from unittest import mock


sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from scripts.maintenance import check_doi_status, release_metadata


class TestDoiStatus(unittest.TestCase):
    def setUp(self):
        candidate_dois = mock.patch.object(release_metadata, "current_release_dois", return_value=[])
        candidate_dois.start()
        self.addCleanup(candidate_dois.stop)

    def test_current_release_does_not_inherit_historical_doi(self):
        dois = check_doi_status.check_local_doi_state()
        self.assertEqual(dois, [])
        self.assertIn(
            "10.5281/zenodo.20796937",
            check_doi_status.extract_dois_from_docs(check_doi_status.read_doi_docs()),
        )

    def test_require_doi_rejects_placeholders(self):
        with self.assertRaisesRegex(AssertionError, "current release"):
            check_doi_status.check_local_doi_state(require_doi=True)

    def test_extracts_doi_tokens(self):
        text = "DOI: `10.5281/zenodo.12345` and <https://doi.org/10.5281/zenodo.67890>."
        self.assertEqual(
            check_doi_status.extract_dois_from_docs(text),
            ["10.5281/zenodo.12345", "10.5281/zenodo.67890"],
        )

    def test_matches_title_or_related_repository(self):
        self.assertTrue(
            check_doi_status.record_matches_uogto(
                {"metadata": {"title": "Universal Open Game Theory Ontology (UOGTO)"}}
            )
        )
        self.assertTrue(
            check_doi_status.record_matches_uogto(
                {
                    "metadata": {
                        "title": "Other title",
                        "related_identifiers": [
                            {"identifier": "https://github.com/edithatogo/UOGTO"}
                        ],
                    }
                }
            )
        )

    def test_extracts_matching_zenodo_dois(self):
        payload = {
            "hits": {
                "hits": [
                    {
                        "metadata": {
                            "title": "Universal Open Game Theory Ontology (UOGTO)",
                            "doi": "10.5281/zenodo.12345",
                        }
                    },
                    {"metadata": {"title": "Unrelated record", "doi": "10.5281/zenodo.00000"}},
                ]
            }
        }
        self.assertEqual(check_doi_status.find_uogto_zenodo_dois(payload), ["10.5281/zenodo.12345"])

    def test_live_requires_matching_doi(self):
        original_fetch = check_doi_status.fetch_json
        try:
            check_doi_status.fetch_json = lambda _url, timeout=20: {"hits": {"hits": []}}
            with self.assertRaises(AssertionError):
                check_doi_status.check_live_zenodo(require_doi=True)
        finally:
            check_doi_status.fetch_json = original_fetch

    def test_live_accepts_direct_record_lookup_for_recorded_doi(self):
        original_fetch = check_doi_status.fetch_json
        try:
            def fake_fetch(url, timeout=20):
                if url.startswith(check_doi_status.ZENODO_RECORDS_API + "?"):
                    return {"hits": {"hits": []}}
                return {
                    "metadata": {
                        "title": "Universal Open Game Theory Ontology (UOGTO)",
                        "doi": "10.5281/zenodo.20796937",
                        "version": release_metadata.current_version(),
                    }
                }

            check_doi_status.fetch_json = fake_fetch
            with mock.patch.object(
                check_doi_status.release_metadata, "current_release_dois",
                return_value=["10.5281/zenodo.20796937"],
            ):
                self.assertEqual(
                    check_doi_status.check_live_zenodo(require_doi=True),
                    ["10.5281/zenodo.20796937"],
                )
        finally:
            check_doi_status.fetch_json = original_fetch


if __name__ == "__main__":
    unittest.main()
