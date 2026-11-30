# Existing-TUI send and private native client preparation

SOURCE PREPARATION PASS. [Exact preflight](send-preflight.md)/send-manifest.json
SHA2565cea00bb82e3912f0fc2b822e902bc6bb4273c88c719eaf26ad8506616d86d7d,
180inputs/all172prior exact. New product native.py+19tests and five SEND probe/
fixture/hook/history/tests files plus preflight. No public adapter/CLI choice/
capability/default/common-spec/shared-contract change or new dependency.

19 private product tests +9SEND preparation tests =28Mac PASS1.50s/28Linux
PASS1.55s. Ruff check/format7files PASS. Actual bounded Python stand-in processes
only, no Native. Target process startup env supplies actualconfigured context;
psutil environ can reflect startup values, so no dynamictokenrotation/default
unconfigured-session support claim. Same-owner/exe/cwd/uid/pin/birth rechecks use
FRESH Process objects to avoid psutil birth/exe caching. Actual open file identifies
owner's log, not latestprofile entry; nativeheader/capturedaddress plus current
ownedlistener. API result preserves timeout/outputlimit/ownerchange uncertainty,
explicit error redaction, no retries/admission or lifecycle claim by itself.

[Linux ledger](send-preparation-linux.json) verifies180sourcehashes/Nativeabsent/
ViewRenderer/import prerequisites, networknone/DNS127/no mounts or ports.
QA830ffb93ccb9144e2b229c7c5b0102b58ce66585b57d5d11f94411de418e5db0 removed/independently absent, Native0/no binarycopy. Normal
uv build--no-sources wheel/sdist PASS and [exact extractedwheel import/source-byte
check](send-client-package.json) PASS; artifacts /tmp/task026-send-client-dist/.
Wheel2482db53c71703e29e1abe4413b33118f847d42c77a37ccd3ad27ffb67c3907d,
sdist401815c43386746eab5c5d4dabb41e28fe8ca6a0a13e74fe1871b73430260c78.
Tests/probes excluded from wheel. No unchangedhistory22/fullsuite/native replay.

Initial product tests had13fixture mkdir errors because commonfixture already
created work; fixed exist_ok. Early Ruff/import/format fixes made before final
binding. First wheel import used hostPython3.9 instead of supported uv interpreter;
corrected uv run/exactwheel import passed, retained in JSON evidence. No Native
or model resource consumed by preparation failures; all prior actual cases frozen.

Manager permits NEW Main<=2/knownauxnegative<=2percontrolledturn4total/API<=1SEND,
no positiveaux/unknownpurposeclaim. Same45-60-85/privateLinux/currentUUID/normal
SERVER/clientenv/boundedoutput/fullaudit/cleanup. External controller sends through
PRODUCTclient once after first verified sameID Stop/history; requires API0success,
secondUSER+assistant in sameNativehistory AND both visible in sameTUI before
completedturn qualification. Idlewake only ifactualfullyIdleflagtrue. Owned TUI
cleanup canforced-9; SENDobjective0 is NOT End/fulladapter acceptance. No token
store/export/service/sidecar/extraagent/metadata replay/modelretry.

Normal userlaunch MUST receive SERVER/clientsettings before Native starts;
existingunconfigureddefaultTUI notcovered. ActualUUID arrives at first natural
userturn; no product discovery inference is introduced. Full registration,
watcher/timer/lifecycle/--from/unicode/partial/busy/switch/import remain future
integration/acceptance. Existing approved history code deb77bb retained. No
publicinterface change; report materialsetup conflicts throughmanager.

Original exactsource/focusedreview then manager finiteONEscope before fresh
send-result. No Nativecurrently authorized.026incomplete/015held/018open;
rootownerAGENTS/LICENSE unchanged/unstaged.

## Independent preflight finding R1 — reviewer/1, 2026-11-30

Required product-client cleanup correction before acceptance of565ec44/5cea00bb.
Independent28focused tests and Ruff check/format PASS, but they cover only the
direct client being alive at timeout. ReviewerNative0/no product edits.

P2: native._run finally signals the owned process group only when process.poll()
is None. If the direct client exits0 while a descendant retains stdout/stderr,
selector reaches the time limit and returns incomplete, but poll is already0:
the group is never signaled and the descendant remains alive. Thus bounded owned
cleanup can leak a child despite returning uncertainty.

Independently reproduced actual _run with a Python stand-in: parent spawns a
same-group5s sleeper inheriting pipes, writes its PID, exits0 immediately. With
Budget(.3), _run returns Result(started=True,complete=False,returncode=0) and
os.kill(descendant,0) succeeds after return. Reviewer then killed the owned group
in finally; no Native executable or external resources used.

Minimum correction: ensure owned group cleanup also covers surviving descendants
after the leader exits, with existing narrow process-group ownership and bounded
reaping/uncertainty semantics. Add this focused real stand-in regression; no
process-management framework, retry or broad cohort/native replay. Rebuild/rebind
changed product artifact and return to original reviewer. Preserve earlier tests/
source/evidence. Manager conditional scope requires PASS without correction and
is not activated; task remains with original developer/1,026incomplete.
