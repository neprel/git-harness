---
id: TASK-032
title: Diagnose Linux native controller and capture waits
role: developer
review_role: reviewer
developer: developer/1
worker: developer/1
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

- [x] Preserve exact run/job/case facts and distinguish controller progress,
  process exit, stdio EOF and traced-descendant lifecycle. Reuse original logs.
- [x] Demonstrate any proposed wait/cleanup defect with controlled ordinary
  processes and real I/O; real strace may run only inside existing Linux Docker.
  Do not patch merely because a plausible synthetic scenario exists. Record
  what it proves and what remains unknown about the historical CI.
- [x] Correct only proven test/helper defects with the simplest sufficient
  existing approach. Preserve actual return status, error propagation, network
  audit, original-owner/normal-exit/no-forced-success assertions and cleanup.
  Use minimal content-free observations only where needed to identify the wait.
- [x] No new deadlines/limit inflation, generic framework, workflow/dependency,
  product behavior, host native clients, paid inference or blind matrix replay.
  Native reproduction requires concrete technical necessity and existing
  isolated Linux Docker/local mocks; investigate the narrow failing case only.
- [x] Verify relevant failure/success/I/O paths and obtain original independent
  review before one manager-selected coherent CI push. If no defect is proven,
  report the remaining unknown and concrete next observation rather than
  declaring the historical hang fixed.

## Execution

Assigned developer/1 after TASK-031 acceptance. Keep concise findings and
reproduction instructions in probes/TASK-032/; no report collection framework.

Developer verification2026-12-07, source `f25a2bf2`:

- Preserved historical run/job/case distinctions via original TASK-030/031 logs;
  neither historical controller/tracer/stdio state is known. No historical fix claim.
- Ordinary real-strace control with failed controller7/live tracer proves intended
  descendant lifetime; no daemon-mode/PID-broker change. Separate actual tracer-9
  termination leaves a live stdio holder and old helper blocked before cleanup.
- Minimal `_run_traced` reuse of existing Processes.capture fixes that proven EOF
  error path, preserving exact-f argv, returned status/stdout/stderr, post-spawn
  audit and normal full-descendant lifetime. Prelaunch errors remain original via
  started-child guard and two regressions. No new deadline or runtime behavior.
- Final focused tests67P macOS/66P+1Darwin deselected Linux; real ordinary root0/7
  lifetime, tracer-9 cleanup/output, loopback0/7 acceptance/non-loopback0/7 refusal
  and existing isolation controls pass. Ruff/format/diff/acceptance map pass.
- Actual collection selects4840macOS/4834Linux (not a full-suite result), Native12
  selection unchanged. No native client, paid inference, CI retry/push, workflow/
  dependency/public interface or owner-state change. All owned containers removed.

[Findings and exact source/evidence identities](../../../probes/TASK-032/README.md)
retain the failed early instantaneous-death probe and corrected positive-state
observation; no limit inflation. Original independent review pending.

## Review

Assigned reviewer/1. Independently verify causal limits, reproduced defect,
minimal correction and preserved functional/audit/cleanup assertions.


### Scope clarification — manager/1

A tracer intentionally follows descendants; controller completion alone is not
audit completion. The controlled ordinary-process observation had controller
exit7, a held live child and a pending traced helper until explicit child release.
It does not identify either historical CI's inner state. Assess whether this
FAILED-controller path prevents required error cleanup/status propagation; do
not shortcut successful descendant lifetime or truncate audit for a passing
result. If no minimal proven correction preserves those contracts, report the
next concrete observation instead of rearchitecting the runner.


### Minimal implementation decision — manager/1

Do not implement a daemon-tracer mode, TracerPid-based census/signaling subsystem
or new PID broker on the current evidence. The root7/tracer-alive experiment
alone does not justify changing intentional descendant audit lifetime. Assess
the separate already-exited tracer plus held stdio path using existing capture,
or identify the smallest content-free observation in existing reports. Preserve
unknown historical cause; no speculative architecture change.


### Distinct already-exited-tracer control

Developer separately killed the real default-f tracer at an ordinary Python
tracee's explicit readiness boundary. Popen.wait returned-9, the tracee still
held stdio, and the old helper could not reach cleanup/return until manual
tracee release. Exact output/status and existing audit file were retained.
See /tmp/task032-tracer-exit-control.py and .log; no native client ran. This is
a different error/EOF path from intentional live-tracer descendant waiting.
A minimal reuse of existing file capture may address it with unchanged tracer
flags; verify successful full-audit and failed-root/error-cleanup semantics.
Neither control proves the cause of either historical CI stall.


### Independent acceptance — reviewer/1,2026-12-07

Accepted exact source `f25a2bf2`, submission `9211200e`; all five criteria verified.
Independently reproduced old actual-tracer-exit/held-stdio defect in private Linux
Docker, then corrected-9/exact-output/owned-cleanup without manual release.
Healthy actual tracer/controller0/7 natural descendant lifetime and real positive/
negative network audits pass. Independent focused67Mac/66Linux+1Darwin deselected,
Ruff/format/diff pass. All evidence/source hashes and unchanged tracer argv AST
verified. Early prelaunch-error masking finding closed by started-child guard
and missing-executable/spool-error regressions. No broker/daemon/census/timers.
See [original independent review](../../../probes/TASK-032/independent-review.md),
[ordinary Linux output](../../../probes/TASK-032/independent-linux-controls.log)
and [isolation identity](../../../probes/TASK-032/independent-container.json).
Historical CI inner causes remain unknown; no healthy-wait fix/full-suite/native
matrix claim. Container removed/absence verified; no coding-client/CI/push action.
Owner LICENSE/AGENTS.md/peer edits and earlier failed evidence/history preserved.
Moved atomically without overwrite to done/developer, original identities and
both accepted dependencies retained. Manager selects next coherent CI push.
