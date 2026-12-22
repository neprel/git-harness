---
id: TASK-077
title: Saved trigger definitions and identity-safe save/remove
priority: 1
estimate_status: agreed
points: 8
worker: developer/1
reviewer: reviewer/2
change: CHANGE-018
specs: ["git-harness/FEATURE-004#R6", "git-harness/FEATURE-002#R7", "git-harness/FEATURE-001#R7"]
depends_on: ["TASK-076"]
---
# Objective
Persist named watcher/timer definitions in agent.json and provide --save/--remove without changing live runtime identity or worker safety.

## Scope
Use the approved triggers.watchers/timers name-keyed typed configuration and existing target lock/atomic JSON. --save requires --name/live registration, saves and starts with current fg/bg choice; unchanged save is idempotent, different config under existing name conflicts, equivalent differently named definitions conflict. --remove NAME stops only matching verified owned execution then deletes after confirmed stop/absence; unknown preserves records/config. Ordinary stop/Ctrl+C keeps definitions. Normalize saved filesystem options relative to target.launch_directory; no raw command/PID/owner credentials. Separate ONLY the new mutable config from identity/equality while retaining all existing identity/endpoint/context checks; preserve definitions on native re-registration/switch.

## Acceptance criteria
- [x] CLI forms/defaults/validation, no --add alias, save-and-start, explicit partial start failure and remove stop-and-delete match FEATURE004R6; transient behavior remains unchanged.
- [x] Live --save/--remove does not invalidate check, message, existing workers, native callbacks or history/finalization; concurrency tests retain all original owner/session/endpoint/context protections.
- [x] Configuration survives normal registration/reload/harness switch and remains portable relative to agent home; runtime PID records stay local/ignored and are never replayed as commands.
- [x] No duplicate equivalent execution; unknown/stale/reused/foreign workers are handled safely; conflicting edits/failed stop preserve appropriate configuration and primary errors.
- [x] Affected shared/Core/worker/adapter tests and fresh package checks pass, with independent acceptance. Eight points retain the coherent config+identity/CRUD correctness boundary rather than splitting an unsafe partial mutation.

## Progress
Correction complete and ready for direct original-reviewer re-verification. Manager verified the full077–082 agreed estimate batch e2b0ba92 and released the existing assignment; agreed8-point077 record is preserved. No source/test changes since the corrected checkpoint.
Corrected both returned BLOCKERs in b38e5a363b80940c8b65babd711f33aa74d534a6 atop04cbc699 (4 affected paths; total23 atop230f98f3; live parity). Watcher fingerprints use captured output_directory instead of invocation cwd; actual transient/save both orders from cwd!=recipient retain one execution UUID. Save ignores positively stale records for active association checks. Remove retires matching prior-boot/closed/absent records without signal or historical-owner requirement; same-boot reused PID remains uncertain, running association/owner guards unchanged.
RED:2 actual duplicate-execution regressions and6 stale-prior-owner regressions failed on04cbc699. GREEN:332 affected watcher/timer/worker unit+real-process integrations PASS on Darwin;65 definition/watcher controls PASS in existing network-none Linux ARM64 environment (container removed). Ruff360 files and requirements map PASS. Fresh wheel+sdist verify_distribution29/29 PASS; all111 Python source files match both artifacts. No Native coding-client/owner-profile execution or source push.
Prior source-scoped full gate64314b10:6902 PASS/21 native deselected; final TEST addendum on04cbc699 reached85.1057% branches/90.63% combined. This correction uses focused affected checks rather than claiming that prior full result reran onb38e5a36. Full integrated Native/CI/coverage/release remains081. No restore/MCP/082 changes. Reviewer nonblocking inactivity-equivalence suggestion remains for manager disposition, not an added correction requirement.
Mind(developer): reused NORM001, worker-termination-cleanup and saved-config-runtime-identity; updated shared-role .notes/saved-config-runtime-identity.md with recipient-based equivalence and stale-association/active-owner boundaries from this review rejection.

## Review request
Direct affected re-verification by original reviewer2 of exactb38e5a36: commands/watcher.py, triggers.py, integration/test_watcher.py, unit/test_trigger_definitions.py. Please verify both returned BLOCKERs, unchanged unknown/reused/foreign/live-owner refusal guarantees, and actual both-order single-execution/removal controls. Existing initial identity/CLI/docs acceptance scope remains unchanged; no new Native qualification claim.

