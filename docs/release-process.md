# Release Process
1. Verify with `make all`.
2. Align the version in `pyproject.toml`, `.release-please-manifest.json`, `CITATION.cff`, `.zenodo.json` and `ontologies/core/uogto-core.ttl`. Add version-specific notes under `docs/releases/`. Release Please annotations keep the citation and ontology version in its update set.
3. Build assets using `make build`.
4. Verify publishing metadata with `make publishing-metadata`.
5. Build or verify WIDOCO documentation before release.
6. Enable Zenodo GitHub integration for `edithatogo/UOGTO`.
7. Create a GitHub release tag such as `v1.0.0` only after validation, tests, semantic audit, and documentation checks pass.
8. Build `make zenodo-packet` and attach `dist/zenodo-handoff.json` to the release for DOI handoff review.
9. Record the newly minted, version-matching Zenodo DOI in the current citation, Zenodo metadata and release notes with `record_zenodo_doi.py`. Preserve dated earlier release and registry records. A previous release's DOI must not identify the new version.
10. Submit registry requests after DOI and GitHub Pages documentation are live.

Local `make release-preflight` accepts a candidate whose external publication
steps are still pending. `check_release_readiness.py --require-published`
requires the current version's DOI, and
`build_publication_status.py --require-live` verifies its publication URLs
and version-matching DOI. Neither gate treats a historical receipt as new
release acceptance.

## arXiv Submission
- For TeX submissions, run `make arxiv-upload-ready` and verify the generated PDF before upload. The target runs `make arxiv-preflight`, privacy-audits the cleaned package, then emits `dist/arxiv/uogto-arxiv-source.tar.gz`, `dist/arxiv/arxiv-submission-manifest.json`, `dist/arxiv/00README.json`, and `dist/arxiv/SHA256SUMS`.
- Treat local Tectonic PDF builds as provisional development evidence only. Final publisher sign-off requires a clean GitHub arXiv Preflight run using `ARXIV_PDF_FLAGS="--require-pdf --require-arxiv-engine"`.
- Treat `dist/arxiv/uogto-arxiv-source.tar.gz` as the upload candidate and `dist/arxiv/00README.json` as a processing-settings preview unless the arXiv UI or a programmatic submission path requires including it.
- Follow the detailed checklist in `docs/paper/arxiv-submission-process.md`.
- After arXiv assigns an identifier, complete `docs/paper/arxiv-post-submission-record-template.md` with the arXiv ID/version, PDF approval, upload manifest SHA, commit, CI run, attestation, release tag, and Zenodo DOI.
- This follows arXiv's TeX processing model, which requires submitters to view and confirm the rendered PDF during submission.
