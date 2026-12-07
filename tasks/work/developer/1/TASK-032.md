---
id: TASK-032
title: Diagnose Linux native controller and capture waits
role: developer
review_role: reviewer
developer: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-011"]
depends_on: ["TASK-030", "TASK-031"]
---

# Diagnose Linux native controller and capture waits

## Source and scope

Owner reports failed/hanging CI; existing R6 requires semantic functional waits
and one overall job watchdog, not additional per-case timers. TASK-030 and031
are independently accepted; their qualified historical records remain unchanged.

47775672633 stopped producing results in Antigravity after four completed
adapters;47788606508 stopped in OpenCode after Codex/Claude passed. Both were
manager-canceled after a separate failure. Neither log identifies the inner
blocking call; different controller stages do not establish a common cause.

Inspect shared tests/support/native_isolation.py traced capture and existing
Processes helpers plus relevant controller waits. A traced parent waiting for
descendants or inherited stdout before cleanup is a hypothesis, not a diagnosis.

## Acceptance criteria

- [ ] Preserve exact run/job/case facts and distinguish controller progress,
  process exit, stdio EOF and traced-descendant lifecycle. Reuse original logs.
- [ ] Demonstrate any proposed wait/cleanup defect with controlled ordinary
  processes and real I/O; real strace may run only inside existing Linux Docker.
  Do not patch merely because a plausible synthetic scenario exists. Record
  what it proves and what remains unknown about the historical CI.
- [ ] Correct only proven test/helper defects with the simplest sufficient
  existing approach. Preserve actual return status, error propagation, network
  audit, original-owner/normal-exit/no-forced-success assertions and cleanup.
  Use minimal content-free observations only where needed to identify the wait.
- [ ] No new deadlines/limit inflation, generic framework, workflow/dependency,
  product behavior, host native clients, paid inference or blind matrix replay.
  Native reproduction requires concrete technical necessity and existing
  isolated Linux Docker/local mocks; investigate the narrow failing case only.
- [ ] Verify relevant failure/success/I/O paths and obtain original independent
  review before one manager-selected coherent CI push. If no defect is proven,
  report the remaining unknown and concrete next observation rather than
  declaring the historical hang fixed.

## Execution

Assigned developer/1 after TASK-031 acceptance. Keep concise findings and
reproduction instructions in probes/TASK-032/; no report collection framework.

## Review

Assigned reviewer/1. Independently verify causal limits, reproduced defect,
minimal correction and preserved functional/audit/cleanup assertions.
