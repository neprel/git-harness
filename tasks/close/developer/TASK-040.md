---
id: TASK-040
title: Apply approved lifecycle test clarification and bounded cleanup facts
role: developer
review_role: reviewer
developer: developer/1
worker: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-008", "git-harness/FEATURE-011"]
depends_on: ["TASK-039"]
---

# Native verification corrections

## Source

Owner explicitly approved “Да, поправить только тест” for controlled macOS
Claude End acceptance of original timer0 or6, conditional on all existing
normal native exit, original timer cleanup and automatic history proof. See
TASK-033 decision record and FEATURE-011 R7 clarification. This supersedes
TASK-031/038 zero-only preservation solely in that fixture context; runtime and
other helper contexts retain their semantics. Historical+6 cause stays unknown.

TASK-039 demonstrates ordinary actual worker ordering0/0/6/6/6 and reuses
TASK-032 tracer controls. Reviewer finds bounded existing OC result/forced/exits
facts necessary to distinguish normal from failed/forced cleanup at the same
controller-return marker. The phase alone did not distinguish these branches;
this observation is not a historical hang fix or process/tracer completion proof.

## Acceptance criteria

- [x] Implement fixture-only Claude0/6 acceptance in the exact controlled End
  scenario. Keep default/other helper contexts strict and preserve original PID,
  birth/filter/event validation, wait, actual signed status and normal native0.
  Do not mark success until existing alive-before/dead-after/no-records/unchanged
  descriptor, automatic End history/prefix/cursor/manual-noop and no-forced-cleanup
  assertions all pass. Retain unknown/replacement negatives and reject other
  statuses/signals. Never label exit6 as original_worker_exit_zero=True.
- [x] Verify actual ordinary helper0/6 and rejection paths, plus each required
  functional proof failing independently; no mere status-only success. Preserve
  all product behavior, worker conflict6 handling, interfaces, timing and pins.
- [x] At the existing OC controller-return incomplete-report write only, retain
  bounded actual result enum, forced_tui/forced_server booleans and existing
  tui_exit/server_exit signed integers or unknown. Same existing file/phase and
  incomplete non-success semantics; no raw logs/PIDs/process census/new collector,
  monitor, audit removal or tracer lifetime change. Verify both normal and
  failed/forced branches, typed unknown handling and normal final overwrite.
- [x] Submit exact verified work to original reviewer/1. No harness launches,
  paid inference, hosted CI dispatch or push. Preserve historical source/review/
  failed runs and all unverified causal limits. Stop at this approved scope.

## Execution

Assigned developer/1 once TASK-039 is independently accepted. This is the next
sole developer task; do not start before its dependency is in done/.
Evidence in probes/TASK-040/. Owner approval is already obtained for the narrow
Claude fixture change; manager authorizes the stated minimal OC observation.

## Review

Executor source `48f719c5` exact seven works files plus two source-guard artifacts.
Final183 focused tests pass, broader1781 pass before seven additional OC controls
(included in final183); actual ordinary Darwin0/6/7/SIGTERM default/controlled,
each lifecycle proof0/6, typed unknown/replacement/privacy/final overwrite tested.
Ruff/format/diff and exact AST scope guards pass. No runtime/workflow/pin/audit/
wait or dependency changes. No native/CI/push. Root LICENSE hash preserved.
[Evidence/reproduction/limits](../../../probes/TASK-040/README.md).
Historical causes and TASK-033 acceptance remain unresolved. Original independent
acceptance pending; executor does not approve this task.

Assigned reviewer/1 for independent owner-scope and functional verification.

### Independent acceptance — reviewer/1, 2026-12-08

Accepted exact source `48f719c5`, submission `3fc6f0e0`; all four criteria
verified against owner-approved current FEATURE-011 R7. Independent183 focused
tests, Ruff/format8 and source/AST guards pass. Actual ordinary helper contexts,
each full functional proof for0/6, defaultstrict and truthfulstatus, OC bounded
normal/failed/forced/unknown/privacy/final-overwrite verified. Exact9submitted
paths match; runtime/workflow/audit/waits/history tail unchanged. See
[independent review](../../../probes/TASK-040/independent-review.md) and raw output.
No reviewer product/source edit/native/CI/push; historical causes unknown, prior
evidence preserved, TASK-033 remains incomplete0/3.
