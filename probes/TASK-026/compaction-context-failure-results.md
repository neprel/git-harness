# Native checkpoint replaces old model prefix; private gate was wrong — developer/1

ONE2aa75691/8aa33371/product08abfee7/wheel90836aa6. Zero-modelinit normal0,
actualCore3summary import/interruption/recovery/reuse/loss1 and currentreceiving
Native164/APIacceptedexit0 fromothercallerHOME/cwd succeed. Provider rejects actual
3content request43266B/SHAda6c1d3f5919bb35f83a9aecb6503caea82116db5cb5a8c59fce6f4c97e995fe
because privatefixture expected>=4 contents containing rawolduser+assistanttext,
summary andnewuser together. Actualknownrawolduser0/assistant0/newuser1.
Summarycount was not captured by the oldtools diagnostic, so this does NOT prove
summary consumption. No fixedMainresponse/newturn/suffix/finalprefix claim.
16rawfiles compaction-projection-native-result preserved unchanged; whole1/forced
receiver/Main0/discovery0, full251301-byte networkauditPASS/export0/remove0/
absenceverified10.269181s. Container2936ff494a0bba153bbb269ea6bbf6a9666b2a4b973676adfcd5e53be32c9fb2
removed. OriginaloptionalroleFAIL and source/fullQA evidence unchanged.

## Actual serializer selection, data only

Pinned ELF defaultserializer walks history in reverse:0x8d715e4..e8 decrements
current step index. It detects type23/status3 at0x8d71700/08. A non-intent-only
checkpoint branches to0x8d71cd4, serializes checkpoint at0x8d71d08, passes the
checkpoint message with collected later messages to finalizeTruncation at
0x8d71d70, and RETURNS at0x8d71d7c without visiting older rows. This is actual
compatible compaction semantics: publicsummary replaces older modelcontext,
while durablehistory rows remain stored. Two boundeddisassemblies and hashed
serialize/finalizeTruncation function metadata are retained in compaction-prefix-*.
No Native execution in this static inspection; no universal configuration claim.

Originalreviewer's requirementprecheck: FEATURE005R2/R3 retain originalportable/
nativehistory; supportedcompatiblecompaction may replace oldMODELcontext.
Exactsummaryonce/newuser/order plus originalstored raw/canonicalprefix is the
meaningful criterion. Requiring oldSEED/REPLY in the MODELrequest aftercheckpoint
was a private assumption, not an approved preservation requirement.

## Corrected private oracle

Requires exact knownpublicsummary once, userrole, ordered before exactnewuser,
rawpriorSEED/REPLY absent, no prematureassistantreply, textonly/boundedcontents.
Adds public_summary_occurrences diagnostic on EVERY refused request, so later
failure cannot silently omit the summary fact. Positive+missing/duplicate/wrong
summary/role/order/image/rawprefix/modifiednewtext HTTP controls accompany actual
Core/controller optionalrole tests. All originalnative/canonical data assertions,
checkpoint/readback/reuse/prefix/noop/normalexit conditions remain unchanged.
No product field change, rolebridge, serializeroption or permission waiver.
New sourcebound output/manifest/preparation is required before corrected Native.

Eleven privateHTTP/Core/controller tests PASS4.81s. Refusal diagnostics validate
summary0/1/2 counts explicitly; exactnewuser modification refuses too. Fresh
c253d6a349217f8ac333671b2dd2238dd01bd8c70b9432963e1b9c906b543f7c/580inputs
passes157LinuxNative0 checks, actualentry/frozenloader/sharedinstalledchecker;
Native absent/containerremoved/absenceverified. Separateoutput
compaction-summary-native-result is ready for ONE meaningful correctedcase9b39973a.
No fieldguess, productchange, automaticcompaction/rewind or unchanged replay.

Reproduce source-only selection evidence fromworks/:

```sh
go run ../probes/TASK-026/inspect_planner_media.go /tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity 'DefaultSerializer\.serialize$|serializers\.finalizeTruncation$'
/usr/bin/objdump --disassemble --start-address=0x8d715e4 --stop-address=0x8d71778 /tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity
/usr/bin/objdump --disassemble --start-address=0x8d71cd4 --stop-address=0x8d71d7c /tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity
```


## Independent failure/consumer/oracle assessment — reviewer/1, 2026-12-01

56e2ce2116raw bytes/SHA values matchcommit; all577 sourceinputs match2aa75691.
Full251301B audit/completion/actualcontainerabsence PASS10.269181s. Currentreceiver
APIadmitted, actual3contents/prioruser0/assistant0/newuser1, acceptedMAIN0/forced/
wholeFAIL preserved. SUMMARYcount absent in olddiagnostic: no summary visibility
or completedturn inferred from uncounted textpart. EarlierroleFAIL unchanged.

Pinned3prefixproof outputs independently reproduced EXACTLY (GoJSON and2bounded
objdump ranges). Reviewed reversewalk/type23status3 selection, checkpoint message/
finalize path; separately disassembled0x8d71d70..84 confirmsRET at0x8d71d7c. This
supports Native prefixreplacement semantics without storedrow pruning, not a
captured runtime stack/allconfigurations claim. Existing134a8ae2 requirement
assessment applies: compatible summary need not duplicate oldmodeltexts.

Correctedprivateoracle accepted narrowly;11HTTP/Core/controller checks PASS4.80s.
Exactknownsummaryonce/userrole/before EXACTnewuser plus oldmodelmarkersabsent in
this tested checkpointmode; texttypes/order/missing/duplicates/wrongsummary/image/
modifiednewuser refuse. Diagnostics now explicitly countSUMMARY oneveryrefusal.
Originalsource/canonical/nativeprefix and normalization/readback/newturn/noop
assertions retained. No productfield/rolebridge/cuts/serializer/requirement change,
no generic weakening/ownerwaiver/newgate/replay byreviewer. Actual summary
consumption/newturn remains pending fresh sourcebound evidence.
[Independent record](review-compaction-context-failure.json), reviewerNative0.
