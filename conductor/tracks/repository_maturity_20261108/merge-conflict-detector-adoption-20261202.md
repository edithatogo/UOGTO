# Repository-maturity receipt: read-only conflict detector adoption

## Scope

This bounded maintenance task owns the new
`.github/workflows/merge-conflict-reconcile.yml` and this record. The caller uses
repository-standards' reusable workflow and central implementation at the same
immutable revision, `aeacff32cb94f989d5bd8a6b71ae4721b1fbaac1`.

The task changes no ontology, SHACL constraints, Python package, runtime lock,
game-provider contract, manuscript, release metadata or existing workflow.
It does not complete MAT.01–MAT.06 or any semantic/scientific acceptance gate.

## Current source and ownership

- Base: `75f4158ddc9a488b97f63d7c8fdcdd5d39803afc`.
- Actual Git tree: `70e22c90c70718c4391da4ebedc659aa3ade4979`.
- Read AGENTS.md, README, CONTRIBUTING, Conductor workflow, repository-maturity
  plan and `docs/governance/sole-developer-harness.md`.
- All ten current open-PR file inventories were inspected. Neither new path
  was present or claimed.
- PR137 retains its changes to `.conductor/status.md`, `.conductor/runlog.md`
  and the canonical status/runlog. PR128 retains the canonical ledgers and
  shared track registry. On 2 December, root as integration coordinator assigned
  only this observer task's appended sections in the two `.conductor` ledgers.
  Fresh head/file observations confirmed those owners; every pre-existing byte
  and other PR branch is preserved. The required task-specific shared-ledger
  update is now present in [status](../../../.conductor/status.md) and
  [runlog](../../../.conductor/runlog.md), fulfilling that AGENTS.md requirement.
  No canonical ledger, track status or neighboring implementation is rewritten.

## Behavior and authority

PR changes, main pushes, other workflow activity, manual requests and a daily
schedule wake the observer. Permissions are limited to `contents: read` and
`pull-requests: read`. The caller inherits no secrets and has no local execution
steps. The immutable shared source runs in its own checkout, with a 12-minute
timeout, serialized reconciliation and exclusions for its own workflow-run
wakeups.

Advisory artifacts and bounded proposals authorize no branch write, PR update,
merge, model execution, registry/publication action or semantic promotion.

## Acceptance and evidence

- [x] Prepare the immutable caller in an isolated checkout and retain exact
  source/ownership observations.
- [x] Validate the actual caller's YAML and event/permission/source boundaries
  using Python 3.15.2 and PyYAML 6.0.3, including unique keys, matching immutable
  pins, read-only permissions, shared source-only checkout, timeout, recursion
  exclusions and run-number/event-focus wiring.
- [x] Run `make validate` and `make test` using repository-local CPython 3.15.2
  through the existing native CI environment route; outcomes are recorded below.
- [ ] Publish a reviewable PR while central-source qualification is pending;
  retain `Required Gate` and `validate` on its actual head. Merge only after
  central qualification and these required consumer gates pass.
- [x] Record root's narrow shared-file coordination and append this observer
  task's status/runlog entries while preserving all prior content and owners.
- [ ] Observe receiving-main execution after normal protected integration.

The sole-developer harness permits local-check exceptions to be recorded in the
PR or Conductor evidence. It does not waive required native checks. Source
preparation alone is neither a successful validation run nor operational
acceptance; the remaining gates stay explicit.

## Local native validation — 2 December 2026

The current `.github/actions/project-python/action.yml` and validation workflow
use repository-local `target/dev-python` plus installation of `.[dev]`. That
existing CI route was used in a new isolated checkout, retaining the exact
`.python-version` pin. No active environment or runtime declaration was changed.

- CPython 3.15.2 and the expected local environment prefix were verified.
- `python -m pip install ".[dev]"` succeeded in that new environment.
- `make validate` passed, exit 0, in 12.667 seconds.
- `make test` passed, exit 0: **453 passed, 1 skipped**, in 92.13 seconds of
  pytest execution. The existing strict arXiv score test skipped because its
  separately generated `dist/arxiv/arxiv-submission-manifest.json` was absent.
  No skip marker or test was changed. The run reported 24,707 dependency
  deprecation warnings, primarily from RDFLib; it reported no test failures.
- The environment used RDFLib 7.6.0, pySHACL 0.40.2, pytest 9.2.0,
  PyYAML 6.0.4 and jsonschema 4.26.0. Local caller parsing used the separately
  qualified PyYAML 6.0.3 tool environment.
- Validation log SHA256:
  `0f2724667b34d14eaafcd4b12806a9725ba2df3fa14adf0ce5cc2f1c9d47c682`.
- Test log SHA256:
  `e3d76baf0a50208bd7791789caeedf344d5c8bc2f84e5fe90d62ef601eab4f68`.

These local checks do not replace the full native `Required Gate`, which also
verifies the supported Rust profile and manuscript/arXiv artifacts. Both required
native checks remain mandatory for the adoption PR. Existing base `Required
Gate` and `validate` successes are separate baseline observations; the unrelated
base maintenance job failure is not attributed to this new caller.


## Current shared implementation — P8

The receiving target for this PR is now central commit `815472862ddc38564816363f1d7d98a9a83306dd`,
built from implementation source `521a9fdce31ffec7995f66caf545c18e4e472024`. This supersedes the
prior receiving pin recorded above; earlier native validation and limitations
remain historical evidence for the unchanged consumer application source.

The current generated caller has SHA-256 `b37f2d2dc9529984fa4344798b0f81b156fff1c3ef44cacbc79c99b020fb33f1`
and Git blob `b6026f5074633270fee39c09e35364cf480eca6d`. Its parsed observer contract passed with
both immutable references matching, one read-only job and no inherited secrets.
The shared provider adds bounded query-size recovery while retaining complete
pagination and the existing request, time and byte limits. Fresh hosted checks
on this resulting PR head and receiving-branch delivery remain required.

## Required status/runlog correction

PR #150 review identified that the earlier ownership deferral left an explicit
AGENTS.md documentation requirement incomplete. This correction adds uniquely
headed, append-only entries in `.conductor/status.md` and `.conductor/runlog.md`
against PR head `5521d8aa7b303c33dd08d9e48c0dc079c7de05c3`. Root coordinates only
these additions; PR137's prior and proposed text remains its own work.

The caller remains byte-identical at P8. Ontology, SHACL, runtime, tests,
dependencies, publishing and native gates are unchanged. The existing
453-pass/1-skip test receipt above is reused only for unchanged runtime/test
inputs; it is not a fresh whole-suite run on these documentation bytes. A fresh
`make validate` and focused documentation integrity checks are recorded in the
appended runlog before handoff. Required hosted checks must qualify the eventual
updated PR head, and receiving-main operation remains separately pending.
