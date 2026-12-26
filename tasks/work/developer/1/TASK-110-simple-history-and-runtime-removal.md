---
id: TASK-110
title: Simplify native history collection and remove runtime bookkeeping
priority: 1
points: 13
estimate_status: agreed
worker: developer/1
reviewer: reviewer/1
change: CHANGE-023
specs: ["git-harness/FEATURE-002", "git-harness/FEATURE-003", "git-harness/FEATURE-005", "git-harness/FEATURE-006", "git-harness/FEATURE-008"]
depends_on: ["TASK-103", "TASK-104", "TASK-106", "TASK-109"]
---
# Objective
Implement revised023's timestamp-oriented common-history collection and literal runtime-family removal while preserving the clients' established behavior.

## Scope
Follow the full CHANGE-023 code inclusion/discard table and FEATURE005. Replace persistent cursors/checkpoints/strict divergent-tail admission with source-change detection, RAM cache, existing event identity deduplication and a chronological union. Keep existing event content/serialization, native readers/writers, source branch selection and necessary import event identity. Use SQLite/WAL-aware reads. Recover valid old pending data before retiring obsolete bookkeeping; no native deletion or forced public-format migration.

Remove generation/owner/receipt/progress machinery and both generated runtime families, without moving them into another container. Keep minimum actual source locations with existing descriptor/native metadata, short atomic saves and actual worker PID records. Preserve true current recipient checks for sends/signals. Reconcile drifted candidate source selectively against released5d080849/Claude1bfd behavior anchors; discard the unrelated Codex daemon/API-created-thread and shared-detach changes. Keep only required Pi resource fixes to preserve existing reload/workers. No baseline ledger restoration, generic framework, new dependencies, transport redesign or owner-state mutation.

## Acceptance criteria
- [ ]Supported native events collect/merge in time order with deterministic ties and existing identity deduplication; repeated text, late arrivals, two continuations, tool linkage and missing timestamps retain correct content/order under005.
- [ ]One five-second managed loop, cheap unchanged detection/RAM cache, startup/final catch-up and consistent active-file/SQLite-WAL reading replace checkpoint dependence. No overlap/backlog, UI-hook bulk work or added service.
- [ ]Fresh/resume/reboot operation generates neither runtime family nor persistent source cursor/offset/hash/owner/progress replacement. Existing portable/native data, usable origins and real pending recovery survive; preview stays read-only.
- [ ]Atomic publication/rescanning and native import/readback prevent lost/duplicate conversation without another transaction tree. Conflicting identity content and unknown native creation remain explicit errors.
- [ ]Established non-Claude launch/message/normal-exit/worker behavior is preserved with minimal dependencies; discarded daemon/thread/shared-detach mechanisms and dead interfaces/tests are removed. Claude Inbox/USER content/general MCP remain.
- [ ]Owning causal tests, relevant common regressions, lint/docs and realistic unchanged/changed/large-source performance measurements pass; no Native/package/release acceptance claimed from synthetic results alone.

## Progress
Active: manager verified full revised023 static PASSc073fd34, settled11013/1088 and closed dependencies, and assigned110 to developer/1 under the owner's explicit review-then-implement instruction. Begin the selective source reconciliation and no-checkpoint history implementation; product snapshot before workd8a9bc63.108 remains dependency-blocked on110.

Use meaningful owning/common tests and realistic source performance measurements. Necessary verification uses only existing approved isolated/mock methods; no old diagnostic/retry grant is revived and108 final Native/package/CI readiness is not claimed here. Do not mutate owner history/profiles or the shared real index. Preserve prior stopped-case evidence. Routine corrections need no per-file grants; escalate only a concrete material scope/data/capability gap.

Implemented the event-union primitive and adjacent stable empty publication lock (dd93d21e/8388f8ea). The saving layer now scans actual existing JSONL rather than requiring derived index summaries, appends new identities with adjacent atomic replacement, and retains source/reason loss totals in the existing index without new progress fields. Repeated scans are idempotent; late/two-continuation events retain physical old prefixes and present chronological order. An interrupted multi-file save is completed by the next full read, including a call/result split; incomplete saved tool context is never exposed as a successful snapshot. The retained old transaction parser/finisher handles existing pending saves only; new saves create no journal/staging tree. Valid legacy-save and damaged-evidence controls pass.

Focused union/lock/collection19P and Ruff pass. One initial damaged-save test incorrectly required absence of the newly permitted empty lock anchor; corrected to require all old evidence unchanged and only that anchor added. This is implementation progress, not completed ACs: the old orchestration/import callers are not yet connected to the replacement writer, legacy source/import recovery and final runtime retirement remain, and no coherent full-suite/Native/package claim follows. Other runtime-family writers remain to be removed. No actual Native or owner-state changes.

The normal synchronize entry reads full Native input outside publication locks and performs short selection-guarded union saves. Actual entry controls repair interrupted tool pairs, reject B-during-read old publication and preserve preview. Minimal read coordinates live in existing per-harness descriptor fields and are excluded from Native action endpoints. No new origin-map writer remains.

Implemented the clarified ce70d719/5d04cc61 import identity seam: existing per-harness actual SID maps retain copied Native event IDs/content identities and original canonical IDs, plus necessary non-derivable coordinates. One separate unresolved creation outcome is durable before the Native call, survives real owned Python SIGKILL inside a second creation, and never replaces the older verified map. Collection and explicit known-session reuse continue; only automatic duplicate creation refuses. Exact copied payload mutation refuses. New own turns already present at the first later read remain collected and unchanged launch reuses the same actual SID. Definite noncreation clears only its own uncertainty. Known actual writer-readback identities survive subsequent Core read failure and resolve without another creation.

