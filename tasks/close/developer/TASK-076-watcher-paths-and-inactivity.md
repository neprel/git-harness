---
id: TASK-076
title: Recipient-relative watcher paths and one-shot inactivity
priority: 1
points: 5
worker: developer/1
reviewer: reviewer/2
change: CHANGE-018
specs: ["git-harness/FEATURE-004#R1", "git-harness/FEATURE-004#R5", "git-harness/FEATURE-001#R2", "git-harness/FEATURE-001#R6"]
depends_on: ["TASK-075"]
---
# Objective
Implement approved recipient-oriented event paths and generic inactivity notification using existing watcher matching, pending delivery and worker lifecycle.

## Scope
Keep --path/--ignore resolution relative to the command cwd; emit path, move endpoints, rescan patterns and inactivity patterns relative to target.launch_directory (including ..), honoring custom target names/aliases. Implement --inactive-for as inactivity-only mode, monotonic quiet clock, one notification until matching activity rearms, no task semantics or offline backfill. Reuse include/ignore/event filters/own-log exclusion, existing safe delivery and uncertainty semantics; do not add worker persistence/MCP code in this task.

## Acceptance criteria
- [x] Normal change-event defaults remain; multiple includes/excludes and correct recipient-relative paths work from different/nested command directories, for moves/rescans/Unicode and custom DIR/FILE.
- [x] Positive --inactive-for selects generic inactivity-only mode; no initial enumeration or ignored change resets the clock. One fs.inactive message has the approved fields after a full quiet interval; matching activity rearms.
- [x] Definitely unadmitted stale pending reminder is dropped on new activity; busy/unavailable coalescing and possible-admission no-retry are preserved. Loss/root recreation establishes a new trustworthy observation baseline.
- [x] Controlled clock/event tests and affected real-filesystem/worker tests pass on applicable OS paths; no exact-speed quota or owner Native execution. Help/docs/default map are consistent and independent reviewer accepts exact source.

## Progress
- Exact local source `230f98f3e761902bf29d9ef2d1400c3d8e7c1085` (`verification/task-076-watcher-inactivity`),10 task-owned watcher/tests/docs paths atop accepted8fad202d. Prior075 source preserved; no dependency/version/workflow/owner-profile/real-index/remote changes or Native clients.
- Matching includes/ignores remain normalized from command cwd; payload path/from/to/rescan/patterns render relative to the verified recipient's captured launch directory, including .. and custom file/directory aliases. Explicit-file lookup does not accidentally use .harness as the output base. Absolute output remains only the unavailable-relative fallback.
- Optional positive --inactive-for uses monotonic quiet periods with captured UTC scheduled boundary, one notification until matching activity rearms. Same filters/own-log exclusion, pending send/admission/ownership/unavailability lifecycle retained. Private period state discards definitely unadmitted stale restoration during concurrent activity; possible admission is never retried. Event loss/rebind establishes a fresh observation baseline; restart has no backfill. Debounce/max-wait do not alter inactivity deadlines or duplicate identity.
- Full affected watcher/CLI/real-filesystem suites248PASS/7.77s on DarwinARM; same suites248PASS/9.61s in network-none LinuxARM Docker using existing Python-only control image, read-only source mounts and2CPU/2GiB/256PIDs/cap-dropALL/no-new-privileges. Final Linux options/runtime53PASS/0.37s cover configuration normalization. Exact owned containers removed/absent. No Native harness/profile execution. Ruff7, format7, requirement map and diffcheckPASS; no unrelated full-gate replay. Integrated fullCI/coverage/build/release belongs081.
- Mind(developer): recalled NORM001/approved004+001, existing worker cleanup/pending-delivery source and relevant project lessons (no prior quiet-period-specific note). Captured [watcher-recipient-and-quiet-baseline.md](../../../agents/developer/.notes/watcher-recipient-and-quiet-baseline.md). No extra probe or copied logs; material reproducible controls are committed tests.

