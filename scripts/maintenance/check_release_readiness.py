import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.maintenance import (
    build_publication_status,
    build_zenodo_handoff,
    check_doi_status,
    check_publishing_metadata,
    check_registry_links,
    package_release_assets,
    release_metadata,
)


EXPECTED_RELEASE_TAG = release_metadata.release_tag()
EXPECTED_VERSION = release_metadata.current_version()
EXPECTED_PAGES_URL = "https://edithatogo.github.io/UOGTO/"
EXPECTED_RELEASE_URL = release_metadata.release_url()
EXPECTED_RELEASE_ASSET_BASE = release_metadata.release_asset_base()
EXPECTED_RELEASE_ASSETS = set(package_release_assets.REQUIRED_RELEASE_ASSETS) | {
    "release-assets-manifest.json",
    "SHA256SUMS",
    "registry-handoff.json",
    "extended-registry-handoff.json",
    "zenodo-handoff.json",
    "w3id-redirect-handoff.json",
    "publication-status.json",
}
PENDING_EXTERNAL_MARKERS = [
    "TBD after Zenodo archiving",
    "TBD after the v1.0.0 GitHub release is archived by Zenodo",
    "Not yet submitted",
]


def read_text(relative_path: str) -> str:
    return (ROOT / relative_path).read_text(encoding="utf-8")


def load_release_manifest() -> dict:
    manifest_path = ROOT / "dist" / "release-assets-manifest.json"
    if not manifest_path.exists():
        raise AssertionError("Missing dist/release-assets-manifest.json; run make release-assets first")
    with manifest_path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def check_release_manifest() -> None:
    manifest = load_release_manifest()
    if manifest.get("version") != EXPECTED_VERSION:
        raise AssertionError("Release asset manifest version must match pyproject.toml")

    manifest_assets = {asset.get("name") for asset in manifest.get("assets", [])}
    missing_manifest_assets = sorted(set(package_release_assets.REQUIRED_RELEASE_ASSETS) - manifest_assets)
    if missing_manifest_assets:
        raise AssertionError(
            "Release asset manifest missing assets: " + ", ".join(missing_manifest_assets)
        )

    missing_files = [
        name for name in EXPECTED_RELEASE_ASSETS if not (ROOT / "dist" / name).exists()
    ]
    if missing_files:
        raise AssertionError("Missing generated release files: " + ", ".join(sorted(missing_files)))

    checksums = read_text("dist/SHA256SUMS")
    for name in package_release_assets.REQUIRED_RELEASE_ASSETS:
        if name not in checksums:
            raise AssertionError(f"dist/SHA256SUMS missing checksum entry for {name}")

    check_registry_handoff_packet(ROOT / "dist" / "registry-handoff.json")
    check_extended_registry_handoff_packet(ROOT / "dist" / "extended-registry-handoff.json")
    check_zenodo_handoff_packet(ROOT / "dist" / "zenodo-handoff.json")
    check_w3id_handoff_packet(ROOT / "dist" / "w3id-redirect-handoff.json")
    check_publication_status_packet(ROOT / "dist" / "publication-status.json")


def check_registry_handoff_packet(path: Path) -> None:
    if not path.exists():
        raise AssertionError("Missing dist/registry-handoff.json; run make registry-packet first")
    with path.open("r", encoding="utf-8") as handle:
        packet = json.load(handle)
    if packet.get("schema") != "uogto.registry-handoff.v1":
        raise AssertionError("Registry handoff packet has an unexpected schema")



def check_extended_registry_handoff_packet(path: Path) -> None:
    if not path.exists():
        raise AssertionError("Missing dist/extended-registry-handoff.json; run make extended-registry-packet first")
    with path.open("r", encoding="utf-8") as handle:
        packet = json.load(handle)
    if packet.get("schema") != "uogto.extended-registry-handoff.v1":
        raise AssertionError("Extended registry handoff packet has an unexpected schema")


def check_w3id_handoff_packet(path: Path) -> None:
    if not path.exists():
        raise AssertionError("Missing dist/w3id-redirect-handoff.json; run make w3id-packet first")
    with path.open("r", encoding="utf-8") as handle:
        packet = json.load(handle)
    if packet.get("schema") != "uogto.w3id-redirect-handoff.v1":
        raise AssertionError("w3id redirect handoff packet has an unexpected schema")


def check_zenodo_handoff_packet(path: Path) -> None:
    if not path.exists():
        raise AssertionError("Missing dist/zenodo-handoff.json; run make zenodo-packet first")
    with path.open("r", encoding="utf-8") as handle:
        packet = json.load(handle)
    if packet.get("schema") != "uogto.zenodo-handoff.v1":
        raise AssertionError("Zenodo handoff packet has an unexpected schema")
    expected = build_zenodo_handoff.RELEASE_URL
    if packet.get("release_url") != expected:
        raise AssertionError("Zenodo handoff packet release URL does not match the expected release")


def check_publication_status_packet(path: Path) -> None:
    if not path.exists():
        raise AssertionError("Missing dist/publication-status.json; run make publication-status first")
    with path.open("r", encoding="utf-8") as handle:
        packet = json.load(handle)
    if packet.get("schema") != "uogto.publication-status.v1":
        raise AssertionError("Publication status packet has an unexpected schema")
    if packet.get("release_url") != build_publication_status.RELEASE_URL:
        raise AssertionError("Publication status packet release URL does not match the expected release")


