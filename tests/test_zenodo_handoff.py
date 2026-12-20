import unittest
from unittest import mock
import uuid
import shutil
from pathlib import Path

from scripts.maintenance import build_zenodo_handoff, release_metadata


class TestZenodoHandoff(unittest.TestCase):
    def setUp(self):
        candidate_dois = mock.patch.object(release_metadata, "current_release_dois", return_value=[])
        candidate_dois.start()
        self.addCleanup(candidate_dois.stop)
        self.temp_dir = Path(".tmp") / f"test_zenodo_handoff_{uuid.uuid4().hex}"
        self.temp_dir.mkdir(parents=True, exist_ok=True)

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_handoff_does_not_reuse_previous_release_doi(self):
        packet = build_zenodo_handoff.build_zenodo_handoff()
        self.assertEqual(packet["schema"], "uogto.zenodo-handoff.v1")
        self.assertEqual(packet["status"], "pending_external_zenodo_doi")
        self.assertTrue(packet["blockers"])
        self.assertEqual(packet["local_dois"], [])
        self.assertEqual(packet["release_tag"], release_metadata.release_tag())
        self.assertEqual(packet["historical_publication"]["doi"], "10.5281/zenodo.20796937")
        self.assertEqual(packet["historical_publication"]["release_tag"], "v1.0.0")
        self.assertIn("uogto.ttl", packet["release_assets"])
        self.assertEqual(packet["account_side_cli"]["token_env"], "ZENODO_ACCESS_TOKEN")
        self.assertIn("--live --require-doi", packet["verification_actions"][0])

    def test_write_handoff_outputs_json(self):
        output = self.temp_dir / "zenodo-handoff.json"
        packet = build_zenodo_handoff.build_zenodo_handoff()
        build_zenodo_handoff.write_handoff(output, packet)
        self.assertIn('"schema": "uogto.zenodo-handoff.v1"', output.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
