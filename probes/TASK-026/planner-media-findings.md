# Default serializer omits planner media — developer/1

Pinned1.5.20 LinuxARM ELF SHA30fad8ef4f3c725f52933c111aaea17c601b9a775873369a6c08ed472cd36b64
was inspected as data only. Native executions0; no product, fixture, capability,
requirements or prior evidence changes. This explains a concrete serialization
path consistent with the qualified missing-assistant-image request98ad4cdc;
it does not prove all image formats or all possible CLI configurations unsupported.

## Consumer facts

`planner-consumer-proof.json` records eleven named functions with source paths,
Go PC/line attribution, ELF bounds, exact code SHA256 and decoded ARM64 direct
calls. The inspector validates the whole artifact SHA before reading ELF metadata.

- CortexStepPlannerResponse.GetMedia at0x7cb37d0 reads the slice at0x130/0x140.
  Descriptor field20 is already independently proved in image-codec-schema-proof.json.
- ChatMessagePrompt.GetMedia at0x7c37a90 reads0xa8/0xb8. The Gemini request codec
  buildGenerateContentRequest includes assistant(role2) mediaToParts at0x9f6cce4;
  it also includes user mediaToParts at0x9f6c93c. Thus neither the protobuf schema
  nor the downstream Gemini codec alone establishes the observed omission.
- Old TrajectoryChatConverter.StepToChatMessages at0x8bdae28..74 reads planner
  media0x130, loads it, and writes ChatMessage.media0xa8. Its presence cannot prove
  the new serializer handles that field.
- New DefaultSerializer.stepToMessage checks step type15 at0x8d72f9c,
  branches to0x8d72fe8, and calls plannerResponseToMessage at0x8d73014. It then
  returns directly at0x8d73028. The later populateMediaData at0x8d73370 is not
  on that direct-return planner branch.
- Entire plannerResponseToMessage0x8d74c30..0x8d75150 is retained in
  planner-response-disassembly.txt. It constructs role2 message/text, thinking,
  toolcalls, signatures and associated metadata. It does not read planner.media
  at0x130/0x140 or populate ChatMessage.media at0xa8/0xb8. In particular it stops
  reading the planner payload after0x118/0x128, then allocates a fresh message.
  No called media accessor/converter supplies the missing field. The indirect
  calls concern thinking policy and token counting, not a planner-media transfer.
- populateMediaData begins with ChatMessagePrompt.GetMedia at0x8d742ac and returns
  immediately when the resulting slice is empty. Its bounded entry disassembly
  is retained separately. This helper consumes constructed message media; it
  does not restore omitted media from the original planner payload.
- Complete direct-call scans in planner-serializer-callers.json and
  planner-integration-callers.json establish NewDefaultSerializer is called by
  integration.CreateSerializer (serializer.go:73), which is called by
  agentexecutor.ConstructEnvLowLevel (env.go:49), also by a summary hook and
  classifier. These are static reachability facts, not a captured runtime stack.

Inference: the new serializer's explicit planner omission is consistent with
actual assistant text arriving while its image is absent. The retained Native
case proves the omission in that receiving launch; the static evidence identifies
an available execution path with precisely that behavior. It does not establish
which internal serializer option every possible launch selects. Do not replace
this qualification with a universal native-format limitation.

## Reproduction

From works/, with the pinned ELF path supplied as data:

```sh
go run ../probes/TASK-026/inspect_planner_media.go /tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity '(CortexStepPlannerResponse\)\.GetMedia|ChatMessagePrompt\)\.GetMedia|TrajectoryChatConverter\)\.StepToChatMessages|DefaultSerializer\.(plannerResponseToMessage|stepToMessage|populateMediaData|userInputToMessage)|integration\.CreateSerializer|agentexecutor\.ConstructEnvLowLevel|genaisdk\.buildGenerateContentRequest)'
go run ../probes/TASK-026/inspect_planner_media.go /tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity unused 0x8d70f20
go run ../probes/TASK-026/inspect_planner_media.go /tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity unused 0x8d83e00
/usr/bin/objdump --disassemble --start-address=0x8d74c30 --stop-address=0x8d75150 /tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity
/usr/bin/objdump --disassemble --start-address=0x8d74280 --stop-address=0x8d74340 /tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity
```

Inspector stdout matches the three committed JSON files byte-for-byte on repeat.
The two disassembly ranges match retained text byte-for-byte. Inspection launches
Go/objdump only, never the ELF. Failed broad symbol selections were narrowed before
retaining output; no Native attempt resulted from those data-only searches.

## Scope and next action

Read/write portable image projection remains source-qualified6a458221. Actual
user PNG and linked error-tool PNG reach the model exactly in the failed case;
assistant model-context completeness remains unverified/failed for that case.
No new turn, suffix or final prefix follows. No image role relocation, invented
content, forced serializer option, field guess, unchanged replay or loss waiver.
Original reviewer assesses the supported-images/actual-omissions requirement
against FEATURE-005R3 and CHANGE-010R4 before any product representation decision.
Compatible-compaction and other independent TASK026 work can continue.
