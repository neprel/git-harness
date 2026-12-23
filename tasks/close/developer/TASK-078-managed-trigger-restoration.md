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
- [x] All five managed adapter launch paths use the same Core confirmation boundary; only git-harness run (including MCP terminal run) restores, not ordinary native hooks/reload/session-switch.
- [x] No triggers before verified registration; no hook deadline/lock deadlock, endpoint prerequisite, model prompt, new daemon/registry or registered-TUI busy polling.
- [x] Only missing definitions start detached; equivalent current workers/concurrent save do not duplicate. Native fast exit cannot leak a new worker or stop a successor.
- [x] Invalid setup refuses prelaunch; one operational definition failure is diagnostic, preserves its definition and does not kill TUI or block independent valid definitions. Check separates saved/not-running/unknown; native exit/finalization semantics preserved.
- [x] Controlled owned-process lifecycle/real I/O tests and affected integration checks pass; original R2 review accepts exact source.

## Progress
Ready for independent review on 2259cb5613325b65b3ec6bd24e57ea734d1cf6c1, ref verification/task-078-managed-restoration (9 paths atop acceptedc4673735; live parity). Common Core waits only for a fresh committed current launch receipt/owner or child exit when saved definitions exist, outside hook/mutation locks; empty definitions keep existing blocking wait. Reconcile once with installed typed worker bootstrap, existing exclusion/association guards, captured-owner recheck before each start and normal blocking wait thereafter. No endpoint/model prerequisite, ongoing restart, hook changes, daemon or registry.
Check adds read-only saved_triggers statuses running/not-running/unknown separately from native availability. Named operational failures go to existing diagnostics, preserve configuration and allow independent starts. Self-finalizing wrapper exit racing initialization stops only captured original workers. Invalid typed setup refuses pre-spawn. Existing timer/quiet initialization provides fresh clocks and next-future cron, no stored deadlines/backlog.
Checks:892 affected Core/session/worker/adapter/CLI/real-process integration tests PASS on Darwin (48.85s); final full saved-definition module61 PASS after adding read-only CLI-status proof. Isolated network-none Linux ARM64 Core/restoration/worker controls186 PASS (37.01s), container removed. Full run-command module55 PASS includes actual file-gated registration, unknown endpoint, partial startup failure, manual-stop/no-restart, unconfirmed launch and exit-during-start cleanup. Ruff360/format, requirements map PASS. Fresh wheel/sdist verify_distribution29/29 PASS; all111 Python source files match both artifacts. No Native coding-client, owner-profile, dependency/version/workflow, push or PR changes; full integration/coverage/release remains081.
Resolved local findings: JSON integer vs CLI float execution settings initially mismatched bootstrap hashes; execution-only normalization and fixed-decimal duration arguments preserve typed public config. Canonical saved inactivity fixture now uses existing ignored-option defaults. Two existing Git-handoff fixtures needed explicit portable-file inclusion after approved082 default ignores; existing handoff controls pass without transferring private runtime. No historical Native cause claimed.
Mind(developer): recalled NORM001, worker-termination-cleanup and saved-config-runtime-identity; reused approved receipt/lifecycle and existing scoped fixture lessons. Captured the typed numeric/CLI bootstrap boundary in shared-role .notes/saved-config-runtime-identity.md with exact source/tests.

## Review request
Initial independent review of exact2259cb56 against approved018 FEATURE006R7 and five ACs; R2 intended. Verify fresh receipt/current-owner confirmation, no restore before publication/outside managed run, once-only blocking-wait transition, typed installed bootstrap/duplicate exclusion, partial failure and original-owner cleanup/fast-exit guards, and saved status read-only semantics. No Native qualification inference from synthetic real-process controls. Agreed5-point estimate preserved; integrated all-five Native/full release remains081.

## Review
ACCEPTED by `reviewer/2` on exact revision `2259cb5613325b65b3ec6bd24e57ea734d1cf6c1` (`verification/task-078-managed-restoration`, 9 paths atop accepted `c4673735`, live byte parity verified, `git diff --check` clean, agreed 5-point estimate preserved) against approved `CHANGE-018` (`FEATURE-006#R7`, `FEATURE-002#R4/#R5`, `FEATURE-004#R6`).

