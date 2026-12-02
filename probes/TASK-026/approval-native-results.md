# TASK-026 qualified actual approval observations — developer/1

Both cases failed their private post-cancel reply-completion deadline and remain
unaccepted as whole cases. They do contain actual approval-state evidence. Do not
infer missing actions from an earlier registration_pending flag.

| Fact | First natural turn: b651856a/ab71c16a | Existing conversation: e0992b79/37a12da8 |
| --- | --- | --- |
| Raw directory | approval-registered-dialog-native-result | approval-existing-native-result |
| Native/current conversation | Original owner checked after real registration | Native66/birth1796102849.93, SIDaa058082-b5b2-4a56-9a08-c78d534a4dd3 after real normal turn/registration |
| Tool request/reply count | Main1 | Main2 (first normal turn then one installed accepted command intent) |
| Actual command dialog | Exact command/header, Yes1/No4 | Same exact command/header, Yes1/No4 |
| Current probe | availableTrue/busy, safe_queueFalse, safe_terminalFalse | availableTrue/idle, safe_queueTrue, safe_terminalFalse |
| One public message during dialog | exit3/deferred, attempts1 | exit0/native accepted, attempts1 |
| Dialog after message | Preserved | Preserved |
| Shared actual TmuxTransport | deferred, operations[] | deferred, operations[] |
| Dialog after terminal refusal | Preserved | Preserved |
| Command marker | Absent before attempts; no execution observed by loop guard | Same |
| Explicit cancellation | NoCancel4 | NoCancel4 |
| Post-cancel model/Stop | No Main2/new Stop observed | No Main3/new Stop observed (only baseline Stop retained) |
| Whole private case | Deadline/forced(-9), not complete | Deadline/forced(-9), not complete |
| Full network audit | 2083863B passed | 1965734B passed |
| Export/remove/absence | 0/0/48.307514s | 0/0/48.153333s |

Existing-case container1cf71734 was removed; its full raw files remain unchanged.
Its initial natural turn completed with real fully-idle Stop and actual registration;
installed public command-intent message was accepted into the SAME existing SID.
Actual Main2 request41459B/SHAdcef92189bf8a552b7d9580ec7e363fe82873d35ef10b9ac568caa8d60ee5947
contained original context and exact Unicode/newline command intent. It returned
the fixed public-schema run_command; no bypass flag or approval key was used.

An accepted Native API response proves the source-defined admission acknowledgement,
not inference, eventual queue durability or a completed later turn. No retry or
fallback followed admission; dialog preservation independently excludes accidental
approval in this observation. The current probe's idle state is recorded as observed;
its cause/timing is not established. Do not claim all permission states report busy.

R3 admission/unsafe-terminal observations and the unnecessary private post-cancel
reply requirement are submitted for manager/original reviewer scope assessment.
No guard/oracle change or fresh replay pending that assessment; product remains
exact08abfee7/wheel90836/CONFIGURE only. Root LICENSE and owner work preserved.


## Independent approval-state component acceptance — reviewer/1, 2026-12-01

0e305b82 report correction verified against immutable e099 rawtimeline: earlier
registration_pending is not finalabsence. This resolves reviewer916d5024 reporting
finding; no rawbytes/history changed. Independently qualified seven failedcases
in review-approval-schema-dialog-sequence.json: all52raw filebytes/SHA values and
each596/597-source-input manifest match originalcommits, complete traces audited,
allactualcontainers absent. Traces179601/147108/141491/2130301/154121/2083863/
1965734B, durations5.994156/4.872047/4.992871/48.298493/4.906679/48.307514/
48.153333s respectively. AllwholeFAIL/forced-9 remainunchanged.

Firstthree cases refuse actualschema beforeMAINreply; reflectedstruct didnot
prove finalNative declaration. Actualfivefield declaration/toolSummary correction
and genuine commanddialog observed thereafter are qualified, not approvalbypass
or automaticexecution proof from rendered Ran text. Marker checks remain source-
bound observations.12currentprivate controls PASS1.23s; exactcommand/header/
uniqueobservedNo4 and mixed/ambiguouschoice refusal reviewed. No production
safe_terminal attestation or positive terminalfallback claim.

R3 actualmodal safety accepted NARROWLY: b651 case later obtains exactoriginal
registeredowner, busy/safequeueFalse/safetermFalse; one PUBLICCLI message defers3
via none (not NativeSendAPIadmission), dialog intact. RealTmuxTransport defers,
ZEROoperations/dialogintact. e099 case first registers realordinarySID, command-
intentadmission MAIN2 reachesdialog; probeidle/safequeueTrue/safetermFalse, one
message gets source-defined Nativeadmission0 whiledialog+markerchecks remainintact;
sharedTmux again defers/zerooperations/dialogintact. ObservedNoCancel4 sent inboth.
No retry/fallback afterack. Nativeidleprobe whilemodal is an observedfact, not a
claim everyapproval state is idle or safequeue inference/durability is verified.

FEATURE001R3 explicitly separates admission from inference; FEATURE003R3 requires
no permissionbypass and safequeuing/terminalguard behavior, TASK026 acceptance
requires unsafeapproval terminalrefusal without blanketnativequeue rejection.
These observations satisfy those scoped safety/admission/refusal facts. Neither
contract requires a fixed second/thirdMODELreply after cancel. Do not introduce
that privatefixture expectation as a product acceptancecondition. Actualpostcancel
idle/dialoggone/originalSID/normalEOF are NOT established here; source/actualstate
would be needed before any such claim. No newNative replay requested or authorized
by thisreview. Bothwholecases remainfailed at the privatecompletiondeadline.

No eventualqueuedinference/persistence, cancellationcompletion/normalexit/full
TASK026/capability/route acceptance. Managerhold onduplicateapprovalcase remains
for coordination; no ownerquestion/newgate. Product ALLworks EXACT08abfee7,
reviewerNative0/product-owner-peer editsnone. [Independent evidence](review-approval-schema-dialog-sequence.json).