## Review
RETURNED by `reviewer/2` on exact revision `04cbc69955503dc3e017c3ec7c054da7d955112a` (`verification/task-077-saved-triggers`, 23 paths atop `230f98f3`).

Independent checks on `04cbc699`: all 23 files on disk match `04cbc699` byte-for-byte; `699` affected unit/integration tests PASS (`25.01s`), Ruff lint/format 360 files and `report_ci --requirements` PASS. Identity-only exclusion (`registration_identity`/`same_registration`/`_digest`), CLI forms, malformed-config named errors, and docs are sound. Two concrete `BLOCKER`s require minimal correction before acceptance:

1. **BLOCKER — Duplicate equivalent watcher execution across transient vs `--save` when command `cwd != recipient.launch_directory` (AC 4, `FEATURE-004 R3`/`R6`)**:
   - `works/src/git_harness/commands/watcher.py:362` (`WatchSettings.configuration()`) includes `"cwd": str(self.paths.directory)`.
   - A transient watcher invoked from `/repo` targeting `agents/assistant/1` with `--path watch.txt` sets `directory=/repo` (`configuration()["cwd"] == "/repo"`), while `--save` invoked from `/repo` rebuilds `WatchPaths(recipient, ...)` at `watcher.py:682` (`configuration()["cwd"] == "/repo/agents/assistant/1"`).
   - Reproduced: `_fingerprint(spec)` differs (`transient fp != saved fp`), so running transient then `--save` (or `--save` then transient) from `cwd != recipient` spawns two duplicate equivalent watcher processes instead of hitting the `processes.py:704-727` equivalence lease (`duplicate=True`).
   - **Minimum correction**: Exclude invocation `"cwd"` from `WatchSettings.configuration()` (or normalize to `str(self.paths.output_directory)` since `path`/`ignore` are already resolved absolute paths and emitted paths always use `output_directory`), and add a regression verifying transient + `--save` (both orders) from `cwd != recipient` share one fingerprint and run a single associated worker.

2. **BLOCKER — Positively stale post-reboot / prior-owner `.pid` records block `triggers.remove()` and `triggers.save()` (AC 4, `FEATURE-004 R6`)**:
   - `triggers.py:276-283` (`remove()`) enforces `captured_owner(state["owner"]) != current_owner` even when `report["status"] == "stale"`. Reproduced with real `session.register()` + `processes.worker()` records after a simulated reboot (`boot != local_boot()`): `read_workers()` reports `status == "stale"` and `registered_owner()` returns `(None, False)`, yet `triggers.remove()` fails with `owner_changed` instead of cleaning the positively absent worker and deleting the definition.
   - `triggers.py:203-211` (`save()`) similarly checks `not same_association(...) or captured_owner(state["owner"]) != owner` before checking `report["status"] == "running"` (line 212), so a stale prior-owner `.pid` record blocks saving/restarting under a new live owner with `trigger_conflict`.
   - **Minimum correction**: In `save()`, skip `status == "stale"` records for active reuse/conflict checks (retaining `status == "unknown"` conservative refusal and letting `worker()` clean stale records). In `remove()`, treat positively absent stale records (`boot != local_boot()`, `state == "closed"`, or `NoSuchProcess`) as stale/absent without signaling or failing `owner_changed` (removing the stale record safely), while preserving the `FEATURE-004 R6` `uncertain_worker` refusal for a live reused PID on the same boot (`boot == local_boot()` with mismatched `create_time`) and preserving exact owner/definition verification for `running` workers. Add regressions for post-reboot stale `--remove` and prior-owner stale `--save` alongside the existing reused-PID refusal test.

3. **SUGGESTION (non-blocking)**: In `triggers.py:92-108` (`equivalent()`), pop `"debounce"` and `"max_wait"` when `kind == "watchers" and result["inactive_for"] is not None` so `equivalent()` matches `WatchSettings.configuration()` (`watcher.py:374-375`) even for hand-edited inactivity definitions with non-default debounce/max-wait.

Return directly to `tasks/review/reviewer/2/` after fixing these affected claims and running affected regressions.
- **Mind(reviewer/2)**: Recalled `NORM-001`, `registration-digest-and-run-boundaries`, `worker-termination-cleanup`, `native-binding-retention`.

