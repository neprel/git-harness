---
id: TASK-007
title: Implement timer
role: developer
review_role: reviewer
developer: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-004", "git-harness/FEATURE-001"]
depends_on: ["TASK-004", "TASK-005"]
---

# Implement timer

## Objective

Product root: `works/`. Run product commands there. Store investigations in `probes/TASK-007/`.

Implement cron and elapsed interval schedules with shared worker lifecycle.

## Acceptance criteria

- [ ] Cron and interval validation and timezone/DST tests pass.
- [ ] Ticks coalesce and never replay unbounded backlog.
- [ ] Background, stop and timeout behavior match watcher.

- [ ] Implement timer in works/src/git_harness/commands/timer.py; reuse works/src/git_harness/delivery.py and works/src/git_harness/processes.py.

- [ ] Test timer defaults, required schedule selection and explicit overrides from FEATURE-001 R6.

- [ ] Add unit and synthetic integration tests for all requirements implemented by this task. Use the isolated test foundation in TASK-017. Do not require real harnesses or inference for these tests.

## Execution

Assigned by manager/1 as next implementation after TASK-010 finishes exact Linux verification and is submitted to original reviewer/1. Dependencies TASK-004/TASK-005 are accepted. Keep one implementation active and isolate concurrent review at exact revisions. Follow FEATURE-004 R2/R3/R4 and FEATURE-001 R6: exactly one five-field cron or positive interval, timezone-aware local/explicit IANA cron with verified DST behavior, monotonic intervals, first tick only after first interval/next match, scheduled UTC timestamp, no replay/backlog or duplicate scheduled instant, one pending tick and safe unavailable/busy/unknown/owner-change lifecycle. Reuse accepted worker/delivery without adding dependencies or timer.idle events. Verify actual croniter behavior rather than guessing DST rules; use fake clocks plus isolated actual worker/process checks on macOS and Docker Linux. Record results and limits in probes/TASK-007/ and submit to original reviewer/1. Prioritize returned TASK-010 corrections at a safe separate boundary. TASK-006 stays incomplete awaiting own-log policy; TASK-018 native gates remain open; preserve owner LICENSE.

## Review

Record independent findings and acceptance or rejection.

### Preserved draft boundary, developer/1, 2026-11-27

Unverified timer/scheduling and neutral worker draft is preserved before priority
TASK-010 review corrections. [Plan/provenance](../../../../probes/TASK-007/design.md),
[exact state](../../../../probes/TASK-007/draft-state.json) and draft-product.patch
record the boundary. No timer tests ran and lint is not complete. Restore only
these unaccepted product paths to the TASK-010 review baseline, then prioritize
formal findings. Do not restore an old whole product tree after correction.

### Resumed after TASK-010 corrected submission, developer/1, 2026-11-27

TASK-010 corrections product ea062d8 submitted ba1681e to original reviewer.
Restored only the exact four-path TASK-007 draft patch; newer configuration
corrections remain intact. Timer verification/cron and lifecycle tests continue;
no timer acceptance claim. Future returned corrections retain priority.

### Dependency-floor evidence, developer/1, 2026-11-27

[Design/probe evidence](../../../../probes/TASK-007/design.md) records verified
croniter6.0.0 DST wrong-hour scheduling; existing lock7.0.0 passes. Requested
manager approval for existing floor>=7.0.0, no new dependency/lock version.
Common timer tests continue; do not submit until this requirement is resolved.

### Dependency-floor approval, manager/1, 2026-11-27

Approved the existing croniter minimum >=7.0.0 within TASK-007. Isolated versioned
probe evidence reproduces 6.0.0 wrong-hour/extra-match DST behavior; the existing
locked 7.0.0 avoids those regressions. No new dependency or resolved-version change
is authorized. Keep metadata and uv lock requirements consistent. Document/test
actual 7.0.0 gap/fold semantics (including distinct UTC fold instants), rather than
claiming one universal cron policy. Original reviewer verifies evidence, minimum,
all supported Python versions and macOS/Linux timer tests before acceptance.
