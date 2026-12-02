# Pinned linked-tool shape checkpoint — developer/1

Read-only1.5.20 descriptor proof, no product tool implementation or Native run.
Reproduce from works: `uv run --locked python ../probes/TASK-026/inspect_tool_schema.py /tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity`.
Artifact SHA is checked first; bounded protobuf descriptors only are retained.
PlannerResponse repeated7 is ChatToolCall(ID1/name2/arguments_json3); result-side
Step.metadata5 -> CortexStepMetadata.tool_call4 uses that same type. Generic
step type132 uses payload140; Generic.result2 -> GenericStepResult.result1,
metadata2. DONE3 and ERROR7 are current terminal statuses. Signatures/private
thinking fields are named only, never content. Details/digests in tool-schema-proof.json.

Applicable MIT session-migrate fefb719088dc0157b16f071065daa30434a0b980 builder282..378
and reader1087..1330 are available in existingupstream; notices remain required.
Current code omits tool events, so loss counts alone do not satisfy approvedR4.
Adapt complete linked IDs/JSON arguments/results/error and stable blockprovenance;
never guess linkage by deque order when current native metadata provides identity.
An unresolved call must not advance a complete-pair checkpoint past its planner
row, including when several calls share it. New projection must reject old text-
only cursorformat to avoid silently skipping newly supported events. Private/
unknown metadata remain explicit losses. Actual receiving native context/oracle
is still required; descriptor shape or synthetic roundtrip alone is insufficient.
Generic tool representation is a concrete first component, not proof every
native tooltype, images or compatible compaction is preserved. Product changes
wait behind worker-exit exactsource review/native checkpoint to keep source and
wheel evidence coherent; no broader tool/interface requirement is introduced.
