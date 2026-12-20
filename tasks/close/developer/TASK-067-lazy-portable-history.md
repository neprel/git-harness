---
id: TASK-067
title: Checkpoint portable history without blocking native hooks
priority: 1
points: 8
worker: developer/1
reviewer: reviewer/2
change: CHANGE-017
specs: ["git-harness/FEATURE-005#R1", "git-harness/FEATURE-005#R4", "git-harness/FEATURE-005#R5", "git-harness/FEATURE-005#R6", "git-harness/FEATURE-002#R4", "git-harness/FEATURE-006#R3"]
depends_on: ["TASK-066"]
---

# Objective

Checkpoint portable history without blocking native hooks. Implement only the exact owner-approved CHANGE-017 contract and this deliverable.

## Scope

Checkpoint inactive appended imports once, preserve validated imported prefix/
projection/cursor/losses and detect real divergence. Preserve identified uncertain
import recovery without a second blind import. Zero-turn normal managed exit
succeeds; known lost/corrupt history errors remain. Explicit sync, pre-switch and
managed post-exit share one operation. Cross-computer Git handoff needs no copied
native/profile/local metadata, preserves receiving model and produces exactly one
new canonical suffix. No automatic Git or native transcript mutation.

## Acceptance criteria
- [x] Inactive imported native history with a valid imported prefix plus appended turns checkpoints once and can switch; actual active writers, changed required prefix and divergent branches retain clear errors.
- [x] Explicit sync, pre-resume/switch and managed post-exit use the same checkpoint path; verified zero-turn absence succeeds, while known lost/corrupt nonempty history fails.
- [x] Projection/cursor/provenance/loss and identified interrupted-import recovery prevent duplicate imports/events; read-only previews perform no conversion or hidden initialization.
- [x] A Git snapshot received without local state materializes in the receiving home/profile/model, loads prior context and appends exactly one new canonical suffix, with no machine paths/process/model configuration in shared metadata.
- [x] No native transcript overwrite, automatic Git operation, new observer or paid inference; affected portable and scoped native history evidence is independently accepted.

## Execution

2026-12-18 manager created this canonical queued task after direct owner approval of independently PASSed CHANGE-017 R1 packet85c52ffabbfef69ee6296a075fbbc877a5698f00af13d787cbec9f4659b7dfde. This task is not claimed or started.


### Developer/1 final submission

Exact30-file packet e75c7bdaf83e941cf40b97b29f475e4a18b58b586d7e09988d53264b3374291e, no removals,113 runtime hashes; immutable source copies under probes/TASK-067-lazy-portable-history/packet/sources. SUBMISSION.md and EVIDENCE-MAP.md map all criteria to actual proof; original349 source/tests baseline, separate documented3 doc baselines, accepted066 packet and intermediate failed evidence are retained. Original8points; no fabricated effort hours.

Final exact portable stage13:5983PASS,20Native default deselections, no extra exclusions/skips/failures/errors. Combined90.762761%, line92.858101%, branch85.353186% coverage. Ruff check all src/tests/scripts, format27 Python files and report_ci requirements/summary PASS. New real Claude/Pi codec suffix→Core once/no-op→Codex switch, zero/lost/canonical-source guard, stop-only hooks, first/linear/divergent/partial/unknown Pi boundaries and temporary Git remote/clone/new roots/HOME/receiving-model scenarios pass. Existing20 codec routes, shared cycles, transaction/pending import/no-blind-retry/writer/readonly safeguards remain in the full suite.

81 unchanged Antigravity SQLite ResourceWarnings retained without suppression. No Native client/provider/profile/config/dependency/workflow/Git-root/license changes, no new observers or CLI/env options. Temporary synthetic Git operations are tests only. Real changed Native/real-model claims remain068/070 gates; this is portable/Core/codec proof, not new Native acceptance. LICENSE remains fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341; protected059 source8 is unchanged during067.

Worker checkboxes record implementation/evidence completion, not independent acceptance. No self-review or closure. Exact packet moves atomically without overwrite to global review inbox for reviewer/2 and manager routing.

## Review request

Reviewer/2 independently reviews the submitted exact source revision, affected requirements and appropriate functional evidence. Do not implement or perform redundant native runs merely to duplicate accepted evidence. Changes invalidate affected prior approvals.

## Review

### Reviewer/2 independent review — ACCEPT (2026-12-18)

Reviewer: `reviewer/2`. Candidate: exact 30-file packet `e75c7bdaf83e941cf40b97b29f475e4a18b58b586d7e09988d53264b3374291e` under approved `CHANGE-017` (`FEATURE-005#R1/R4/R5/R6`, `FEATURE-002#R4`, `FEATURE-006#R3`). Evidence: [reviewer-2/verification.json](../../../probes/TASK-067-lazy-portable-history/reviewer-2/verification.json), [SUBMISSION.md](../../../probes/TASK-067-lazy-portable-history/SUBMISSION.md), [EVIDENCE-MAP.md](../../../probes/TASK-067-lazy-portable-history/EVIDENCE-MAP.md).

