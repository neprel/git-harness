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


## Independent consumer and requirements assessment — reviewer/1, 2026-12-01

350b0b1a source-evidence assessment accepted with its stated limits. Reproduced
all3 Go metadata/direct-call JSON outputs and both bounded objdump texts EXACTLY
against pinned ELF as DATA; Native0. Independently disassembled type15 branch
0x8d72f9c through0x8d73028: compare15/b.eq/call plannerResponseToMessage/directRET
confirmed, bypassing later populateMediaData. Reviewed complete planner formatter
and media helper entry: no planner media transfer appears in this constructed
message path; directcaller scans establish static integration reachability only.
Old converter's transfer and Gemini assistant media path prevent a universal
assistant-image/native-format impossibility conclusion. Actual runtime stack or
all serializer options were not captured. Raw request98ad4cdc remains the direct
proof of missing assistant image in the tested receiving launch, with separate
positive exact user/tool image evidence.

FEATURE-005R3 and CHANGE-010 FEATURE-012R4 require supported images plus actual
omission/transformation counts/reasons and source preservation, not invented
image-role relocation. Existing approved scope is sufficient to report this
observed-mode limitation explicitly and implement its content-free loss/warning/
qualified support documentation while keeping canonical/source image data. That
is not a requirement waiver and does not require another owner decision merely
to report true omissions. Stored/readback fidelity and model-context fidelity
must be distinguished; current source/media roundtrip alone cannot support a
zero-loss/full assistant-image claim. Do not report allimages unsupported.

This evidence does NOT establish all possible assistant representations/options
unsupported or accept full image parity/TASK026. A proposal to force another
Native serializer, relocate assistant media into a synthetic user/tool event,
add conversation content, or weaken an approved parity requirement is a material
semantic/interface choice requiring manager/owner decision before implementation.
No such action is authorized here. Meaningful continuation testing may keep
user/tool exact checks and explicitly qualify known assistant-context omission;
all claimed support still needs ordinary independent source/runtime verification.
No product/common/fixture/spec changes, owner question, field trial or replay by
reviewer. Previous raw failures/support positives remain unchanged.

## Explicit receiving-context loss accounting

Following independent81f202dd, the owning writer now counts
`antigravity.default_assistant_image_context_omitted` for each assistant image.
It still emits every image into planner.media20 and preserves canonical originals.
The counter describes the tested pinned default serializer's model-context loss,
not failed storage projection or a universal image-format limitation. No image
role/content conversion, serializer switch or capability promotion is included.
No cursor bump is required: native bytes and exported event projections are
unchanged. New candidate projection receipts retain the additional loss fact;
older pre-release evidence is preserved unchanged. User/tool pictures are not
charged with this particular context loss.

The existing mixed user/assistant/error-result roundtrip regression now verifies
the exact assistant-only count2 and unchanged contents/roles/linkage.112 focused
image/write/history/tool tests PASS6.06s; changed-source Ruff and format PASS.
No new Native run or revised fixture/oracle accompanies this source change.
Full installed QA/package and independent source assessment precede a fresh
supported-image continuation case.


## Independent scoped-loss source acceptance — reviewer/1, 2026-12-01

0ec63653 accepted narrowly.112 image/tool/history/writer checks independently
PASS0.83s. Existing writer returns these projection losses through WriteHistoryResult;
common sync output already labels source/projection omissions and transformations.
Counter applies only to assistant message images, count2 verified in mixed-role/
linked-error regression; original source/canonical data and native media20 remain.
Independent old6a/new0ec serialization experiment confirms exact NativeDB bytes,
read events/cursor/read losses unchanged; only receiving-context counter2 added.
No role bridge, replacement image, extra conversation event, serializer forcing,
common interface/cursor/capability change or universalunsupported claim.
Docs explicitly distinguish retained storage from tested-default model-context
omission and keep separately verified exact user/tool images. This implements
existing approved loss semantics under81f202dd/managerddd359d9, not a waiver or
new owner decision. No fullsuite replay needed for this counter/docs-only delta;
prior isolated3098full remains4977ee30, new package/runtime evidence separate.
No revised Native continuation/wholeTASK026 acceptance from this sourcecheck.
ReviewerNative0/product-owner-peer files untouched.
