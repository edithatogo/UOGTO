# Renovate onboarding and version-hint correction — 17 December 2026

This bounded maintenance increment refreshes existing onboarding PR #121 on
received main `e30e9e3aa31b83bc0971aadf12b5dfcdbf308b03`. It preserves the
original onboarding history and changes no ontology, shapes, application,
dependency declaration, lockfile or scientific result.

The configuration inherits `github>edithatogo/renovate-config`, enables the
two existing external pre-commit sources, and requires independent review for
dependency proposals by setting both automerge options to false. The shared
schedule and dashboard behavior remain inherited. No second human approval
requirement is introduced.

## Verified provider warning cause

The onboarding preview reports that Renovate cannot determine a new digest for
`fair-software/howfairis-github-action`. The workflow's immutable commit is
correct, but its version comment names a nonexistent `v0.2.1` tag. The upstream
[actual `0.2.1` ref](https://api.github.com/repos/fair-software/howfairis-github-action/git/ref/tags/0.2.1)
points exactly to `4c11146488125aa6e1531184eed51d781bcd5871`; the prefixed ref
returns 404. Correcting the comment leaves the Action code, advisory behavior,
permissions, triggers and job policy unchanged. Hosted re-extraction must
confirm that the warning clears; local source inspection is not that receipt.

## Local qualification and remaining gates

The received baseline was qualified using the declared CPython 3.15.2 runtime
and project development dependencies: `make validate` passed RDF parsing,
SHACL and competency queries; `make test` passed 454 tests with one existing
skip and 24,707 deprecation warnings. No warning was suppressed. The scoped
configuration, identical Action reference and unchanged semantic/application
inputs are independently checked; fresh post-edit validation is recorded in
the PR receipt.

The repository's actual `Validate UOGTO` and `Required Gate` receiving checks
remain required. The latter includes the prescribed manuscript, Rust profile
and arXiv artifact checks; none is claimed passed from the Python-only local
checks. No external manuscript submission or broader MAT/SGC acceptance is
authorized by this increment. Dependabot remains configured until actual
replacement coverage, update qualification and individual PR dispositions
are complete. The repository-standards issue #2 remains open.

Only the appended sections of the two required `.conductor` ledgers belong to
this increment. Existing canonical ledgers and other candidates' semantic,
registry and test changes remain intact.
