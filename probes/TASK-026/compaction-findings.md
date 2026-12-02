# Current checkpoint summary mapping — developer/1

Source-only investigation for approved compatible compaction. Pinned1.5.20 ELF
SHA30fad8ef4f3c725f52933c111aaea17c601b9a775873369a6c08ed472cd36b64, Native0.
No product compaction implementation or runtime preservation claim yet.

compaction-schema-proof.json independently locates Step.checkpoint30 and
CortexStepCheckpoint.session_summary5, plus boundary fields11/12,
checkpoint_index1 and optionalmetadata. It separately identifies
Step.conversation_history111/content1; that tool output is not assumed to be
compaction. Complete selected descriptor hashes and labels are retained.

compaction-consumer-proof.json attributes and hashes current checkpoint getters,
DefaultSerializer.checkpointToMessage/resolvePrefix and actual context-summary
hook construction/selection. Generated GetSessionSummary at0x7caa8e0 reads string
at0x28. checkpointToMessage reads the same summary offset0x28 at0x8d76388 and
passes it to formatContinuationSummary0x8d75db0, or uses it in the fallback
formatted section at0x8d76434. The function eventually constructs prompt content;
the schema field is therefore consumed, not merely stored. The hook creates a
status3/type23 checkpoint at0x8d87a28..30. Native compaction can carry additional
user-intent/code-change/artifact/subagent/task context; do not flatten private
state or pretend the one-string portable model preserves those fields.

Candidate minimal mapping is public session_summary5 to CompactionContent.summary
and source-provenance tied to the stable native row. Writer could materialize a
new checkpoint23/payload30 with locally normalized boundaries/index and explicit
omission/normalization counters. Boundary semantics, interaction with unresolved
tool pairs and how current receiving serialization selects the imported summary
still require verification before implementation/runtime acceptance. In particular
resolvePrefix uses generator context metadata and validates a completed type23
header; a descriptor alone does not prove summary injection replaces a prefix.
Keep raw native/canonical prefixes and reject unsupported rewinds as before.

Reproduce from works/:

```sh
uv run --locked python ../probes/TASK-026/inspect_compaction_schema.py /tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity
go run ../probes/TASK-026/inspect_planner_media.go /tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity '(CortexStepCheckpoint\)\.(GetSessionSummary|GetIncludedStepIndexStart|GetIncludedStepIndexEnd|GetCheckpointIndex)|DefaultSerializer\.(checkpointToMessage|resolvePrefix)|serializers\.formatContinuationSummary|hooks\.(NextCheckpointIndex|LastCheckpointStepIndex|newContextSummaryHook.func1))'
/usr/bin/objdump --disassemble --start-address=0x7caa840 --stop-address=0x7caa900 /tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity
```

These inspect artifact data only. No source claims from old upstream omission
policy, no Native run, no new dependency or requirements change.

## Compatible summary source implementation

The owning codec now reads completedstatus3 checkpoint23/payload30/session_summary5
as ordered CompactionContent with native row provenance. Unknown/other checkpoint
fields are omitted with content-free counters, never flattened; missing summaries
and failedstatus7 checkpoints have separate omission reasons. Invalid/duplicate
summary encoding refuses. Existing complete-tool-pair prefix closure applies to
summaries too, so a summary cannot advance a cursor past an unresolved call.

New candidates write status3/type23/payload30 with only publicsummary5 and local
checkpoint ordinal1. NextCheckpointIndex inspection proves the first ordinal0
and last-completedordinal+1 convention. Portable events have no native branch/cut
metadata: no original includedindices/ranges/private auxiliary state is invented
or copied, and no prior native row is removed or changed. A content-free
compaction_boundary_normalized counter records that transformation, plus optional
assistant role normalization. The existing boundedUSERhistory admission remains;
no artificial user/bootstrap/modelturn is added to support a summary-only file.

Projection cursorv6 rejects v1-v5 because old readers omitted summaries. The
owner's pre-release migration exclusion applies; no released-state migration is
claimed. Candidate storage bytes for histories without summaries remain unchanged
apart from cursor format metadata; prior component evidence remains tied to its
original product/cursor version. New current Native acceptance is still required.

Manual pinned-wire tests cover metadata isolation, summary/no-summary/failure,
malformedUTF8/wire/duplicates, append/rewrite/oldcursor refusal, pendingtool closure,
ordered writer/readback/localordinals/no forgedcuts. RealCore import/readback/reuse
covers summaries together with linked errored tools and both with/without images.
124 focused tests and wholeAntigravity source/test Ruff/format pass. Independent
source review and full installed QA/build precede any fresh actualNative summary
context/newturn/prefix case; no implementation or runtime support claim from an
old-upstream omission or descriptor alone.


## Independent compatible-summary source acceptance — reviewer/1, 2026-12-01

08abfee7 source component accepted narrowly. Exact isolatedsnapshot/all358tracked
works bytes independently match committedsource.124focusedPASS1.12s/Ruffformat270
PASS/full3110portable12Native deselected89.90%107.02s PASS. Pinned compaction
schema and consumer JSON proofs independently reproduce EXACTLY as data only.
Independently disassembled NextCheckpointIndex: reverse scan type23/status3,
no completedcheckpoint returns0; selected lastordinal+1 convention confirmed.

Reviewed completed publicsummary5 mapping, ordered provenance/emptytext handling,
unknown/private field omission counters, missing/failed summary omission, malformed
singular/wire/UTF8 refusal, stable append/rewind/prefixv6 rejection, pendingtool
completepair closure, nativewriter localordinal/boundary+role normalization and
original row preservation. No guessed includedindices/privatecontext/rawprefix
replacement, source model state or added bootstrap userturn. Existing Core import/
recovery/readback/reuse checks include summary with linkederrors/images, maintaining
canonical bytes and explicitlosses. Owningcodec/commoninterfaces remain scoped.

[Independent record](review-compaction-source.json),
[full log](review-compaction-source-full-macos.log). Actual receiving Native
summary selection/context/newturn/prefix/compatibility remains UNVERIFIED. Static
consumer support and localroundtrip do not prove resolvePrefix chooses this new
candidate's summary or that normalization preserves receiving behavior. FullQA/
installedpackage and finite actualNative proof remain separately reviewable;
no compaction runtime/fullTASK026/capability/route acceptance. ReviewerNative0/
product-owner-peer files untouched; all earlier qualifications/failures preserved.
