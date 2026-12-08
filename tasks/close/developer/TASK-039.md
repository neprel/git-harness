---
id: TASK-039
title: Diagnose remaining native lifecycle failures with ordinary processes
role: developer
review_role: reviewer
developer: developer/1
worker: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-002", "git-harness/FEATURE-004", "git-harness/FEATURE-008", "git-harness/FEATURE-011"]
depends_on: ["TASK-032", "TASK-038"]
---

# Remaining lifecycle diagnosis

## Source

CI47839909697/exact5814ae29 failed Mac Claude Channels original timer exit==0:
actual decoded exit+6 after native exit0. Eleven other Mac native cases passed.
Linux reached incomplete OpenCode family controller-return then hit the existing
110min job watchdog. That phase does not prove controller process/tracer/capture/
pytest completion or a passing result. Original reports/logs and qualified final
receipt are under probes/TASK-033/ci-47839909697-*.

Read-only tracing finds worker check_owner before timer work can raise
owner_changed/exit6 when original registration/proof/binding/liveness no longer
verifies. Native End independently finalizes and stops workers. A clean stop
signal normally exits0. This suggests an ordering hypothesis, not the historical
cause. Healthy strace waiting for a retained descendant is already demonstrated
in TASK-032; do not repeat that evidence as a newly discovered defect.

## Acceptance criteria

- [x] Use actual existing worker/ownership logic with ordinary captured owner
  processes and semantic event controls to distinguish clean stop, original
  owner exit before stop, and replacement/unverified owner cases. Retain actual
  exit/category observations and order. No native clients, inference or new
  test/phase time limit. Do not assume every exit6 is expected cleanup.
- [x] Compare demonstrated behavior with current stop/lifecycle requirements.
  Propose the smallest correction only if evidence supports it; distinguish
  normal original-session termination from ownership conflict/uncertainty.
  Do not implement runtime changes, treat conflict6 as success, weaken ownership,
  alter interfaces or retry uncertain operations without manager disposition.
- [x] For OpenCode, reuse TASK-032's accepted actual tracer/root/descendant
  controls and inspect the exact family cleanup and current wait path. Identify
  what retained facts establish and what remains unknown. Avoid redundant
  reproduction of already-known healthy-tracer behavior. Propose a minimal
  additional controlled observation only if it resolves a concrete remaining
  question; no PID broker, monitor/framework, audit removal or speculative fix.
- [x] Record concise reproducible findings/proposed next step and submit to
  original reviewer/1 for independent evidence assessment. Preserve all earlier
  reports and causal limits. No native runs, hosted CI dispatch, push, dependency,
  workflow, deadline or product behavior changes in this investigation.

## Execution

Assigned developer/1; this is the sole active developer task. Evidence in
probes/TASK-039/. Reuse reviewer cache /tmp/task033-review-ci-47839909697/ and
existing raw logs; no duplicate fetch. TASK-033 remains incomplete at0/3.

## Review

Executor findings submitted: probe source/evidence `e8d05975`, actual ordinary
five-case control outcomes0/0/6/6/6 with closed categories and semantic ordering.
Original/successor owners, captured stop, actual timer tick and cleanup verified;
replacement/unknown callback refusal6 retained. Existing shutdown/timer44tests
pass, probe Ruff/format pass. No product files changed or behavioral fix made.
[Findings/reproduction/disposition](../../../probes/TASK-039/README.md)
compare current requirements and accepted zero-exit fixture instructions;
recommend manager/reviewer reconciliation before changing runtime or oracle.
OpenCode reuses TASK-032; last marker does not prove passing result or OS exit.
Proposed bounded actual-result/forced-flags/exits projection is unimplemented.
Historical causes remain unknown; no native/CI/push. LICENSE hash preserved.
Original independent acceptance remains pending.

Assigned reviewer/1. Assess demonstrated findings against approved requirements.

### Independent evidence acceptance — reviewer/1, 2026-12-07

Accepted investigation probe `e8d05975`, submission `e8284be6`; all four criteria
verified. Independently replayed five actual ordinary owner/worker cases, output
byte-equal0/0/6/6/6;44 shutdown/timer tests and Ruff/format pass. Product/workflow
unchanged. Normative zero-source distinction and conditional fixture-only0/6
alternative assessed; manager reports owner approved exact test-only scope, with
implementation/review separate. OC existing-marker bounded result/forced/exits
proposal is minimal for the missing branch fact; TASK-032 evidence reused. See
[independent review](../../../probes/TASK-039/independent-review.md) and raw outputs.
This accepts findings only: no runtime/oracle/source fix or native/CI/push.
Historical causes remain unknown and TASK-033 stays incomplete0/3.
