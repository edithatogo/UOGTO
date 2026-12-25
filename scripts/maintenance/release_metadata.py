"""Current release identity, separate from the published v1.0 evidence."""

import json
import re
import tomllib
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[2]
REPOSITORY_URL = "https://github.com/edithatogo/UOGTO"
HISTORICAL_VERSION = "1.0.0"
HISTORICAL_RELEASE_URL = f"{REPOSITORY_URL}/releases/tag/v{HISTORICAL_VERSION}"
HISTORICAL_ASSET_BASE = f"{REPOSITORY_URL}/releases/download/v{HISTORICAL_VERSION}/"


def current_version() -> str:
    with (ROOT / "pyproject.toml").open("rb") as handle:
        version = tomllib.load(handle)["project"]["version"]
    if not isinstance(version, str) or not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise AssertionError("Release version must be a stable major.minor.patch version")
    with (ROOT / ".release-please-manifest.json").open(encoding="utf-8") as handle:
        manifest = json.load(handle)
    if manifest.get(".") != version:
        raise AssertionError("Release Please manifest must match pyproject.toml version")
    return version


def release_tag() -> str:
    return f"v{current_version()}"


def release_url() -> str:
    return f"{REPOSITORY_URL}/releases/tag/{release_tag()}"


def release_asset_base() -> str:
    return f"{REPOSITORY_URL}/releases/download/{release_tag()}/"


def release_notes_path() -> Path:
    name = "v1.0.md" if current_version() == HISTORICAL_VERSION else f"{release_tag()}.md"
    return ROOT / "docs" / "releases" / name


def current_release_dois() -> list[str]:
    """Read only the current citation; dated registry records are historical."""
    with (ROOT / "CITATION.cff").open(encoding="utf-8") as handle:
        citation = yaml.safe_load(handle)
    if citation.get("version") != current_version():
        raise AssertionError("CITATION.cff version must match pyproject.toml version")
    doi = citation.get("doi")
    return [str(doi)] if doi else []


def historical_publication() -> dict:
    return {
        "release_tag": f"v{HISTORICAL_VERSION}",
        "release_url": HISTORICAL_RELEASE_URL,
        "doi": "10.5281/zenodo.20796937",
        "evidence_document": "docs/releases/v1.0.md",
        "scope": "Historical publication evidence; does not qualify a later release.",
    }