- **Verified boundaries**:
  - `launch.interactive()` (`launch.py:626-640`) skips observation completely when saved definitions are empty, otherwise uses `wait_registration()` (`launch.py:455-495`) to observe only until the first fresh committed `launch["receipt"]` + live `registered_owner` + `initialized()` + non-pending label (or child exit), restores once outside native hooks and `mutation_lock(target)`, then enters plain blocking `child.wait()` permanently (no registered-TUI polling, no manual-stop auto-restart, no endpoint/model prerequisite, no daemon/registry).
  - `triggers.definition_start()` (`triggers.py:347-408`) builds detached invocations from `installed_invocation()` + typed saved fields (casting execution numerics to float to match CLI `duration()` hashes, handling `unavailable_timeout=0`/`never` cleanly; never replaying saved PID commands).
  - `triggers.restore()` (`triggers.py:411-447`) rechecks `child.poll()`, `registered_owner()`, and `require_definition()` before each start, skips already-running saved definitions, refuses `unknown` workers conservatively, logs per-definition operational failures to `diagnostics.log` without killing the TUI or blocking independent definitions, and preserves failed definitions. `launch.py:652-666` performs original-owner-only `stop_workers()` cleanup for `finalizes_history=True` wrappers if exit raced detached start.
  - `session.check_registration()` (`session.py:1145-1148`), `triggers.summaries()` (`triggers.py:450-489`), and `commands/check.py:42-44` expose read-only `saved_triggers` (`running`/`not-running`/`unknown` + `worker_ids`) separately from native availability without modifying files.
- **Independent checks**: Ran `631` affected tests on Darwin ARM64 (`328` run/trigger/launch/session/worker/watcher unit+real-process integration + `303` CLI/CI-release checks — all PASS, 0 skips), Ruff lint + format on all 7 modified Python files, `scripts/report_ci.py --requirements` (PASS), and verified all 5 modified source files byte-identical inside rebuilt `works/dist/git_harness-1.0.6-py3-none-any.whl` and `git_harness-1.0.6.tar.gz` against `2259cb56`. Reused developer's isolated network-none Linux ARM64 `186`-pass and `29/29` `verify_distribution` checks proportionally.
- **Findings**: Zero `BLOCKER`, zero `DEBT`, zero `SUGGESTION`. No Native client qualification inferred from synthetic controls; full integrated Native/CI/release gates remain `TASK-081`.
- **Mind(reviewer/2)**: Reused `NORM-001`, `registration-digest-and-run-boundaries`, `worker-termination-cleanup`; no new shared note needed.

## Decisions
Owner approved exact independent-PASS CHANGE018 packet ddf6436f4e5755f1ea7c51f94f5cb44974529618 on2026-12-22, including SDK/dependency and36-point plan. This assignment grants routine implementation, relevant isolated tests/local task-owned commits and corrections without intermediate approvals. Do not stage peer work, mutate owner profiles, use real inference, install an additional dependency/framework, push/tag/publish or create PRs. Escalate material scope/risk/effort changes under PLANNING; stop after sufficient acceptance. Manager owns remote integration/release. Preserve confirmed source/uncertainty/history/cleanup boundaries.

## Estimation
Developer/1 proposes **5 points**; initial planning **5 points** preserved. Named reviewer: reviewer/2. This is a current remaining-release prerequisite, not product acceptance or retrospective agreement.
Reuse the common Core launch receipt/current-owner boundary and077 typed definitions/worker starts. Main uncertainty is ordering registration, detached starts and fast native exit without hook locks or successor cleanup; controlled real-I/O lifecycle tests cover this without a new daemon or five separate restoration engines. Comparables: TASK-075 (5, verified process association across adapters) and TASK-066 (8, broader identity replacement); this extends the existing boundary rather than replacing it.
Mind(developer estimation): recalled NORM001, saved-config-runtime-identity, worker-termination-cleanup and native-oracle-contract using focused rg/semtools retrieval; capture none (sizing approved scope, no new reusable technical finding).
Reviewer/2 agrees **5 points** (initial 5 preserved). Single Core `launch.interactive()` receipt confirmation boundary covers all five managed adapters outside native hooks and locks, reusing `TASK-077` definitions and existing worker leases; risk is bounded to fast-exit/partial-failure ordering and `check` visibility, matching comparable `TASK-075` (5). Mind(reviewer/2): reused NORM-001, `registration-digest-and-run-boundaries`, `worker-termination-cleanup`; capture none.

Manager closure (2026-12-22): accepted exact2259cb56, all component AC independently satisfied; agreed5 preserved, zero findings/debt. Integrated Native/CI/release remains081.079 dependency satisfied. Mind(manager): reused accepted receipt/lifecycle findings; no new reusable learning.
