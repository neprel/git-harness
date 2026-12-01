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
go run ../probes/TASK-026/inspect_planner_media.go /tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity '(CortexStepCheckpoint\)\.(GetSessionSummary|GetIncludedStepIndexStart|GetIncludedStepIndexEnd|GetCheckpointIndex)|DefaultSerializer\.(checkpointToMessage|formatContinuationSummary|resolvePrefix)|hooks\.(NextCheckpointIndex|LastCheckpointStepIndex|newContextSummaryHook.func1))'
/usr/bin/objdump --disassemble --start-address=0x7caa840 --stop-address=0x7caa900 /tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity
```

These inspect artifact data only. No source claims from old upstream omission
policy, no Native run, no new dependency or requirements change.
