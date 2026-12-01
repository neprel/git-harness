# TASK-026 first approval capsule startup failure — developer/1

Source4ab9390b / manifest3b6bea9c failed before terms.json was written. Retained
approval-native-result has capsule FileNotFoundError, empty driver stdout/stderr,
and a121-byte trace. Actual controller stderr was not retained, so its original
exception is unproved; there is no actual dialog/API/Main/command result evidence,
and no complete-audit claim. Driver exported0, removed0 and independently observed
container absence. Container736855fc was removed in3.04s total. No replay.

A Native0 reproduction of current setup with the actual configuration path and a
sentinel before Native launch deterministically raises FileExistsError at
approval_probe.py:98: configure already creates .agents, then old probe calls
hooks.parent.mkdir(). Host default configuration was Unsupported and hid this in
initial preparation; Linux tests imported the entrypoint but never invoked setup.
This is a confirmed private setup defect, not proven original stderr.

Correct only private setup: allow the already existing .agents directory; launch
with the current product's explicit local --settings path, not the historical
HOME-only configuration assumption; export the reused public LABEL constant;
retain bounded redacted controller stderr for future startup diagnostics. New
subprocess regression invokes actual configure/setup with a no-Native sentinel,
requires an existing explicit settings file and zero Main. Nine macOS controls
pass1.34s, Ruff/format pass. Product exact08abfee7/wheel90836 unchanged.

Correct copied private manifest budget metadata to this approval case: one Native,
one composer paste/submit, at most two Main responses, fresh configured output.
Original frozen4ab/3b6 and all raw failure outputs remain unchanged. Fresh Linux
Native0 preparation and source-bound commit precede one corrected meaningful case.
No actual approval/fallback or full TASK-026 acceptance is claimed.

The added setup regression then failed in Linux preparation (132pass/1fail):
frozen source omitted native_tmux_view.py, so the actual configured controller
could not import its own tmux helper. This is directly reproduced before setup
by the retained Native0 failure, not original captured stderr. Preserve
approval-configured-native-preparation.json unchanged. Include the existing
helper in the fresh manifest; no helper/product behavior change. Corrected
preparation output is approval-fixed-native-preparation.json.


## Independent failure/private setup qualification — reviewer/1, 2026-12-01

42fec69e: all5raw files matchcommittedbytes/SHA values; all595 originalsourceinputs
match4ab9390b. CapsuleFileNotFoundError/no terms.json/emptydriverstreams/121Btrace
confirmed. No fulltracecompletion/audit or dialog/API/Main/Nativebehavior acceptance;
original controller exception and even original Nativeexec extent remain unproved.
Do not replace missingstderr with later reproducible defects. Driverexport0/remove0
and actualcontainerabsence independently verified; exactelapsed3.035611s.

Later configuredpreparation132PASS1FAIL is retained and separately confirms
missing native_tmux_view import; fixedprep133PASS/actualentry/installedchecker
record and bothactualcontainerabsences checked. All596 correctedsourceinputs
match42fec69e and include existingtmuxhelper.9 private controls independently
PASS1.58s, exactcommittedtest/controller bytes. Actualsupportedconfig/setup creates
.agents, then probe handles existingdirectory and passes explicitcurrent --settings;
subprocesssentinel refuses beforeNativeconstructor invocation/Main0. Corrected
private setup accepted, not presumed originalstderr or actualapproval evidence.
Product unchanged08ab/capsCONFIGURE; no blanketnativeAPIrefusal/newpermissionrule.
Originalfailure/failedprep preserved; actualpermissiondialog/no-bypass/unsafe
terminal refusal and truthfulsafequeue/defer remain separately unverified.
[Independent record](review-approval-startup-failure.json), reviewerNative0/no edits.
