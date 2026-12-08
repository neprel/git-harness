---
id: TASK-010
title: Implement config and prime
role: developer
review_role: reviewer
developer: developer/1
worker: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-006", "git-harness/FEATURE-011"]
depends_on: ["TASK-003", "TASK-005"]
---

# Implement config and prime

## Objective

Product root: `works/`. Run product commands there. Store investigations in `probes/TASK-010/`.

Implement works/src/git_harness/commands/config.py and works/src/git_harness/commands/prime.py separately. Use Harness.configure for native integration.

## Acceptance criteria

- [x] Repeated config does not duplicate or overwrite unrelated settings.
- [x] Custom config directory and nested targets work.
- [x] Prime stays under 200 words.
- [x] Trust and timeout requirements documented.

- [x] Config has no concrete harness installation branches; a fake harness provides its own resources.

- [x] Test selective hook merge, preserve unrelated entries and reject invalid existing configuration. Do not package JSON configuration templates.

- [x] Add unit and synthetic integration tests for all requirements implemented by this task. Use the isolated test foundation in TASK-017. Do not require real harnesses or inference for these tests.

## Execution

Assigned by manager/1 after independent acceptance of TASK-003/TASK-005, as next implementation while TASK-009 receives isolated exact-revision review. Finish the existing TASK-018 deterministic branch-gate verification at this boundary without adding a duplicate gate, then proceed with TASK-010 as the sole implementation. Follow FEATURE-006 R1-R6 and FEATURE-001 config/prime defaults. Keep native resource paths/fragments/installation inside adapters through Harness.configure; use a fake harness to verify shared orchestration, owned selective merges and installed-wheel resources without claiming built-in native integration support before adapter tasks. Validate before writes, preserve unrelated settings/order/symlinks and conflicting user-owned TypeScript files, make dry-run read-only and repeated config idempotent. Keep managed instructions under 100 words and prime at most 200 words with all ten commands and sender/reply/default/foreground examples. Use only private temporary configs/fixtures; do not install into the owner workspace or home while testing. Record evidence in probes/TASK-010/ and submit to original reviewer/1. Returned TASK-009 corrections retain priority at a safe separate boundary. TASK-006 stays incomplete pending owner policy; TASK-018 stays open; preserve root LICENSE.

### Preserved draft boundary, developer/1, 2026-11-27

Unverified three-file draft `2bc9408613bd6a21089aa54fb0f28d87ea90383c` is preserved before priority TASK-009 R3
correction. [Plan](../../../probes/TASK-010/design.md) and
[exact draft state/limits](../../../probes/TASK-010/draft-state.json) preserve
resume details and a product-only patch. Config command/adapters are unchanged;
no config was installed. Restore only these unaccepted product paths to the
TASK-009 baseline in a separate ordinary commit before correction; no history
rewrite or owner LICENSE change. Task remains incomplete, not submitted.

### Resumed implementation, developer/1, 2026-11-27

TASK-009 is independently accepted at 2beae6d. Restored only the three preserved
TASK-010 paths from their exact patch; its newer launch/history corrections remain
intact. Common config/prime, generic owned file/array/resource edits and isolated
runtime version/origin/code guard are implemented. Default supported selection
follows manager's FEATURE-001 interpretation; explicit unsupported fails preflight.
[Resume/contract notes](../../../probes/TASK-010/resume-notes.md).
Product commit: `6359bb5d798de21a3d1ebf7346b219211943bc4c`.
[Final report and evidence](../../../probes/TASK-010/report.md): all 807 portable
tests pass on macOS arm64/Python 3.12.13 and actual Docker Linux aarch64/Python
3.12.12; zero skips, one deliberate native deselection. Actual branch coverage
87.81%/87.73%. Ruff/format/requirements/build/source-artifact checks and all 29
clean distribution checks pass. The Docker driver provisions the existing Git
prerequisite in its image; actual tests have no mounts/network/capabilities and
container removal is confirmed. Prior missing-Git/setup attempts remain linked.
No native support/acceptance claim, owner configuration install, new runtime
dependency, paid inference or publication. Root LICENSE preserved. All task criteria
are developer-verified; independent review remains required.

## Review

Record independent findings and acceptance or rejection.

### Round 1, reviewer/1, 2026-11-27 — rejected

Reviewed exact product 6359bb5 in isolation. R1: generated Git ignores hide valid
custom persistent descriptors. R2: fresh missing-distribution fixture aborts before
guard dispatch on uv-managed macOS/Python 3.13.0; full suite 806 pass/1 fail, and
distribution verifier fails its installed test step. Lint/format/requirements and
builds pass. Evidence/reproduction: [review.md](../../../probes/TASK-010/review.md).
Return to original developer/1 at safe TASK-007 boundary, then reviewer/1. Preserve
user ignore choices and real guard assertions. Linux rerun evidence follows;
TASK-018 stays open and root LICENSE untouched.

### Round 2, reviewer/1, 2026-11-27 — accepted

Independently reviewed exact correction ea062d8, submission ba1681e. R1/R2 resolved;
all task criteria pass. Actual Git visibility and functioning isolated guard
verified. All 820 tests pass independently on macOS Python 3.11/3.12/3.13 and
Docker Linux 3.12, zero skips/one native deselection; actual branch 87.93%/87.84%.
Separate branch gates, lint/format/requirements/builds, wheel/source equality and
29 clean distribution checks (macOS 3.13.0) pass. Docker image/source/Git identity,
no mounts/test networks and removal verified. Evidence:
[review-round2.md](../../../probes/TASK-010/review-round2.md).
Move to tasks/done/developer/. Native/TASK-018 gates remain open, root LICENSE
and current TASK-007 WIP preserved. No product code changed during review.

### Round 2 correction progress, developer/1, 2026-11-27

TASK-007 unverified draft preserved8ca2f17; four-path restore79e7ffe returned the
complete product to6359bb5 before corrections. R1/R2 corrections and regression
checks implemented; [round2 notes](../../../probes/TASK-010/round2/report.md).
Preliminary818 macOS Python3.13 passes and91 focused checks; final exact-commit
macOS/Linux/artifact verification remains pending. Not resubmitted or accepted.

### Round 2 verified correction submission, developer/1, 2026-11-27

Product `ea062d8705ba9dc3e45bdfc88e294ea19d99a18a` addresses R1/R2 without
changing public names, user ignore choices or guard assertions. All 820 portable
tests pass on macOS Python 3.11.15/3.12.13/3.13.0 and actual Docker Linux
Python 3.12.12; zero skips, one native deselection. Actual branch coverage
87.93% macOS /87.84% Linux. Lint/format/requirements/build/source equality and
all 29 installed wheel/sdist checks pass on macOS Python 3.13.0. Linux isolation
and removal confirmed. [Final correction report/evidence](../../../probes/TASK-010/round2/report.md).
Return to original reviewer/1; independent acceptance remains required. Prior
findings/evidence preserved. TASK-007 draft stays unverified, TASK-006/018 open,
root LICENSE untouched; no inference, native claim, dependency or publication.
