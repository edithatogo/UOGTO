"""Release candidates must not borrow an earlier release's qualification."""

import json
import subprocess
import sys
from pathlib import Path
from unittest import mock

import pytest

from scripts.maintenance import (
    build_publication_status,
    build_registry_handoff,
    check_doi_status,
    check_publishing_metadata,
    check_release_readiness,
    package_release_assets,
    record_zenodo_doi,
    release_metadata,
)


ROOT = Path(__file__).resolve().parents[1]


def test_release_please_manifest_drift_is_rejected(tmp_path, monkeypatch):
    (tmp_path / "pyproject.toml").write_text('[project]\nversion = "1.1.0"\n')
    (tmp_path / ".release-please-manifest.json").write_text('{".": "1.0.0"}')
    monkeypatch.setattr(release_metadata, "ROOT", tmp_path)
    with pytest.raises(AssertionError, match="manifest must match"):
        release_metadata.current_version()


def test_historical_zenodo_identity_cannot_label_new_release(tmp_path, monkeypatch):
    for name in ("pyproject.toml", ".release-please-manifest.json", "CITATION.cff"):
        (tmp_path / name).write_bytes((ROOT / name).read_bytes())
    metadata = json.loads((ROOT / ".zenodo.json").read_text())
    for identifier in metadata["related_identifiers"]:
        if identifier.get("scheme") == "doi":
            identifier["relation"] = "isIdenticalTo"
    (tmp_path / ".zenodo.json").write_text(json.dumps(metadata))
    monkeypatch.setattr(release_metadata, "ROOT", tmp_path)
    monkeypatch.setattr(check_publishing_metadata, "ROOT", tmp_path)
    with pytest.raises(AssertionError, match="identity DOI must match"):
        check_publishing_metadata.check_zenodo()


def test_new_doi_does_not_claim_prior_registry_submission():
    with mock.patch.object(build_registry_handoff, "doi_state", return_value=(["10.5281/zenodo.99999999"], False)):
        packet = build_registry_handoff.build_registry_handoff(require_ready=True)
    assert packet["status"] == "ready_for_registry_update"
    assert packet["lov"]["submission_date"] is None
    assert packet["lov"]["submission_url"] is None
    assert packet["ols"]["request_date"] is None
    assert packet["ols"]["request_url"] is None
    assert packet["historical_publication"]["release_tag"] == "v1.0.0"


def test_live_lookup_rejects_doi_for_previous_version(monkeypatch):
    payload = {"hits": {"hits": [{"metadata": {
        "title": "Universal Open Game Theory Ontology (UOGTO)",
        "version": "1.0.0",
        "doi": "10.5281/zenodo.20796937",
    }}]}}
    monkeypatch.setattr(check_doi_status, "fetch_json", lambda *_args, **_kwargs: payload)
    with pytest.raises(AssertionError, match="No matching UOGTO DOI"):
        check_doi_status.check_live_zenodo(require_doi=True)


def test_live_publication_requires_current_doi_even_when_urls_work(monkeypatch):
    monkeypatch.setattr(
        build_publication_status, "fetch_url",
        lambda url, **_kwargs: build_publication_status.UrlObservation(url, 200, url, True),
    )
    monkeypatch.setattr(check_doi_status, "check_live_zenodo", lambda **_kwargs: [])
    monkeypatch.setattr(
        build_publication_status.check_w3id_status, "check_pr_state",
        lambda **_kwargs: {"state": "closed", "merged": True},
    )
    monkeypatch.setattr(
        build_publication_status.check_w3id_status, "check_redirects", lambda **_kwargs: [],
    )
    with pytest.raises(AssertionError, match="current release Zenodo DOI"):
        build_publication_status.build_publication_status(require_live=True)


def test_recording_new_doi_preserves_dated_release_record(tmp_path, monkeypatch):
    for name in ("CITATION.cff", ".zenodo.json"):
        (tmp_path / name).write_bytes((ROOT / name).read_bytes())
    current_notes = tmp_path / "current.md"
    current_notes.write_text("Zenodo DOI: `TBD after Zenodo archiving`\n")
    historical_notes = tmp_path / "v1.0.md"
    historical_bytes = (ROOT / "docs/releases/v1.0.md").read_bytes()
    historical_notes.write_bytes(historical_bytes)
    monkeypatch.setattr(record_zenodo_doi, "ROOT", tmp_path)
    monkeypatch.setattr(record_zenodo_doi, "DOI_DOCS", [current_notes])
    changed = record_zenodo_doi.record_doi("10.5281/zenodo.99999999")
    assert historical_notes not in changed
    assert historical_notes.read_bytes() == historical_bytes
    assert "10.5281/zenodo.99999999" in current_notes.read_text()
    metadata = json.loads((tmp_path / ".zenodo.json").read_text())
    previous = next(item for item in metadata["related_identifiers"] if item.get("identifier") == "10.5281/zenodo.20796937")
    assert previous["relation"] == "isNewVersionOf"


def test_asset_cli_uses_current_version_and_rejects_old_version(tmp_path):
    for name in package_release_assets.REQUIRED_RELEASE_ASSETS:
        (tmp_path / name).write_text("synthetic package fixture\n")
    command = [
        sys.executable, str(ROOT / "scripts/maintenance/package_release_assets.py"),
        "--dist-dir", str(tmp_path),
    ]
    subprocess.run(command, cwd=ROOT, check=True, capture_output=True, text=True)
    manifest = json.loads((tmp_path / "release-assets-manifest.json").read_text())
    assert manifest["version"] == release_metadata.current_version()
    rejected = subprocess.run(
        command + ["--version", "1.0.0"], cwd=ROOT, capture_output=True, text=True,
    )
    assert rejected.returncode != 0
    assert "must match pyproject.toml" in rejected.stderr


def test_current_release_notes_require_the_recorded_doi(tmp_path, monkeypatch):
    notes = tmp_path / "candidate.md"
    notes.write_text("Zenodo DOI: <https://doi.org/10.5281/zenodo.20796937>\n")
    monkeypatch.setattr(release_metadata, "release_notes_path", lambda: notes)
    monkeypatch.setattr(release_metadata, "current_release_dois", lambda: ["10.5281/zenodo.99999999"])
    with pytest.raises(AssertionError, match="current citation DOI"):
        check_release_readiness.check_release_notes()
