# Final Mac parity and two-workflow reconciliation

TASK-028, developer/1. All five recorded configured Mac components and the one
shared cycle are independently accepted; original whole-task acceptance is pending.
[Criterion map](mac-cycle-completion-plan.md) traces the evidence and remaining
exact-release boundary. Prior failures, unknown causes and Linux qualifications
are preserved. Final source is compared against4292542d, the successful cycle head.

## Final change

Owner explicitly simplified Actions through manager's final instruction: only
`ci.yml` and `release.yml`. CI inlines the existing portable/workflow-lint/pinned
native-version jobs and two functional Native jobs. Release calls CI through one
verify job before identity/build/publish dependencies. Three helper workflows,
duplicate Release PR checks and obsolete direct Mac diagnostic/preflight selectors
are retired. No new workflow/input/dependency/composite framework/matrix.

All pinned actions, default read-only permissions, portable matrix/coverage/lint/
requirement/build-install checks and artifact settings survive inlining. Native
version execution stays in offline Docker. Linux functional steps remain byte-
structure exact, aside from the removed diagnostic-only condition/display name.
Mac now serially dispatches the same five acceptance selections and one shared
cycle using existing confinement/provisioning/exact pins/accepted canonical Claude
hosts on the throwaway runner. Every case has its own JSON summary, remaining
cases still run after a failure, and the aggregate exits nonzero. Mac110min fits
5872s existing outer budgets plus12min setup; no inner deadline changed.

Release only has manual/version-tag triggers. The exact first1.0.0 manual-publish
exclusion, identity checks, build/uploaded tested distributions, publish-only OIDC,
pypi environment, downloaded-only publication steps and skip-existing false remain
unchanged. Manual runs cannot publish. CI's complete reusable gate is a dependency
of build/publish. No tag/publish/account/branch-protection changes were made.
Required-check inspection before deletion found main unprotected404 and no rulesets;
there was no observed required-check reference blocker.

README, testing guide and publishing guide describe verified LinuxARM64/MacIntel
pins/configured modes and their separate evidence. They preserve busy/uncertainty,
explicit history losses and no blind retry. Windows, arbitrary existing-window/
attachment modes, client versions and other architectures remain unverified.
The restored normal aggregate selection is source/synthetic verified, not a new
combined standard hosted run; TASK-016 must verify the exact release commit.

## Verification and reproduction

From works/:

```
uv run --locked pytest tests/unit/test_ci_release.py -o addopts='' -q
uv run --locked pytest
uv run --locked ruff check src tests scripts
uv run --locked ruff format --check src tests scripts
uv run --locked python scripts/check_native_acceptance.py
uv run --locked python scripts/report_ci.py --requirements
uv run --locked python scripts/lint_workflows.py
uv run --locked python ../probes/TASK-028/check_final_reconciliation_source.py
```

Nine whole-source controls show exact unchanged runtime/Native fixtures/helpers/
profiles/provider/protocol/wire/runner/deadlines/maps/specs/dependencies and restored
original job structures after only authorized inlining/wiring changes. Two ordinary
shell tests use a fake uv recorder: all six exact selections/quoted paths/reports
occur once, and an early Claude failure is not hidden by later success. They invoke
no Native client. Initial new fixtures collided with the pre-existing controlled
bin directory and could not discover bash under controlled PATH; separate fake-
tools directory and absolute /bin/bash corrected the fixture without weakening
selection/failure assertions. The source probe's import path was made explicit.

The pre-owner-simplification intermediate suite was4725PASS123.21s, then the owner
changed workflow scope; final checks are recorded separately in the linked JSON.
A separate clean works copy rebuilds final documentation packages and runs the
existing29distribution checks, verifying111 current runtime files exact in BOTH.
Shared historical dist files are not deleted. No Native replay, local client
help/version/inference, developer dispatch/push or publication occurs here.