**Correction re-verification — ACCEPTED** by `reviewer/2` on exact revision `b38e5a363b80940c8b65babd711f33aa74d534a6` (`4` affected paths atop `04cbc699`, `23` total atop `230f98f3`; all 23 files on disk match `b38e5a36` byte-for-byte; `git diff --check` clean; agreed 8-point estimate preserved).

- **Verified corrections**:
  1. `commands/watcher.py:362` normalizes `WatchSettings.configuration()["cwd"]` to `str(self.paths.output_directory)`, so transient and `--save` watchers from `cwd != recipient` share one equivalence fingerprint (`processes.py:704-727`) and execute a single associated worker in both orders (`test_saved_and_transient_share_execution_outside_recipient_directory`).
  2. `triggers.py:184-185` (`save()`) skips `status == "stale"` records for active reuse/conflict checks while keeping `unknown` refusal. `triggers.py:279-298` (`remove()`) safely retires positively absent prior-boot/closed/`NoSuchProcess` stale records without signaling, while preserving `uncertain_worker` refusal for same-boot live reused PIDs and exact owner/definition verification for `running` workers.
- **Independent checks**: Reused accepted initial `04cbc699` identity/CLI/docs review (`699` tests); independently ran `230` affected unit + real-process integration tests (`9.71s`, all PASS), Ruff lint + format on all 4 modified files, `scripts/report_ci.py --requirements` (PASS), and verified both modified source files byte-identical inside rebuilt `works/dist/git_harness-1.0.6-py3-none-any.whl` and `git_harness-1.0.6.tar.gz` against `b38e5a36`. Reused developer's isolated Linux ARM64 `65`-pass and `29/29` `verify_distribution` checks proportionally.
- **Findings**: Zero `BLOCKER`, zero `DEBT`. Prior non-blocking `SUGGESTION` (popping `debounce`/`max_wait` in `triggers.equivalent()` for hand-edited inactivity definitions) remains for manager closure disposition. Full integrated CI/coverage/Native/release gates remain `TASK-081`.
- **Mind(reviewer/2)**: Reused `NORM-001` and existing shared notes; no new note needed.

## Decisions
Owner approved exact independent-PASS CHANGE018 packet ddf6436f4e5755f1ea7c51f94f5cb44974529618 on2026-12-22, including SDK/dependency and36-point plan. This assignment grants routine implementation, relevant isolated tests/local task-owned commits and corrections without intermediate approvals. Do not stage peer work, mutate owner profiles, use real inference, install an additional dependency/framework, push/tag/publish or create PRs. Escalate material scope/risk/effort changes under PLANNING; stop after sufficient acceptance. Manager owns remote integration/release. Preserve confirmed source/uncertainty/history/cleanup boundaries.

## Estimation
Developer/1 proposes **8 points**; initial planning **8 points** preserved. Named reviewer: reviewer/2. This is a current remaining-release prerequisite, not product acceptance or retrospective agreement.
Typed configuration plus atomic save/start/remove spans registration identity, worker exclusion and callback/finalization boundaries. Concurrency, delayed startup, stale/reused PID and config persistence require one coherent correctness review; preserved implementation/correction evidence reduces uncertainty but does not invent historical agreement. Comparables: TASK-066 (8, shared identity/lifecycle races) and TASK-076 (5, watcher path/runtime semantics); CRUD plus identity-safe mutation is broader than076.
Mind(developer estimation): recalled NORM001, saved-config-runtime-identity, worker-termination-cleanup and native-oracle-contract using focused rg/semtools retrieval; capture none (sizing approved scope, no new reusable technical finding).
Reviewer/2 agrees **8 points** (initial 8 preserved; estimate agreement is not deliverable acceptance of `b38e5a36`). Scope spans closed typed schema, identity-only exclusion across Core/worker/delivery/finalization guards, and stale/reused/unknown PID safety, matching comparable `TASK-066` (8) and clearly exceeding `TASK-076` (5). Mind(reviewer/2): reused NORM-001, `registration-digest-and-run-boundaries`, `worker-termination-cleanup`, `native-binding-retention`; capture none.

Manager closure (2026-12-22): accepted b38e5a36; required review and all component AC satisfied, agreed8 preserved. Nonblocking equivalent() suggestion discarded: it is an optional normalization refinement for hand-edited inactivity options; the review identifies no remaining required failure, and CLI/runtime equivalence is verified. No debt retained. Integrated gates remain081. Dependencies078/082 satisfied;082 assigned next. Mind(manager): reused accepted correction/identity findings, no new reusable learning.
