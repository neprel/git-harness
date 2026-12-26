---
id: TASK-109
title: Preserve Claude Inbox USER history and validated cursor continuity
priority: 1
points: 8
estimate_status: agreed
worker: developer/1
reviewer: reviewer/1
change: CHANGE-023
specs: ["git-harness/FEATURE-005", "git-harness/FEATURE-008", "git-harness/FEATURE-011"]
depends_on: ["TASK-103", "TASK-106"]
---
# Objective
Include supported persisted Claude Inbox USER messages in common history while preserving exact existing source/prefix/loss and cursor semantics.

## Scope
Fix the actual43d94f01 retained Native transcript mapping omission: Inbox USER isMeta is excluded by Channel-only conversation recognition even though the selected parent chain and complete assistant reply include it. Use the exact retained Native family/source and strict owning recognition; preserve literal stored USER representation/provenance and ordinary metadata exclusions. Keep graph/branch/compaction/import and no-rewrite guarantees. No Native retry, broad source hunt, cursor reset, silent backfill, body-digest registry or process authority for durable reads.

A peer-aware default cursor/mapping may distinguish new semantics. Preserve qualified legacy ordinary/Channel reads. Existing valid graph-v3 history with no consumed Inbox omission must continue when its first unread supported Inbox message arrives, through the smallest owning-validated format-lineage seam. Core must not parse Claude records or globally accept mismatched formats; default exact-format refusal remains. Already consumed omitted Inbox messages cannot be inserted before committed events or losses silently changed; incompatible prefix must refuse precisely without mutating history. No public/portable format migration is selected.

## Acceptance criteria
- [x] Retained complete Inbox USER and assistant are exported in order with literal text/event identity/provenance under existing selected-graph rules; ordinary meta and malformed/foreign peer-like data are not broadly promoted.
- [x] Fresh full/incremental reads, suffix append and repeat are consistent and loss accounting/idempotence holds; incomplete tails wait, fork/rewind/newer selection/compaction/foreign source guards remain.
- [x] Valid legacy graph-v3 consumed prefix without omitted Inbox continues into a first unread Inbox suffix without reset/manual history deletion; owning-qualified transition validates prefix/loss/context/import projection and default Core format mismatch still refuses elsewhere.
- [x] Already consumed Inbox omissions or changed historical prefix/loss/import basis refuse before canonical publication, preserving original native/canonical bytes; no insertion/backfill/semantic relabel disguised as continuity.
- [x] Existing v2/v3 ordinary and Channel compatibility/refusal rules and real source/projection/cursor/atomic guards remain; no new owner/receipt/lineage registry or broad normalizer.
- [x] Meaningful retained-source/owning synthetic/Core controls and docs pass with bounded affected verification; actual changed Native ordinary/direct/busy/resume/bothOS/final qualification remains108.

## Progress
Implemented source **7d44c516**, final single TEST addition **99e3d807**. Native Inbox peer USER recognition is structural and literal; unknown/malformed metadata stays excluded and historical peer fields never grant current authority. Existing selected graph, parent/complete-turn/pending/tool/compaction/branch guards remain. New reads/imports use graph-v4; unchanged v3 ordinary/Channel reads retain v3. A first unread selected Inbox suffix upgrades only after exact old/new consumed-prefix graph/events/provenance/omissions equivalence. Already consumed Inbox omissions refuse before publication. v2 policy stays unchanged.

The tiny pure owning cursor_lineage relation permits only same-Claude-source v3→v4 with increasing record/byte positions. Core uses the existing adapter registry only for a mismatched format; default exact remains. Its actual reader still validates bytes/prefix/context; exact validated_from, canonical boundary, pin and target CAS remain. Historical imported-v3 cursor/projection/import identity remain unchanged through current-v4 reload and repeat. No new persisted proof, Core Claude parsing, registry, cursor reset or canonical rewrite.

Verification: **125** owning/Channel/graph controls plus **228** storage/managed/synchronization/cross-route and **137** import/recovery/preview/supervisor checks passed. Final same-file **37P** includes one added live USER-prefix→assistant-suffix identity control; the earlier owning set had36 from this file. Global Ruff and both affected guide links pass. R1 affected-source check7d44c516 found no additional blocker; final99e3 adds only that one TEST. Initial new TEST setup errors (missing create=True, mutation with no changed bytes, unknown saved context and invalid nested writer) were corrected or removed; no product failure or concurrency proof is inferred from them.

Read-only replay of the actual retained43 Native file passes exact USER/assistant literal/provenance/full/repeat, stable actual USER-prefix→assistant suffix equality, original consumed-v3 refusal and unchanged native bytes. No raw transcript/provider body is in Git. This is controlled reader evidence, not a repeated Native run, repaired existing canonical store or actual108 receiving qualification. No Native/package/CI freshness action for109. The already-started108 OpenCode case remains separately bounded by its existing watchdog and cannot qualify109.

Mind: recalled101 graph/lineage and106 prefix/import/atomicity decisions; captured the reusable consumed-metadata/prefix-semantics lesson in [shared developer notes](../../../../agents/developer/1/.notes/native-checkpoint-discovery-inputs.md). Real shared index and owner bytes preserved. All actual Native fresh/resume/direct/busy/bothOS and package/CI/release gates remain108 after successful109 closure.

