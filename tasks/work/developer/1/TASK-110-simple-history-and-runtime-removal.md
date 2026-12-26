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
Active under manager43e5762a, full revised023 PASSc073fd34 and settled11013/1088; closed dependencies verified.108 waits110. No ACs or component acceptance claimed. Current source is0b4c7e01 plus the current Claude/Codex storage/context correction; Git preserves earlier implementation and failure history. No Native/model/owner-state/package/CI/publication work in110, and no inherited108 retry authority.

Implemented:
- Common event-ID union with chronological presentation, deterministic Native ties, missing-clock fallback and tool dependency ordering. Existing UTF8/LF event files stay authoritative; daily bounded segments append new identities without rewriting old prefixes. Index summaries rebuild from files; nonderivable source/reason loss totals remain in the existing index. New saves use adjacent atomic replacements, never a new journal/staging tree. Full rescan repairs interrupted multi-file/tool-pair saves; incomplete tool context is not a successful snapshot.
- Full owning reads outside short publication locks; pure current-selection checks inside. No normal source cursor/offset/prefix checkpoint is saved. Required source coordinates, copied canonical/native event identity/content map and actual SID mappings live only in existing per-harness descriptor data. One narrowly scoped unresolved creation outcome is saved before the Native call, including real owned Python SIGKILL during a second call; prior verified mappings survive. Unknown creation prevents only duplicate automatic creation, not reads/actions/known-session reuse. Owning writers return their exact validated copied-event tuple in RAM; later own turns are not excluded as copies.
- Valid old saves/imports/source coordinates recover before known obsolete runtime files retire. Old cursors are recovery-only RAM inputs. Unknown/orphan/foreign data preserves and refuses; preview is read-only. Old publication/worker lock names bridge without replacement to permanent adjacent/purpose-specific empty kernel anchors. Actual PID records preserve exact resource/definition associations; no Native process lookup or signal authorizes conversion. Reviewer finding68b5ddae preserves valid saved timer/watcher definitions.
- One serial five-second managed opportunity with parent RAM-only owning read/common union cache. Exact source/recipient/context, inode/stat/WAL, Pi actual SDK leaf, import identity and common observations invalidate reuse. Missing/error/uncertain/preview/suffix reads establish no unchanged cache state; managed polls never spawn cold export CLI. Reviewer cache-race correction12577931 captures the validated common observation and hit snapshot under existing serialization, with Native checks outside.
- Restored ordinary private Codex app-server/remote TUI fresh+resume and exact-child shutdown; removed daemon/API-thread creation/empty_resume drift. Actual recipient/CAS/nonzero exit safeguards remain. OpenCode normal managed exit settles the captured SID with at most one guarded interrupt. Pi minimum stable reload resource behavior remains. Launch/callback paths use required source data/actual Native SDK, not checkpoint admission. Claude Inbox/USER/general MCP retained; no shared-view detach promise.
- Invalid Claude/Codex/Pi/OC read clocks retain contents/IDs with None timestamps; writers remain strict. Pi context-edit/branch validation and OC missing/null completion/running-tool/malformed-container boundaries remain. AG has no usable event clock and keeps owning order.

Current verification is scoped, not repository green:317 codec checks;319 selected Codex/API/runtime/common/selection/periodic checks; owning cache/common118 plus unchanged file/WAL/export controls; global source Ruff. R1 affected-source assessments found no further issue atf55f84d4,12577931,75f5e618 and0b4c7e01; none is a formal110 verdict. Earlier broad writer run162P/99F remains unresolved beyond the now examined Claude/Codex modules. Many remaining Pi/AG/OC/common tests still reference removed receipt/projection/checkpoint mechanisms; classify each and retain its actual observable rather than waive a failure. No blanket TEST-only or full-suite claim.

Latest correction: malformed ownerless Claude/Codex contexts previously escaped raw exceptions before owning validation. They now return the owning history error and never fall through to valid ambient coordinates. Normal full reads ignore obsolete import progress; explicit recovery still refuses malformed legacy evidence without changing bytes. Actual Native path/index/cursor/mutation, transformed copied-content, no-second-receipt and missing-source saved-choice guarantees remain. These storage plus affected launch suites are271P/Ruff (including55 Claude storage and59 Codex storage); no Native execution. The prior22+25 storage failures were individually aligned or corrected, not globally relabelled.

[Controlled performance findings/reproducer](../../../../probes/TASK-110-simple-history/FINDINGS.md): generated Claude-shaped100/10,000-event collection, startup, two-event append and1,000-event catch-up through the actual codec/Core. After12577931, five large unchanged opportunities total0.052s CPU/elapsed with zero Native/common body bytes read; catch-up1.631s. Owned Python echo maximum0.0383s is process-only responsiveness evidence, not Native UI. Both runtime families stay absent. Changed sources deliberately rescan fully; no persisted prefix optimization. Actual client/SQLite scale/bothOS/packages/release qualification remains108.

Next: finish remaining owning/common fixture and dead-interface migration, coherent regression/coverage/docs checks, and any demonstrated source/import/legacy gap. Retain decisive failures and existing stopped108 private evidence; no global resource/profile inventory. No active developer-owned Native/watch handle is known.

Mind: bounded semtools/current-contract recall reused relevant lessons. Captured shared [import identity versus progress](../../../../agents/developer/.notes/native-import-identity.md) and [validated cache observations](../../../../agents/developer/.notes/validated-cache-observation.md), pinned to actual controlled evidence; role alias preserved and destinations notified. No lesson or source version creates authority.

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
