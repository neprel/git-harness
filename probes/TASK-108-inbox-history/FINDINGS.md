# Claude Inbox USER history mapping

Source: TASK-108 corrected ordinary node at43d94f01, Claude2.1.358/LinuxARM64. The existing isolated runner returned1F/3 deselected after preparation0, exact main receiving request, fixed reply and fresh Core0. The strict post0 original-source gate failed; no new Native observation is needed to identify this mapping gap.

The failure-only private archive behind local `/tmp/task108-prepared` retains the exact selected native file and context/cursor/basis. Do not copy the raw provider text or native file into Git. `reports/claude-ordinary-43d94f01.private/test_owned_core_ordinary0/claude-evidence/` contains `canonical-comparison.private.json` and `closed-native-history.private/`. R1 independently inspected those originals. Earlier ecd2 lacked the selected file; this result does not establish that earlier failure's cause.

## Supported finding

Native USER record6 is selected through assistant20's attachment-parent chain. It has USER role, `isMeta=true`, `isSidechain=false`, peer origin/turnOrigin and system promptSource. Its complete615-character text contains the exact test payload once, matches the finite observed TEST envelope and equals the captured receiving request text. Assistant20 is the exact fixed reply with end_turn. Latest selection includes both records.

`works/src/git_harness/harnesses/claude/history.py:_conversation` excludes that USER because `_channel_user` recognizes only the old Channel form. Canonical history therefore contains one ASSISTANT instead of the required USER/ASSISTANT pair. Source and canonical-prefix identity match. Native persistence is present; provider arrival alone is not the basis of this finding.

Current graph-v3 cursor has consumed28 records and accounted the omitted USER as metadata. A predicate-only edit could silently reinterpret an already consumed prefix. Do not reset a cursor, insert old events, rewrite cumulative loss accounting, normalize away the Native decoration or infer historical peer liveness/authentication from the record.

The external timer snapshot occurred immediately after Core0 and before strict history validation: its captured process was alive and its one original row was running. Timer verification and explicit cleanup were not reached. Later fixture resource cleanup is separate; no parent-finalizer cause is claimed.

## Proposed owning correction; implementation paused

Recognize only the supported Native Inbox USER family: correct USER/role, metadata flag, non-sidechain/non-summary/non-transcript-only, complete peer-origin/turnOrigin/promptSource shape and nonempty plain text. Retain the entire literal content, UUID and native provenance. Peer PID/start fields are historical input data, never current READ or SEND authority. Do not use TEST envelope digests as a runtime codec.

Reuse the existing graph selection, completed continuation, pending/tool-pair, compaction, fork/rewind and physical-prefix rules for this family. Unknown metadata remains omitted. Full, incremental and later-live reads need one interpretation.

The first conservative proposal refused every selected Inbox on v2/v3. Manager95c457be did NOT select that limitation: it would block approved automatic latest-history continuity for ordinary1.0.9 users. The required correction uses peer-aware graph-v4 for new reads/imports and a tiny owning-qualified transition for a validated graph-v3 prefix followed by a real unread Inbox suffix. Core default format equality remains; Core must not parse Claude records.

Claude must compare the exact saved prefix under old and peer-aware interpretations, including graph/event identity/provenance and omissions/loss accounting. A consumed omitted Inbox is incompatible and refuses before publication. Compatible old prefixes append only new suffix events. Do not flip formats on a zero-progress repeat. Historical imported cursors/projections remain unchanged; storage reload must accept only the owning-qualified relation between that original import boundary and the validated current cursor. Generic checkpoint lineage/refusal, same-record cursor equality, context/pin/atomic guards remain. No new registry, persisted proof, cursor reset or canonical rewrite is selected. Exact structural API shape is implementation work after estimate readiness/activation.

Owning controls should cover the actual retained graph privately plus synthetic exact-family positives, malformed/unknown metadata negatives, full/suffix/repeat, completed continuation, pending completion, fork/rewind/compaction and mutation/shrink. Include v2/v3 ordinary/Channel compatibility, consumed Inbox refusal and compatible unread-suffix transition, inactive-Inbox no-op, stable loss accounting, importer/storage known-format consumers and forged prefix/cursor negatives. Tests must not weaken the existing strict pair gate.

Developer scope assessment for the REQUIRED continuity scope is **8 points**, matching TASK-101/TASK-106 cursor/branch/legacy/atomic coupling. The earlier5-point mapping-only assessment excluded the now-required compatibility seam and is superseded; it was never a settled estimate. TASK-108 remains8 for integration only. ONE affected109/108 estimate batch is recorded in the canonical tasks; estimation is separate from activation and implementation.
