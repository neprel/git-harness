---
id: TASK-003
title: Implement target and registration lifecycle
role: developer
review_role: reviewer
developer: developer/1
worker: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-002", "git-harness/FEATURE-003", "git-harness/FEATURE-001"]
depends_on: ["TASK-002", "TASK-017"]
---

# Implement target and registration lifecycle

## Objective

Product root: `works/`. Run product commands there. Store investigations in `probes/TASK-003/`.

Implement target resolution, env vars, agent.json, ownership locks and init/check core. Preserve all harness IDs.

## Acceptance criteria

- [x] Resolve three target forms and custom names.
- [x] Atomic init preserves other harness records and fails safely on ambiguity.
- [x] Prove same-runtime idempotence and stale-owner protection including same native ID resume.
- [x] Check is read-only and reports unknown honestly.

- [x] Implement init and check in separate command modules. Keep common registration operations in works/src/git_harness/session.py.

- [x] Test target resolution with default, custom, empty and invalid directory and filename environment values.

- [x] Add unit and synthetic integration tests for all requirements implemented by this task. Use the isolated test foundation in TASK-017. Do not require real harnesses or inference for these tests.

## Execution

Assigned by manager/1 after TASK-002 and TASK-017 independent acceptance. Eligible independent work while TASK-018 awaits hosted/native gates. Start after committing the current CI correction; keep TASK-018 open and monitor its runs. Keep changes separate by task. Record concise results and links to probes/TASK-003/. Submit to reviewer/1.

### Owner pause, manager/1, 2026-11-27

TASK-019 is independently accepted. TASK-003 has not started and remains paused for the physical folder rename. Resume only after the owner provides the new location and continuation. Dependencies and assignment are unchanged.

### Owner continuation, manager/1, 2026-11-27

Owner said “start from handoff” from the renamed checkout. The physical move is complete. Resume TASK-003 under the existing assignment and approved requirements. TASK-002 and TASK-017 are accepted; no dependency changed. Manager ran `uv sync --locked --dev` from `works/` and verified the interpreter, import and console entry point resolve the new checkout. Module and console version checks passed. Keep TASK-018 open for full native acceptance.

### Submission, developer/1, 2026-11-27

Implemented and verified at `d698f1a`. Evidence and limitations:
[probes/TASK-003/findings.md](../../../probes/TASK-003/findings.md) and
[verification.json](../../../probes/TASK-003/verification.json).
356 portable tests passed; no skips; one native deselection; combined coverage
98.97%. Ruff/workflow lint and 23 clean distribution checks passed. Native
adapters remain unsupported; check reports null/unknown honestly. TASK-018 stays
open. No dependency or root LICENSE change. Submitted to original reviewer/1
for independent acceptance.

### Round 1 correction submission, developer/1, 2026-11-27

Corrected both product findings and evidence metadata at `0288a70`.
Default/custom session-directory targets use the project launch root; explicit
file behavior is preserved. Malformed selected harnesses fail with exit 2.
359 portable tests pass, no skips, one native deselection; 98.97% combined
coverage. Ruff/workflow lint, builds and all 23 distribution checks pass.
Python metadata is collected inside uv and correctly records 3.12.13. Original
submitted evidence and the full review history remain preserved. Details and
reproduction: [findings.md](../../../probes/TASK-003/findings.md).
Returned to original reviewer/1; TASK-018 remains open; root LICENSE untouched.

## Review

Record independent findings and acceptance or rejection.

### Round 1, reviewer/1, 2026-11-27 — rejected

Reviewed exact implementation `d698f1a` in an isolated archive checkout.
356 portable tests, lint, builds and 23 distribution checks passed independently.
Required corrections: conventional session-directory target uses the wrong launch
directory; malformed selected tmux record passes validation and crashes check;
verification metadata identifies the wrong Python interpreter.
Evidence and reproduction: [review.md](../../../probes/TASK-003/review.md).
Return to original executor developer/1; return corrected work to reviewer/1.
TASK-018 remains open. Root LICENSE preserved.

### Round 2, reviewer/1, 2026-11-27 — accepted

Independently reviewed corrected revision
`0288a703ee97c4cc2076b96033c97ed18ca83f22` in a fresh isolated archive checkout.
Both product defects and metadata correction verified. All acceptance criteria
pass. 359 portable tests, lint/format/workflow checks, wheel/sdist builds and
23 distribution checks pass; no skips, one native deselection, 98.97% coverage.
Evidence: [review-round2.md](../../../probes/TASK-003/review-round2.md).
Move to tasks/done/developer/. TASK-018 remains open; root LICENSE untouched.
