import json
import shutil
import sys
import unittest
import uuid
from pathlib import Path
from unittest import mock


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.maintenance import build_registry_handoff, release_metadata


class TestRegistryHandoff(unittest.TestCase):
    def setUp(self):
        candidate_dois = mock.patch.object(release_metadata, "current_release_dois", return_value=[])
        candidate_dois.start()
        self.addCleanup(candidate_dois.stop)
        self.temp_dir = Path(".tmp") / f"test_registry_handoff_{uuid.uuid4().hex}"
        self.temp_dir.mkdir(parents=True)

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_candidate_keeps_prior_registry_submissions_historical(self):
        packet = build_registry_handoff.build_registry_handoff()
        self.assertEqual(packet["schema"], "uogto.registry-handoff.v1")
        self.assertEqual(packet["status"], "pending_external_doi")
        self.assertTrue(packet["blockers"])
        self.assertIsNone(packet["ontology"]["doi"])
        self.assertEqual(packet["ontology"]["version"], release_metadata.current_version())
        self.assertEqual(packet["lov"]["status"], "blocked_until_doi_recorded")
        self.assertIsNone(packet["lov"]["submission_url"])
        self.assertEqual(packet["lov"]["historical_submission_url"], "https://github.com/pyvandenbussche/lov/issues/83")
        self.assertEqual(packet["ols"]["status"], "blocked_until_doi_recorded")
        self.assertIsNone(packet["ols"]["request_url"])
        self.assertEqual(packet["ols"]["historical_request_url"], "https://github.com/EBISPOT/ols4/issues/1305")
        self.assertEqual(packet["ols"]["requested_identifier"], "uogto")

    def test_require_ready_rejects_pending_doi_placeholders(self):
        with mock.patch.object(build_registry_handoff, "doi_state", return_value=([], True)):
            with self.assertRaises(AssertionError):
                build_registry_handoff.build_registry_handoff(require_ready=True)

    def test_write_handoff_outputs_json(self):
        output = self.temp_dir / "registry-handoff.json"
        packet = build_registry_handoff.build_registry_handoff()
        build_registry_handoff.write_handoff(output, packet)
        loaded = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(loaded["artifacts"]["merged_ontology"], packet["artifacts"]["merged_ontology"])
        self.assertEqual(loaded["status"], "pending_external_doi")
        self.assertEqual(
            loaded["artifacts"]["registry_handoff"],
            release_metadata.release_asset_base() + "registry-handoff.json",
        )


if __name__ == "__main__":
    unittest.main()
