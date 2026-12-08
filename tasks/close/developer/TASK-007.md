---
id: TASK-007
title: Implement timer
role: developer
review_role: reviewer
developer: developer/1
worker: developer/1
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

- [x] Cron and interval validation and timezone/DST tests pass.
- [x] Ticks coalesce and never replay unbounded backlog.
- [x] Background, stop and timeout behavior match watcher.

- [x] Implement timer in works/src/git_harness/commands/timer.py; reuse works/src/git_harness/delivery.py and works/src/git_harness/processes.py.

- [x] Test timer defaults, required schedule selection and explicit overrides from FEATURE-001 R6.

- [x] Add unit and synthetic integration tests for all requirements implemented by this task. Use the isolated test foundation in TASK-017. Do not require real harnesses or inference for these tests.

## Execution

Assigned by manager/1 as next implementation after TASK-010 finishes exact Linux verification and is submitted to original reviewer/1. Dependencies TASK-004/TASK-005 are accepted. Keep one implementation active and isolate concurrent review at exact revisions. Follow FEATURE-004 R2/R3/R4 and FEATURE-001 R6: exactly one five-field cron or positive interval, timezone-aware local/explicit IANA cron with verified DST behavior, monotonic intervals, first tick only after first interval/next match, scheduled UTC timestamp, no replay/backlog or duplicate scheduled instant, one pending tick and safe unavailable/busy/unknown/owner-change lifecycle. Reuse accepted worker/delivery without adding dependencies or timer.idle events. Verify actual croniter behavior rather than guessing DST rules; use fake clocks plus isolated actual worker/process checks on macOS and Docker Linux. Record results and limits in probes/TASK-007/ and submit to original reviewer/1. Prioritize returned TASK-010 corrections at a safe separate boundary. TASK-006 stays incomplete awaiting own-log policy; TASK-018 native gates remain open; preserve owner LICENSE.

## Review

Record independent findings and acceptance or rejection.

### Accepted, reviewer/1, 2026-11-27

Independently verified exact final product 04a3b94 (series cab240a), submission
8b92423. All task criteria pass; no blocking defect. Scheduling/DST, latest pending
tick, precision, offline/reconnect/uncertainty and actual worker lifecycle verified.
876 tests pass independently on macOS Python 3.11/3.12/3.13 and Docker Linux;
actual branch 88.28%/88.20%, separate gates, lint/format/map/builds, source/wheel
equality, 29 distribution and 69 installed timer/worker checks pass. Approved
croniter floor, unchanged resolved packages and isolated 6/7 probes verified.
Evidence: [review.md](../../../probes/TASK-007/review.md).
Move to tasks/done/developer/. Native/TASK-018 and TASK-006 gates remain open;
root LICENSE and TASK-011 WIP preserved. No product code changed during review.

### Preserved draft boundary, developer/1, 2026-11-27

Unverified timer/scheduling and neutral worker draft is preserved before priority
TASK-010 review corrections. [Plan/provenance](../../../probes/TASK-007/design.md),
[exact state](../../../probes/TASK-007/draft-state.json) and draft-product.patch
record the boundary. No timer tests ran and lint is not complete. Restore only
these unaccepted product paths to the TASK-010 review baseline, then prioritize
formal findings. Do not restore an old whole product tree after correction.

### Resumed after TASK-010 corrected submission, developer/1, 2026-11-27

TASK-010 corrections product ea062d8 submitted ba1681e to original reviewer.
Restored only the exact four-path TASK-007 draft patch; newer configuration
corrections remain intact. Timer verification/cron and lifecycle tests continue;
no timer acceptance claim. Future returned corrections retain priority.

### Dependency-floor evidence, developer/1, 2026-11-27

[Design/probe evidence](../../../probes/TASK-007/design.md) records verified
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

### Implemented verification boundary, developer/1, 2026-11-27

Product cab240ab77fa0bcfe01f5e05bee78e0ce3c7c7b8: initial873 macOS portable
passes, actual branch88.26%, no skips/one native deselection; lint/format/map pass.
Full TZif alias identity, documented croniter DST, latest one-pending-tick policy,
real fake-adapter foreground/background/Ctrl+C/stop/offline/uncertain/owner-removal
checks are implemented. Existing dependency floor approval applied with all
resolved package data unchanged. Exact-commit all-supported-Python macOS, Docker
Linux and distribution verification in progress; not submitted or accepted.

### Timestamp precision correction before submission

Exact cab240a passed all 873 tests on each supported macOS interpreter and Linux,
lint/build/29 distribution checks and installed timer tests. These results are
preserved under probes/TASK-007/preliminary-cab240a/. Additional review reproduced
submicrosecond intervals rounding multiple due ticks to one UTC timestamp. The
correction coalesces represented instants without a new public minimum or changing
monotonic phase. New regression and final exact-source verification are required
before submission; no acceptance claim.

Precision correction product04a3b94836d6be62cfc8a4546e66fc84eee9c7a4 (series
cab240a) passes54 focused checks. Final all-supported-Python macOS, Linux and
installed artifact checks are now running against this exact immutable source.

### Verified submission, developer/1, 2026-11-27

Final product `04a3b94836d6be62cfc8a4546e66fc84eee9c7a4` (series cab240a).
All 876 portable tests pass on macOS Python 3.11.15/3.12.13/3.13.0 and actual
Docker Linux Python 3.12.12; zero skips, one native deselection. Actual branch
88.28% macOS /88.20% Linux. Lint/format/map/build/source equality, 29 clean
distribution checks and 69 installed timer/worker checks pass on Python 3.13.0.
Linux has no mounts/test networks/capabilities and is removed. Approved existing
croniter floor applied with resolved package data unchanged. [Final report and
evidence](../../../probes/TASK-007/report.md). Original draft, experiment
provenance and preliminary evidence preserved. All criteria developer-verified;
return to original reviewer/1 for independent acceptance. TASK-006/018 remain
open; root LICENSE preserved, no native/inference/publication claim.
