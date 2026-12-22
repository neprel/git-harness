---
id: TASK-078
title: Restore saved triggers after verified managed registration
priority: 1
estimate_status: agreed
points: 5
worker: developer/1
reviewer: reviewer/2
change: CHANGE-018
specs: ["git-harness/FEATURE-006#R7", "git-harness/FEATURE-002#R4", "git-harness/FEATURE-004#R6"]
depends_on: ["TASK-077"]
---
# Objective
Recreate missing saved triggers once per managed run after fresh native registration, without hook blocking or a restart daemon.

## Scope
Reuse Core launch receipt/current-owner confirmation outside Native hooks and their target locks. No endpoint/model-turn wait. Empty definitions keep ordinary child.wait; configured runs observe only until first verified current registration or exit, restore detached via installed invocation/typed options, then ordinary wait permanently. Reuse existing exclusion/stop/GC and target owner. Handle partial operational startup failure, fast native exit and stale/unknown records; no continual restart after manual stop. Fresh interval/inactivity clock and next future cron, no offline backlog.

## Acceptance criteria
- [ ] All five managed adapter launch paths use the same Core confirmation boundary; only git-harness run (including MCP terminal run) restores, not ordinary native hooks/reload/session-switch.
- [ ] No triggers before verified registration; no hook deadline/lock deadlock, endpoint prerequisite, model prompt, new daemon/registry or registered-TUI busy polling.
- [ ] Only missing definitions start detached; equivalent current workers/concurrent save do not duplicate. Native fast exit cannot leak a new worker or stop a successor.
- [ ] Invalid setup refuses prelaunch; one operational definition failure is diagnostic, preserves its definition and does not kill TUI or block independent valid definitions. Check separates saved/not-running/unknown; native exit/finalization semantics preserved.
- [ ] Controlled owned-process lifecycle/real I/O tests and affected integration checks pass; original R2 review accepts exact source.

## Progress
Active:077 closed at acceptedb38e5a36;082 closed at acceptedc4673735. Developer/1 assigned approved018 managed restoration, agreed5-point estimate settled. Next implement common verified-receipt boundary with owning controlled-process checks; no repeated grant or estimate needed.
Mind(manager): NORM001 and existing native-oracle/binding/lifecycle research notes reused; capture none (approved scope allocation).

## Review request
Initial submission to review/.unassigned with exact task-owned revision, affected checks and minimal evidence; manager routes reviewer2. Corrections return directly to original reviewer2. Final integrated gates remain in081, not repeated component-wide inventories.

## Review
Pending.

## Decisions
Owner approved exact independent-PASS CHANGE018 packet ddf6436f4e5755f1ea7c51f94f5cb44974529618 on2026-12-22, including SDK/dependency and36-point plan. This assignment grants routine implementation, relevant isolated tests/local task-owned commits and corrections without intermediate approvals. Do not stage peer work, mutate owner profiles, use real inference, install an additional dependency/framework, push/tag/publish or create PRs. Escalate material scope/risk/effort changes under PLANNING; stop after sufficient acceptance. Manager owns remote integration/release. Preserve confirmed source/uncertainty/history/cleanup boundaries.

## Estimation
Developer/1 proposes **5 points**; initial planning **5 points** preserved. Named reviewer: reviewer/2. This is a current remaining-release prerequisite, not product acceptance or retrospective agreement.
Reuse the common Core launch receipt/current-owner boundary and077 typed definitions/worker starts. Main uncertainty is ordering registration, detached starts and fast native exit without hook locks or successor cleanup; controlled real-I/O lifecycle tests cover this without a new daemon or five separate restoration engines. Comparables: TASK-075 (5, verified process association across adapters) and TASK-066 (8, broader identity replacement); this extends the existing boundary rather than replacing it.
Mind(developer estimation): recalled NORM001, saved-config-runtime-identity, worker-termination-cleanup and native-oracle-contract using focused rg/semtools retrieval; capture none (sizing approved scope, no new reusable technical finding).
Reviewer/2 agrees **5 points** (initial 5 preserved). Single Core `launch.interactive()` receipt confirmation boundary covers all five managed adapters outside native hooks and locks, reusing `TASK-077` definitions and existing worker leases; risk is bounded to fast-exit/partial-failure ordering and `check` visibility, matching comparable `TASK-075` (5). Mind(reviewer/2): reused NORM-001, `registration-digest-and-run-boundaries`, `worker-termination-cleanup`; capture none.