Owning writers now return their already-validated copied-event tuple in RAM; new imports no longer write sidecar/prefix-progress receipts. Their actual serialized/readback boundary checks remain, including Pi actual full bytes before decode. Necessary read path is saved as data, not Native authority.30 combined collection/union/lock controls pass, plus11 owning writer/invalid-input cases and Ruff. The first broad affected writer run was111P/84F during migration, NOT a full-green result: obsolete sidecar/cursor/progress fixtures and remaining legacy/missing-source/caller migration are unresolved. It also exposed two introduced Pi validation defects (lost typed projection validation and missing required native_version decode argument), both corrected with causal existing controls. No blanket TEST-only classification or Native/package claim.

Legacy conversion now recovers actual source/import identities from both old index layouts, including known pending candidates. Old Native cursors are used only in RAM through the owning reader to identify copied prefix IDs; full-read/suffix identity checks preserve new own events, original canonical IDs and damaged/ambiguous old bytes. Read-only recovery preview changes no descriptor/runtime bytes. The history runtime tree retires only after replacement source/import data and events are saved; the agent runtime tree still has remaining conversion work. Older non-derivable source coordinates remain in their harness's existing descriptor data, without PID/boot/activation fields. Owning data export strips those old proof/prefix fields and advisory release labels; distinct valid locations remain ambiguous rather than choosing a last file.

Legacy publication-lock names bridge to the same permanent adjacent empty kernel inode with atomic nonreplacement linking. Real old-waiter/new-caller/retirement, interrupted-link restart and different-inode/unsafe-resource controls pass. Fresh worker equivalence locks now use their existing timer/watcher tracking folders; actual PID records, exact recipient/resource guards, duplicate behavior, Ctrl+C/TERM handling and cleanup semantics remain. Unused runtime-directory creator/admission helpers are removed. Actual current discovery still refuses foreign/ambiguous recipients; read-location normalization failure does not veto an otherwise verified Native recipient.

Latest affected execution:162P/1F/8 setup errors; all nine were finite worker fixture/consumer references to the removed lock location, corrected without changing their process-state/signal assertions, then9P. Other included checks cover42 collection/union/lock cases,9 source-origin cases, current/action/addressing controls and11 owning writer cases; this is scoped evidence, not a coherent full-suite result. Global source Ruff passes. No Native/model/package execution or acceptance claim. Earlier111P/84F writer migration remains recorded above and unresolved in its broader scope.

Next: finish old agent-runtime/resource conversion, remove remaining operational progress assumptions/unused interfaces, restore the narrowed Native lifecycle behavior, wire RAM change observation and verify coherent regressions/performance.108 remains blocked. Mind: recalled current no-checkpoint scope and prior Native consumer lessons; captured [import identity versus read progress](../../../../agents/developer/.notes/native-import-identity.md), with controlled-only applicability and no new storage authority.

## Estimation
Manager provisional8: coupled history storage/orchestration, legacy-data preservation and minimum runtime/source reconciliation; comparable1068 and1098, but this is replacement scope, not re-estimation of accepted components.108 separately owns integrated Native/package/release gates. Developer must propose complexity/uncertainty with comparables; reviewer gives one response. Split only a concrete independently deliverable gap if needed, not artificial administrative stages.

Developer/1 proposes **13 points**, preserving initial manager8. The revised84b08cdf/f06121ff scope replaces authoritative checkpoint/index/transaction storage with event-identity union, dependency-aware chronological presentation, RAM-only change detection and adjacent atomic saves/rescans. It also requires validated old pending-save/import recovery before retiring both runtime families and minimum behavior restoration without reinstating ownership records. Completed TASK-106 (8) preserved the existing checkpoint/storage protocol; TASK-109 (8) coupled one owning mapping with that protocol. This remaining replacement crosses both of those boundaries plus legacy saving/import identity and source reconciliation, so13 is proportional. Reuse accepted native parsing/content and actual recipient/resource controls; do not count accepted work, elapsed failures or108 Native/package/CI effort. Keep110 cohesive because source identity/import reuse, saved union recovery and removal of progress storage must agree; no new framework or artificial verification-stage split is proposed. Material independently deliverable gaps still go to manager rather than expanding silently. This is the ONE corrected110/108 proposal, not implementation authority.


Reviewer/1 agrees **13 points** in the ONE corrected110/108 response, 2026-12-26, including797ac1c3's lock/loss clarification. The remaining work replaces the checkpoint/save protocol and common read/write contract across source identity, imported-event reuse, chronological union/tool linkage, crash recovery and literal runtime elimination. This is materially broader than completed106/109 (8 each), while reusing their accepted native parsing and source lessons. A cohesive13 is justified by those coupled data/publication invariants; no independently useful split has been demonstrated that avoids an intermediate duplicate collector or unsafe conversion. Do not add a framework or count accepted work, elapsed diagnostics, or108 qualification. Material new independently deliverable scope still goes to manager. This is complexity agreement, not implementation acceptance or automatic Native permission.

## Review request
Pending implementation and scoped verification.

## Review
Pending.

## Decisions
Latest owner explicitly authorizes simpler timestamp/no-checkpoint history and literal runtime removal, then implementation after full spec/task review. Existing closed verdicts remain historical evidence. Do not continue old diagnostic routes for discarded architecture. Manager owns external CI/release; Native verification requires the approved isolated/mock method and scoped current necessity, not an inherited failed-case retry grant.