## Estimation
Initial manager proposal8. This couples an owning Native USER family with versioned full/incremental semantics, historical consumed-prefix/loss validation and a narrow Core/import format-continuity boundary. TASK1018 and TASK1068 are useful completed comparables for cursor/branch/legacy and atomic preservation. This excludes108 Native fixture/package/CI effort, elapsed diagnostics and any new general migration framework. Developer proposes with bounded design assumptions, reviewer gives ONE agreement/counter, then normal resolution; no number may waive valid legacy unread-Inbox continuity or permit backfill.

Developer/1 proposes **8 points**, preserving initial8. This scope includes strict persisted Inbox USER mapping, full/incremental graph-v4 consistency, exact old-prefix event/provenance/loss equivalence, compatible v3 unread-suffix transition and consumed-omission refusal. Core default exact format stays; the narrow owning seam also covers unchanged historical imported cursor/projection and storage reload/repeat, without a new registry or Core Claude parsing. Completed TASK-101 (8) and TASK-106 (8) are proportional cursor/branch/legacy/atomic comparables. The earlier informal5 excluded required legacy continuity and is superseded, never settled. Existing selected graph code is reused;108 Native/packages/CI and elapsed prior work are excluded. This is the ONE affected109/108 proposal, not implementation authority. Mind: recalled101 format lineage,106 prefix/import guards and retained43 evidence; [bounded findings/design](../../../../probes/TASK-108-inbox-history/FINDINGS.md) records the actual gap and superseded alternative.


Reviewer/1 agrees **8 points** in this ONE affected109/108 response. Strict owning Inbox mapping plus exact v3 prefix/event/loss validation, an unread-suffix format transition and historical import/reload safety are proportional to completed TASK-101/TASK-106 (8 each). Reuse selected-graph code; do not add a migration framework or count108 Native/package/CI effort. The earlier informal5 excluded required continuity and is superseded. This settles complexity only: incompatible consumed omissions still refuse, valid unread-Inbox continuity remains required, and manager activation precedes implementation.

## Review request
Initial normal component review of source7d44c516/final TEST99e3d807 against all six criteria. Review the narrow owning family/prefix/lineage and historical import reload relation with the meaningful owning/Core controls above. Adequate checks are reused at their stated scope; no Native replay or package/CI gate is claimed. Actual retained data stays private behind the108 known-case pointer; safe reproducible shape and compatibility rationale are in [bounded findings](../../../../probes/TASK-108-inbox-history/FINDINGS.md). TASK108 remains paused pending normal109 closure.

Manager2026-12-26 assigns initial109 review to reviewer/1 at source7d44c516/final TEST99e3d807. Independently assess all six owning criteria, especially actual family recognition, consumed-prefix loss equivalence, first unread-v3 continuity and historical imported-cursor reload/default refusal. Reuse491 scoped/Ruff/docs/private actual evidence; no Native or package freshness requested.108 stays paused pending successful109 closure and actual qualification.

## Review
Pending.

## Decisions
Required by already approved023 Inbox and actual-history outcome; no new product intent or owner questionnaire.109 closure is required before108 readiness. Further material unsupported lineage semantics or architectural scope must be dispositioned before expansion.


## Manager activation
Implement the smallest strict owning Inbox mapping and qualified v3-to-peer-aware cursor continuity described in the settled proposal. Keep selected graph/branch/pending pair/ordinary metadata, literal Native text/event/provenance/loss rules. Validate old consumed physical prefix under both interpretations before allowing a FIRST unread Inbox suffix; already consumed omissions or changed prefix/loss/source/context/import basis refuse without canonical/native mutation. Existing v2 policy remains as approved; do not silently claim unsupported transition.

Core default exact format stays. Use only the necessary owning-qualified transition and historical imported-cursor relation; preserve original imported v3 cursor/projection rather than relabelling it. Cover storage reload/repeat, normal/imported sources, atomic/no-publication failures and foreign/malformed format pairs. Core must not parse Claude transcript internals; no general migration/normalizer registry, body digest ledger, live-owner proof or new portable format. Keep Native/file work outside publication locks and final source/context/selection/CAS guards.

Necessary retained-source read-only checks and meaningful owning/Core codec/import/cursor/loss tests/docs are authorized. No further Native run, new source hunt, owner state/profile/credential, paid inference, dependency, CI/push/package freshness or108 qualification action. Product code may proceed now without per-file grants; direct concrete reviewer source discussion applies. Escalate material semantics/framework/effort gaps before expansion. Preserve accepted103-107 and108's committed checkpoint plus real shared index.

Submit normally when all six owning criteria pass, preserving private retained transcript locally and safe synthetic controls in Git. Actual fresh/resume/direct-busy/history/bothOS qualifications resume only in108 after successful109 closure and manager disposition. Mind: recall101 graph-prefix/format and106 context/import atomicity lessons; evaluate capture at the real format-boundary failure/correction, not each routine step.