def check_release_workflow() -> None:
    workflow = read_text(".github/workflows/release-assets.yml")
    required_fragments = [
        "types: [published]",
        "workflow_dispatch",
        "make release-preflight",
        "make release-assets",
        "make registry-packet",
        "make extended-registry-packet",
        "make zenodo-packet",
        "make w3id-packet",
        "make publication-status",
        "gh release upload",
        "dist/release-assets-manifest.json",
        "dist/SHA256SUMS",
        "dist/registry-handoff.json",
        "dist/extended-registry-handoff.json",
        "dist/zenodo-handoff.json",
        "dist/w3id-redirect-handoff.json",
        "dist/publication-status.json",
        "check_release_readiness.py",
    ]
    missing = [fragment for fragment in required_fragments if fragment not in workflow]
    if missing:
        raise AssertionError("Release asset workflow missing fragments: " + ", ".join(missing))


def check_release_notes() -> None:
    release_notes = release_metadata.release_notes_path().read_text(encoding="utf-8")
    current_dois = release_metadata.current_release_dois()
    if current_dois:
        if check_doi_status.has_doi_placeholder(release_notes):
            raise AssertionError("Current release notes retain a DOI placeholder after DOI recording")
        for doi in current_dois:
            if f"Zenodo DOI: <https://doi.org/{doi}>" not in release_notes:
                raise AssertionError("Current release notes must identify the current citation DOI")
    elif not check_doi_status.has_doi_placeholder(release_notes):
        raise AssertionError("Current release notes must retain a DOI placeholder until DOI recording")
    required_fragments = [
        EXPECTED_RELEASE_TAG,
        EXPECTED_PAGES_URL,
        "make validate",
        "make test",
        "python scripts/maintenance/audit_semantics.py",
        "python scripts/maintenance/check_publishing_metadata.py",
        "python scripts/maintenance/check_registry_links.py",
        "python scripts/maintenance/build_registry_handoff.py",
        "python scripts/maintenance/build_extended_registry_handoff.py",
        "python scripts/maintenance/check_zenodo_depositions.py",
        "python scripts/maintenance/check_doi_status.py",
        "python scripts/maintenance/record_zenodo_doi.py",
        "python scripts/maintenance/build_publication_status.py",
        "python scripts/maintenance/package_release_assets.py",
        "make release-preflight",
        "Zenodo DOI:",
        "LOV submission issue: <https://github.com/pyvandenbussche/lov/issues/83>",
        "OLS indexing issue: <https://github.com/EBISPOT/ols4/issues/1305>",
        "extended-registry-handoff.json",
    ]
    missing = [fragment for fragment in required_fragments if fragment not in release_notes]
    if missing:
        raise AssertionError("Release notes missing fragments: " + ", ".join(missing))


def check_registry_packets(*, require_published: bool = False) -> None:
    # These dated submissions remain evidence for the historical release.
    # Generated handoffs separately identify the current release and its DOI.
    registry_text = check_registry_links.read_registry_text()
    check_registry_links.check_required_urls(registry_text)

    for relative_path in [
        "docs/registry/lov-submission.md",
        "docs/registry/ols-indexing.md",
    ]:
        text = read_text(relative_path)
        for fragment in [
            EXPECTED_PAGES_URL,
            release_metadata.HISTORICAL_RELEASE_URL,
            release_metadata.HISTORICAL_ASSET_BASE + "uogto.ttl",
            release_metadata.HISTORICAL_ASSET_BASE + "uogto-shapes.ttl",
            release_metadata.HISTORICAL_ASSET_BASE + "registry-handoff.json",
            "DOI: <https://doi.org/10.5281/zenodo.20796937>",
        ]:
            if fragment not in text:
                raise AssertionError(f"{relative_path} missing fragment: {fragment}")

    if require_published:
        check_doi_status.check_local_doi_state(require_doi=True)
        pending = [marker for marker in PENDING_EXTERNAL_MARKERS if marker in registry_text]
        if pending:
            raise AssertionError(
                "Published-release readiness cannot contain pending markers: "
                + ", ".join(sorted(set(pending)))
            )


def check_local_release_readiness(*, require_published: bool = False) -> None:
    check_publishing_metadata.check_required_files()
    check_publishing_metadata.check_citation()
    check_publishing_metadata.check_zenodo()
    check_publishing_metadata.check_workflow()
    check_publishing_metadata.check_registry_annotations()
    check_publishing_metadata.check_registry_docs()
    check_doi_status.check_local_doi_state(require_doi=require_published)
    check_release_manifest()
    check_release_workflow()
    check_release_notes()
    check_registry_packets(require_published=require_published)


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate local UOGTO release readiness.")
    parser.add_argument(
        "--require-published",
        action="store_true",
        help="Fail if DOI, LOV, or OLS placeholders remain after publication.",
    )
    args = parser.parse_args()
    check_local_release_readiness(require_published=args.require_published)
    if args.require_published:
        print("Published-release readiness checks passed.")
    else:
        print("Local release readiness checks passed; registry maintainer reviews and authenticated external actions remain external gates.")


if __name__ == "__main__":
    main()
