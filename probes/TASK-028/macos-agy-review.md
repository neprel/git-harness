# TASK-028 Antigravity macOS partial source consultation

Reviewer: reviewer/1. Date: 2026-12-02.
Exact source: `073d4bc1ffb9e01fe138b765c35f013cb35ac6a4`.
Parent: `ac1d14679a2370119e24178f61fa46c245087bee`.

Qualified SOURCE/CONTROLS PASS. No concrete source blocker found to manager's
bounded hosted run of the two existing Antigravity cases. This is a partial
consultation while TASK-028 remains in work, not whole-task acceptance, successful
native execution or approval of all-five macOS compatibility. TASK-016 stays held.

## Independent checks

An isolated archive of the exact works/ and .github/ source passed **484 tests in
8.05s**. From its works/ directory:

```
uv run --locked pytest --no-cov tests/unit/test_antigravity*.py tests/unit/test_native_isolation.py tests/unit/test_provisioning.py tests/unit/test_ci_release.py
```

[Raw controls](macos-agy-review-controls.log), [scope comparison](macos-agy-review-scope.json),
[verification facts](macos-agy-review-verification.json). Ruff check and format
passed for all twelve changed Python files. scripts/lint_workflows.py passed;
scripts/check_native_acceptance.py reports complete with no missing requirements.
The first map command used a nonexistent script name; the corrected existing
checker passed. This was a review command error, not a product failure.

The exact native test AST is unchanged except its description. Whole controller
AST matches after removing only canonical-root and Mac tmux setup. Product native
AST matches after removing only Mac pin/platform selection. Provider, hook and
oracle bytes match the parent. Existing owner/cwd/context, input/consent, fresh
completion, native/Core history and loss accounting, request limits, watcher/timer,
normal exit/cleanup and 45s/60s bounds are preserved. The private canonical root
addresses the demonstrated /tmp alias while keeping exact cwd matching.

The original native workflow, including Linux job body, is deep-equal after
removing only the direct Mac dispatch route. Direct workflow name plus event
select the Mac job; reusable CI and manual/tag Release callers retain Linux.
The portable workflow differs only in the approved Intel Mac label, retaining
exactly six Linux/macOS Python3.11/3.12/3.13 cases and existing install/coverage
criteria. The CHANGE-011 supplement explicitly supersedes the former literal
macos-latest label. No public feature, paid runner or architecture matrix added.

## Data identity and confinement

All six cached official archives and their selected members were independently
rehashed; the four npm integrity values match committed locks. Antigravity's
91,584,652-byte archive matches the current official1.5.20 release API digest
57f24d7068cf49f023759a3f930cd9aabc40e973b754d300d2a7191bbec1e13a.
Its sole239,817,072-byte member matches pin3fb6ce2b and Mach-O x86_64 header.
[Official release](https://github.com/google-antigravity/antigravity-cli/releases/tag/1.5.20).
This recheck only read data; it installed or invoked no native client. Prior
partial-transfer evidence is preserved; updater1.5.22 is not selected.

Reproduced the submitted Python-only Unix socket control from the isolated
snapshot, running from works/:

```
uv run --locked python ../probes/TASK-028/check_macos_unix_isolation.py
```

On Darwin24.6.0 ARM64, the current exact profile allowed private Unix socket and
TCP loopback communication while child IPv4/IPv6/UDP DNS calls returned EPERM.
This verifies the three added local Unix IPC rules; it is not hosted Intel or
client behavior proof. The inherited sandbox denial check runs before client
launch. Focused actual Python process success/timeout controls verify owned
cleanup and absence of a fabricated syscall trace.

Linux audit_network/_run_traced/verify_audit/verify_isolation and the entire
Linux run_audited_client body remain AST-identical. Mac records actual OS
confinement rather than claiming a Linux syscall audit. No new audit framework,
dependency, diagnostic native scenario or standalone preflight gate is required.

## Remaining scope

Native clients invoked: zero. No local client/version/help, user profile,
credentials, paid inference, hosted dispatch, push, release build, tag or account
action. Existing portable/unit Python subprocesses and the isolated OS control
are the only executed processes relevant to this proof. No product code edited.

Actual hosted Mac Antigravity results and exact run/artifact identity remain to
be assessed. The earlier31 Intel Python preflight excludes this source and does
not establish Unix IPC or native delivery. Codex writer attribution and the other
native ports/shared cycle remain open. Preserve prior Linux evidence/failures;
whole TASK-028 review will require actual submission to the review queue.
