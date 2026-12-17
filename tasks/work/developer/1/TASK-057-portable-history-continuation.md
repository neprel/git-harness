---
id: TASK-057
title: Continue portable conversation history across computers and harnesses
priority: 2
points: 8
worker: developer/1
reviewer: reviewer/1
change: CHANGE-015
specs: ["git-harness/FEATURE-002#R6", "git-harness/FEATURE-003#R1", "git-harness/FEATURE-005#R2", "git-harness/FEATURE-005#R4", "git-harness/FEATURE-005#R5", "git-harness/FEATURE-005#R6", "git-harness/FEATURE-005#R7"]
depends_on: []
---

# Objective

Implement the owner-approved Git handoff: normal exit/checkpoint A, commit/push,
pull B, run the chosen harness B and continue saved conversation with B's local
profile/model. No manual sync/export/import step or source-machine files needed.

## Scope

Follow approved coordinated CHANGE-015 and its exact reviewed replacements.
First document the minimal versioned shared/local serialization mapping in existing
works/docs/history.md. Cover portable event/provenance/projection data versus native
lookup cursors/context, all retained local checkpoint/import references, durable
publication/recovery, valid version1 reading and receiving new-session selection.
Request independent mapping review before product source implementation. Mapping
review is an intermediate gate within this task, not a new process/artifact.

After mapping acceptance, implement only the approved shared/local split and Core
continuation, with adapter-local native behavior. Preserve content/event IDs/order,
losses and prefix/projection boundaries. Keep machine-specific origin/owner/import
state under the existing ignored runtime and lease. Reuse local session after
verified unchanged import; preserve exact local resume/conflicting writer/uncertain
import guards. Do not inspect or require proof of remote inactivity for a fixed
snapshot. Preserve default/custom target/profile and environment-configured names.
No live synchronization, automatic divergent merge, source model/config transfer,
extra registry/service/dependency/public command, user migration command, transcript
redaction, Git-history rewrite or owner runtime repair.

Finish the bounded TASK-053 Codex fixture correction before starting this task's
mapping so intermediate source/evidence identities remain clear. This sequencing
is coordination, not a fake completion dependency: TASK-053/054 integrated acceptance
remains pending, and mapping may proceed while the reviewer examines diagnostics.
Do not edit approved CHANGE-014/015 requirement content or apply current specs.

## Acceptance criteria
- [ ] Existing history documentation defines the smallest shared/local serialization and recovery mapping; reviewer independently accepts it before product source changes.
- [ ] Normal run on an independent receiving checkout/native profile materializes saved context without source-native files, source paths, model transfer or manual transfer commands.
- [ ] Newly written shared metadata has no machine-specific native paths/process data; canonical content/provenance and valid version1 reading are preserved without rewriting segments or Git history.
- [ ] Unchanged local reuse, same-harness/cross-harness receiving, default/custom profiles/names, preview immutability, local writer/import conflicts and interrupted durable publication retain their functional checks.
- [ ] Required ordinary tests, adapter common-format export/import and one composed actual isolated mock-backed Git handoff supply independent acceptance evidence without a new all-pairs native matrix.
- [ ] User/agent documentation explains automatic continuation and shared versus local files accurately; independent final review accepts exact source and material limitations.

## Execution

Manager2026-12-17 assignment follows owner explicit approval and reviewer/1
CHANGE-015 requirements PASS. First actionable stage is documentation mapping;
product source awaits independent mapping acceptance. Native diagnostics/acceptance
must use approved isolated Linux Docker/hosted macOS with local mocks, no host
native clients or paid inference. No Native attempt or full CI rerun is granted
by the initial mapping assignment; manager sequences evidence after concrete
OpenCode startup blocker diagnosis. Existing cancelled CI is not passing proof.

## Review request

Reviewer/1: review the initial mapping against CHANGE-015 before source work, then
independently review completed behavior/affected regressions when formally submitted.
Preserve original points, task identity, all failed/accepted evidence and history.

## Review

Pending implementation mapping.

## Decisions

Owner2026-12-17: "portable history spec approved". Approved scope is the exact
confirmed TASK-055/R1 Git handoff; no further generic approval question is needed.
CHANGE-015 preserves coordinated CHANGE-014 defaults and warning policy. Do not
apply successors until required tasks and base reconciliation satisfy lifecycle.
Automatic run configuration is separate TASK-056 and not included here.
