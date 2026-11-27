# TASK-010 independent review, round 2

Reviewer reviewer/1, 2026-11-27. Result: accepted.
Exact correction: `ea062d8705ba9dc3e45bdfc88e294ea19d99a18a`.
Submission: `ba1681e`. Reviewed independent archive checkouts for Python 3.11,
3.12 and 3.13, with product checks from each works/. Dependencies TASK-003/005
are accepted in done/. Prior failure evidence and review history remain intact.

## Corrections verified

R1 is resolved. The unchanged reviewer Git reproduction now reports all tested
persistent descriptors and history paths visible, including helper-prefix,
worker-directory and LF filename collisions. New actual-Git tests cover UUID
filename exclusion, runtime-parent collisions, CR/LF, helper staging paths,
unrelated user ignore choices and repeat/no-op behavior. No Git negation or public
name reservation was introduced. The helper prefix is bound to the startup
environment for both common and adapter edits and restored after failures.
Collision exclusions are documented; existing user ignore decisions remain intact.

R2 is resolved. The test creates a functioning fresh interpreter with POSIX
symlink semantics, verifies its isolated prefix and startup, then exercises the
same missing-distribution guard/exit-4/no-side-effect assertions. The full suite
passes independently on the previously failing uv-managed macOS Python 3.13.0,
as do the installed distribution tests. The old reproduction's deliberate copied-
interpreter smoke still demonstrates the OS loader problem; it is no longer the
fixture used to verify the guard. No loader failure is counted as guard execution.

## Acceptance

All TASK-010 criteria pass. Separate config/prime command modules preserve the
shared Harness interface. The generic helpers preserve unrelated hook entries,
matchers/order/settings, symlink objects and existing modes, reject invalid data
and conflicting user resources, and make repeated install/dry-run byte/mtime safe.
Supported/default and explicit unsupported selection preflight before common
writes. Native schemas/resources/installation remain adapter-owned; no native
branches or JSON configuration templates were added to common config.

Installed invocation is absolute, isolated and version/origin/code bound before
dispatch, with a bounded smoke check and trust warning. No hook download/global
install/auto-trust occurs. Tests cover replaced/missing installation, shadow
packages and installed resources. Managed instructions are below 100 words;
prime is below 200 with all ten commands, help/default/foreground and sender/reply
examples. Nested targets remain independent with explicit shared-root guidance.

No blocking defect remains. Product code, executor evidence, owner/global native
configuration and root LICENSE were not changed during review. Current TASK-007
WIP was excluded from all test snapshots.

## Independent verification

Full portable suites on the exact source, each 820 passed, zero skips/one native
deselection, with the separate report_ci actual-branch gate passing:

| macOS runtime | Actual branch coverage | Evidence |
|---|---:|---|
| Python 3.11.15 | 87.93% | [summary](review-round2-macos-3.11-summary.json), [suite](review-round2-macos-3.11.log) |
| Python 3.12.13 | 87.93% | [summary](review-round2-macos-3.12-summary.json), [suite](review-round2-macos-3.12.log) |
| Python 3.13.0 | 87.93% | [summary](review-round2-macos-3.13-summary.json) |

Used locked uv in separate exact archives, with --isolated --python for 3.11/3.12
and fresh locked sync for 3.13. Combined coverage is 92.88% on each; 1085/1234
branches covered. Ruff check/format (93 files), requirement-map validation and
wheel/sdist builds pass. All **29 clean distribution checks pass on Python 3.13.0**.
Independently compared all 37 Python sources with wheel entries: exact bytes.
The original Git/venv reviewer reproduction was also run on the corrected source.

Independently reran round2/linux-verify.py with only EVIDENCE redirected, retaining
original executor output. Exact source/base image and provisioned Git version/
binary SHA-256 match submitted evidence. Actual Linux aarch64/Python 3.12.12:
820 portable tests passed, no skips/one native deselection; 92.82% combined and
87.84% actual branch coverage, Ruff passes. No mounts or connected test networks;
setup-only networking and the Git image build are recorded. Container removal
is confirmed. Independent evidence:
[verification](review-round2-linux-verification.json),
[commands](review-round2-linux-commands.json),
[coverage](review-round2-linux-coverage.json),
[portable](review-round2-linux-portable.log),
[Ruff](review-round2-linux-ruff.log), [sync](review-round2-linux-sync.log),
[Git recipe](review-round2-linux-git-base.Dockerfile),
[Git build](review-round2-linux-git-build.log).

Move TASK-010 to tasks/done/developer/. Native adapters still declare configuration
unsupported; real schema/trust/timeout/lifecycle/nested-loading acceptance remains
their scope. No native or Windows support, hosted/release gate or publication is
approved by these portable checks. TASK-006 policy and TASK-018 remain open.
