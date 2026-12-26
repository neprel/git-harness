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
Active under manager43e5762a, full revised023 PASSc073fd34 and settled11013/1088; dependencies closed.108 waits110. No ACs/component acceptance claimed. Current source iscacf6e4a plus this committed common cleanup/durability correction. Shared index and owner bytes preserved. No Native/model/profile/package/CI/publication operations or inherited108 retry authority; no active developer-owned Native/watch handle is known.

Implemented:
- Existing event format/IDs/content/provenance with chronological event-ID union, deterministic ties, tool dependencies and missing-clock fallback. Daily bounded segments retain old physical prefixes while late events sort on read. Derived index summaries rebuild; nonderivable content-free source/reason losses stay authoritative in the index. Adjacent atomic saves/full rescans replace new journals/staging; partial tool pairs cannot become successful snapshots.
- Full owning reads outside short publication locks; pure current-selection checks inside. No normal source cursor/offset/prefix/graph progress is saved. Existing per-harness descriptor data retains necessary source coordinates and copied canonical/native IDs/content identity. One unresolved creation outcome is durable before Native creation, including actual owned Python SIGKILL during a second call; old actual SID mappings survive. Unknown creation restricts duplicate automatic creation, not actions/known resume/collection. Writer RAM results identify only exact copied events; first-read own turns remain collectible.
- Old valid pending saves/imports/source coordinates recover before recognized runtime files retire. Unknown/orphan/foreign data preserves/errors, preview never converts. Old locks bridge to permanent adjacent/purpose-specific empty kernel anchors without inode replacement; actual worker PID records preserve resource/definition associations. No old Native PID/boot admission. R1's saved-definition omission corrected68b5ddae.
- One serial5s managed opportunity and RAM-only cache. Actual source/recipient/context/stat/WAL/Pi SDK leaf/import/common changes invalidate reuse. Missing/error/uncertain outcomes do not cache unchanged. Managed polling never spawns a cold CLI. R1 race correction12577931 binds cached common bytes under serialization; Native checks remain outside locks.
- Ordinary private Codex app-server/TUI fresh/resume/exact-child exit restored, daemon/API-thread creation/empty_resume drift removed. OC captured-SID settlement uses at most one guarded interrupt. Minimum Pi stable reload resource remains. Source-only callback/launch routing and exact captured worker cleanup retain current recipient/CAS/nonzero-status safeguards. Claude Inbox/USER/general MCP retained; no shared-detach guarantee.
- Invalid read clocks retain content/IDs with None; serialization stays strict. Pi branch/context-edit and OC pending/tool/container boundaries remain. Common copied-context coverage credits canonical originals only when copied Native IDs are actually observed; readable imported branches missing copies refuse silent replacement. Valid selected-branch collection still merges observed events. Actual Core→Pi truncation and SDK ancestor controls pass53ea5af8.

Owning migration evidence:
- Pi673 unit/integrationP/Ruff atfeb59175. Removed checkpoint-backed OFFLINE/read-import/dead-backend and unused context producers/reconciliation/locator/activity APIs. Full SDK reads ignore old progress; explicit legacy recovery validates old copied prefixes. Actual Core legacy conversion, preview/sole-copy preservation, cold nested-file CLI restoration, receiving context, once-only candidate recovery, reload/worker/SDK/recipient/one-frame guards remain. R1 affected checks found no additional issue; these are not formal110/Native acceptance.
- OC initial506P/30F, then532P/3 stale expectations; corrected owning/API/cold/public CLI246P/Ruff atcacf6e4a. Full reads are independent of old writer/progress, explicit RAM/legacy prefix guards remain, copied mutation refuses/no second POST. Actual in-memory _native publication asdict(None) was2RED→GREEN: only persistent origins emit durable context; current RAM backend/origin still supports live reads/actions, data-only export has no cold PID locator. Preview/cold CLI/config/profile/unknown creation behavior remains tested. R1 found no additional issue in this slice.
- Prior scoped317 codec,319 selected Codex/API/common/periodic,271 Claude/Codex storage+launch and47 AG writer/recovery checks remain evidence only for unchanged examined paths. Original earlier failures remain in Git; no blanket TEST-only classification.

Current common work is NOT green. The first broad portable run was interrupted130 after96F/313P/25E/32 deselected (98s), including an obsolete worker-lease-path wait. That exact initialization/stop control now uses the actual existing worker directory, refuses an ended child, asserts no runtime family, and passes. A bounded common group is98F/131P/4E: removed checkpoint/import/generation APIs dominate, with each remaining observable being mapped before retirement. No-caller session.validated_read_context/portable_predecessor and their predicate-only tests are removed. A real new-directory durability regression was also exposed: root/parent fsync failure could falsely publish opt-in. Preflight now fsyncs new directory entries before first index publication, retries after directory-only failure, and both causal controls are GREEN. No new save protocol/tree or Native authority added.

Next: migrate common storage/preview/recovery/import/launch/20-route/portable fixtures while retaining meaningful privacy, actual cross-process locking, loss-ledger, tools/images/compaction and recovery checks; align docs and run coherent required portable/coverage gates. R1 specifically identified shared-copy literal-path privacy, parent/root fsync failure and real SQLite auxiliary-loss growth as unique observables to carry. Remaining failures are not waived. Existing stopped108 private evidence is untouched.

[Controlled performance findings/reproducer](../../../../probes/TASK-110-simple-history/FINDINGS.md): generated Claude-shaped100/10,000-event actual codec/Core startup, two-event append and1,000-event catch-up. After12577931 five large unchanged opportunities total0.052s CPU/elapsed with zero Native/common body reads; catch-up1.631s. Owned Python echo maximum0.0383s is process-only responsiveness, not Native UI. Both runtime families absent. Final changed-source performance/coherent claims must be checked in scope; actual clients/SQLite scale/bothOS/packages/release remain108.

Mind: relevant bounded semtools/contract recall reused. Shared [import identity versus progress](../../../../agents/developer/.notes/native-import-identity.md) and [validated cache observations](../../../../agents/developer/.notes/validated-cache-observation.md) capture actual reusable findings; role alias preserved/destinations notified. No new capture from routine fixture migration; no source version or note creates authority.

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