**Integrity & scope checks (PASS):**
- 30/30 live files match `packet/source-hashes.json` and `packet/sources/`; 113/113 runtime files match `packet/runtime-source-hashes.json` (exact set); 0 deletions; 46/46 evidence files, 2/2 requirement hashes, 5/5 manifests, and recomputed `packet_sha256` match verbatim.
- Zero TypeScript resource changes since `TASK-066`; root `LICENSE` unchanged.

**Design, contract & AC1–AC5 verification (PASS):**
- **Grown imported history & writer separation**: `claude/import_activity.py` validates required imported prefix, before/after file/sidecar stamps, and live published writers without requiring whole-file seal equality; `pi/storage.py` `_continued_leaf()` validates newline-terminated linear `parentId` chains from saved cursor/import anchors while refusing divergent/partial branches and clearing `projection` on grown imports so Core preserves saved projection/cursor/losses.
- **Stop-only native hooks & shared managed post-exit**: `claude/hooks.py` (`checkpoint=False`), `opencode/registration.py`, and `pi/registration.py` perform original-worker stop only with zero bulk history sync. Owning wrappers (`codex`, `claude`, `antigravity`) declare `LaunchPlan.finalizes_history=True` to avoid double checkpointing; direct plans checkpoint their first captured launch receipt via `launch.checkpoint_exit()` and still attempt `stop_workers` on checkpoint failure.
- **Strict zero-turn vs known nonempty**: `history.py` `allow_empty` accepts `MissingHistory(reason="empty")` only for matching `expected_source` with `allow_empty=True`, `previous is None`, and empty canonical `events`/`losses`, while missing/lost nonempty history raises `HistoryConflict`. Captured `expected_source` execution checkpoints only that source and never blindly recovers/materializes another candidate.
- **Independent replays**: 17 affected history/route/launch/hook suites **563 PASS** (`pi/storage.py` 91%, `claude/import_activity.py` 88%, `launch.py` 87%, `history.py` 86%, combined 85% across the 8 audited modules); 5 manual-init public cases **5 PASS**; `ruff check src tests scripts`, 27-file `ruff format --check`, and `report_ci.py --requirements` **PASS**.
- **Full portable receipts verified on disk**: `full-portable-stage13.xml` (**5,983 PASS**, 20 Native deselected, 0 failures/errors/skips) and `full-coverage-stage13.json` (**90.7628% combined**, **92.8581% line**, **85.3532% branch** >= 85%).
- **Boundaries**: Portable/Core/codec/synthetic-Git proof only; zero native client calls, zero owner configuration changes, zero product Git automation, zero reviewer edits. Actual live native and real-model qualification remain gated in `TASK-068`/`TASK-070`.

**Verdict: ACCEPT** — transitioning `TASK-067` to `tasks/done/developer/TASK-067-lazy-portable-history.md` for `manager/1` closure.

## Decisions

Estimate and dependency definitions match the approved full-release plan. Only canonical close/ tasks satisfy dependencies; do not bypass blocked work. Use uv and existing approved test tooling. Native clients run only in isolated Linux Docker or hosted macOS with local mocks, never the owner's installed clients/profiles or paid inference. Preserve Git history, original failed evidence, licenses and unrelated owner files. No unapproved dependencies, transports, CLI options, new workflows or scope expansion. Report material gaps before changing the contract.


2026-12-18 manager assigns067 as sole personal priority1 task after066 independent acceptance/closure. Owner-approved017 FEATURE-005 defines lazy explicit/pre-switch/managed-post-exit checkpoints, inactive appended-import recovery, no duplicate/projection/prefix loss and zero-turn behavior. Current ordinary state from066 is accepted; preserve it, manual-init clarification, source evidence and native gate boundaries. No extra approval hop is required to implement this exact scope. Actual new native execution still needs its concrete approved test/isolation scope; no host native or owner profile access.


### Developer/1 start — 2026-12-18

Verified manager assignment and closed066 dependency. Sole personal assignment, original8points. TASK-067 baseline source/tests and SHA manifest captured before edits under probes/TASK-067-lazy-portable-history; DESIGN.md documents existing shared/local serialization and proposed continuity/lifecycle boundaries before code changes. Reusing task-solve. No new Native execution, owner profile/config, dependencies or Git history operations. Begin deterministic reproductions of grown imported history and hook overhead; preserve original evidence and066 accepted snapshot.


2026-12-18 manager routed exacte75c7bda to original reviewer/2. Added traceability to existing managed-run/lifecycle requirements for the already assigned lazy-sync scope. Verify actual source/prefix/cursor/grown-suffix and zero/nonempty boundaries, captured first receipt and cleanup, readonly/import recovery, synthetic Git transfer/model selection and public manual-init compatibility; no real native qualification inferred. Full113runtime and submitted30source remain frozen during review;065 may prepare read-only design only until the reviewed boundary clears.


### Manager closure — 2026-12-18

Close TASK-067 after independent reviewer/2 ACCEPTe75c7bda of exact30files/full113runtime. Grown-prefix/writer separation, linear suffix/cursor/projection, stop-only hooks, captured managed post-exit, zero/lost/nonempty boundaries and synthetic Git/home/model continuation are accepted at portable/Core/codec scope. Actual native/real-Solid/TUI gates068/070 remain required. Original8points, all failed/intermediate receipts and unrelated files retained. Release61total now37closed/24remaining;065 source hold clears and069 dependency067 is satisfied.
