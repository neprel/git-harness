# Pi actual validation: prepare rejects captured HOME input

Run46973348681 exact reviewed0c88f7c633f70aea4d7eb7c16e6d9358a597d81f
FAILURE:1 test/1 failure/0errors/0skips59.61s. No outer165 timeout.
Controller392 first a.wait(idle) ->wait228; capsule221 returncode assertion.
Later sends/reload/history/import/receiving-context oracles were not reached.

Live run/head/digest/report verified: artifact15656063128 macos-pi-1, ZIP SHA256
145c088dca37edd3a8bcba3dbd0f01eae5563f41ad1e5043b667c28cb6283ff4.
Original single report/member hash provenance retained. Raw job log private0600,
49830 bytes SHA2562fc4fbbc867a7e2f1fb35718de645274fd10a46614661e812e7344bd43eb816e.
Actual Darwin24.6.0/x86_64/Pi0.80.6 entryaf302f23/Node22.19.0 binary8dfcb315;
current installed resource gate and pin checks precede first idle. Preparation
PASS/nativecaseFAIL/artifactuploadPASS; scoped Linux direct intentionally skipped.
No raw Native transcript/path/PID/credential/provider contents exported.

## Pre-cleanup facts and exact-source mapping

Rendered warn_native_operation=True; other closed warning flags=False.
Six metadata scalars: operation1/kind8/site3/line17/caller3/caller_line26.
[Mapping and exact-source hashes](source-mapping.json) tie this to prepare,
GitHarnessError (including subclasses), read_context.py line17 called by line26.
Line26 unconditionally evaluates path(environment.get("HOME")); line17 raises
HistoryConflict when that value is non-string, empty or contains NUL. This is the
invalid-value branch, not the separate noncanonical-path branch at line20.
HistoryConflict derives from GitHarnessError. In the prepare source path,
native.verify obtains its filtered environment from captured parent.environ()
and invokes agent_directory(environment,cwd) during parent-identity validation.
Thus the observed metadata is consistent with rejection of captured HOME input.

Site/caller are the LAST TWO KNOWN allowed-module traceback points, not guaranteed
absolute innermost/immediate frames. Rendered metadata is the LAST MATCHING
warning in the retained buffer, not independently authenticated raw exception or
entire warning chronology. Source mapping does not establish why the parent
environment read returned an invalid HOME, whether the real process environment
lacked HOME, or whether OS/psutil/Node-title handling affected that read. Do not
claim a native title, SDK, permission or budget cause. This mapped prepare path
refuses before subsequent argv/title/build/resource/resnapshot checks; negative
warning flags do not prove those later checks ran/passed. No guard weakening or
replacement environment fallback is justified by this observation alone.

Target_present=False at last existing state query. Owner_present/owner_alive/
probe_available/probe_idle=None UNQUERIED, not known false. Trust prompt and
controller session-only selection observed; trusted=True is not a separately
authenticated Native consent receipt. View_exited=False is last-pump observation,
not atomic liveness. A target might have existed earlier; not retained. Duplicate
failure_facts entries remain ONE failed test. No provider request count or later
functional success inferred. Previous Pi failures/Agy902/OC11878 remain unchanged.

## Next source work

Original reviewer assesses this SAME artifact, no replay requested. Source-only
investigate the captured parent-environment read on pinned Node/psutil/Darwin,
using permitted existing code and ordinary Python/shell/Node source controls.
Do not execute cached Native client or import raw upstream source into Git.
Report a verified minimal equivalent environment/profile proof before any product
correction; maintain exact parent/profile/resource/resnapshot/ownership guards,
no guessed HOME/default/user environment substitution. Manager coordinates any
actual follow-up; no new run/retry/push/dispatch in this evidence checkpoint.
TASK-028 WORK/PiCodexClaude+allfivecyclepending/TASK-016 held; LICENSE preserved.