## Review request
Initial independent review requested for `230f98f3e761902bf29d9ef2d1400c3d8e7c1085` atop8fad202d: recipient output base versus command selection context, quiet boundary/filtering/rearm, stale pending/callback race, loss/restart and no-retry semantics. BothOS affected tests and help/docs/requirement mapping pass as above. AC4 accepted by reviewer/2; no new Native mechanism or component-wide release claim. Subsequent corrections directly to original reviewer/2; full integration remains081.

## Review
ACCEPTED by `reviewer/2` on exact revision `230f98f3e761902bf29d9ef2d1400c3d8e7c1085` (`verification/task-076-watcher-inactivity`, 10 paths atop accepted `8fad202d`, `works/` working tree byte-identical, `git diff --check` clean) against owner-approved `CHANGE-018` (`ddf6436f`, `FEATURE-004#R1/#R5`, `FEATURE-001#R2/#R6`).

- **Independent verification**: Audited all 10 changed paths. Ran 322 affected tests on Darwin ARM64 (`248` watcher/CLI unit + real-filesystem integration + `74` worker/worker-session tests, all PASS, 0 skips), Ruff lint + format check on all 7 Python files, `scripts/report_ci.py --requirements` (PASS), and verified `git-harness watcher --help` and `docs/{cli,watchers,testing}.md`. Reused developer's isolated network-none Linux ARM64 248-pass result proportionally without redundant container replay or Native runs.
- **Verified boundaries**: `WatchPaths` resolves `--path`/`--ignore` against command `cwd` while displaying paths/moves/rescans/inactivity patterns via `os.path.relpath` against `native_session(target, data, owner).launch_directory` (verified captured launch dir, never `.harness/`, including explicit-file and symlinked custom `DIR`/`FILE` aliases, absolute fallback only on `ValueError`/`OSError`). `--inactive-for` enforces positive `duration` (exit 2 on invalid), uses monotonic `QuietPeriod` with captured UTC boundary (`isoformat().replace("+00:00", "Z")`), emits one `fs.inactive` with zero `fs.changed`, rearms only on matching activity (ignoring unselected/ignored/own-log events), drops `debounce`/`max_wait` from inactivity duplicate-prevention fingerprints, discards definitely unadmitted stale reminders via `_generation` checks across concurrent activity, preserves one pending boundary while deferred/unavailable, never retries uncertain admission, and resets baseline on `EventsLostEvent`/`RootChangedEvent`/rebind/restart with no backfill.
- **Findings**: Zero `BLOCKER`, zero `DEBT`. One non-blocking `SUGGESTION` (manager disposition): in `WatchRuntime.tick()` (`watcher.py:557-570`), checking `self.pending.current(batch)` before printing the routine `inactivity:` line (as well as right before `send()`) would also avoid printing a notice for a stale reminder dropped between `take()` and `send()`.
- **Limits**: Full integrated CI/coverage/build/release remains `TASK-081`; no Native harness or release qualification claimed.
- **Mind(reviewer/2)**: Recalled `NORM-001` and existing notes; no new shared note needed.

## Decisions
Owner approved exact independent-PASS CHANGE018 packet ddf6436f4e5755f1ea7c51f94f5cb44974529618 on2026-12-22, including SDK/dependency and36-point plan. This assignment grants routine implementation, relevant isolated tests/local task-owned commits and corrections without intermediate approvals. Do not stage peer work, mutate owner profiles, use real inference, install an additional dependency/framework, push/tag/publish or create PRs. Escalate material scope/risk/effort changes under PLANNING; stop after sufficient acceptance. Manager owns remote integration/release. Preserve confirmed source/uncertainty/history/cleanup boundaries.

Manager closure (2026-12-22): accepted exact 230f98f3 after independent review; all component AC satisfied. Logging suggestion discarded: existing generation check prevents stale delivery; an optional routine-log suppression has no required observable correctness benefit. No debt retained. Full integration remains TASK-081. TASK-077 dependency is satisfied. Mind(manager): reused accepted watcher/lifecycle findings; no new reusable learning.
