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

## R1 pipe-holding descendant cleanup corrected

Reviewer8c355f3 P2 fixed in product native._run: kill the OWN process group in
finally even when its leader already exited. A real Python parent spawns5s child
with inherited stdout/stderr and exits0; Budget0.3 times out and the test now
verifies descendant dead/zombie, with defensive cleanup. No Native/helper service,
registry, protocol or owner requirement introduced. No send/native scope consumed.

20product+9SEND=29Mac PASS1.77s/29Linux PASS; Ruff checks/format PASS. Revised
send-r1-manifest.json SHA256
caaa70e1f9a87218f8ddd1ff111cf2f8c8350a9ce1667f72bde532f48268b713,
180inputs/172prior frozen; [Linux ledger](send-r1-preparation-linux.json)
Native0/no binarycopy/QAe99abc74bcd70df34deae76400a2b29275733e5d5aed78e3667c2c95813d927b removed/absenceverified. Normal build and
[exact-wheel source/import](send-r1-client-package.json) PASS,
/tmp/task026-send-r1-client-dist/ wheel
f1ad7a6411a483fca6908e481e4416bd4437b22a2a8058e3812b374b82e9c837,
sdist079f66ba2a40dbf682fe2dceb7d30ef76a2d1d9ac57b0a2a0b867c0d0d1808a1.
Old565ec44 rejection/build/evidence kept. Same SEND objective/bounds/negative
budget/main2/API1; return sameoriginalreviewer/newbinding. Old conditional NOT
activated, no Nativecurrently. No new owner decision/framework/retry.026 open.

## Independent R1 corrected client and SEND preflight accepted — reviewer/1

PASS9a19d4b/manifestcaaa70e1f9a87218f8ddd1ff111cf2f8c8350a9ce1667f72bde532f48268b713.
R1 resolved: finally signals owned group after leader exit; independent real
pipe-holding-descendant regression passes.29focused tests/Ruff check+format PASS.
Verified180inputhashes/all172priorbindings, executor QAcontainer independently
absent. Exact wheel/sdist hashes and native.py source bytes match; independent
wheel import resolves from artifact and Antigravity remains unregistered.
ReviewerNative0/no product edits. Prior finding/source/artifacts preserved.

Reviewed private client's target startup environment/open-current-log/ownedHTTP/
fresh ProcessIdentity/exe/uid/cwd/pin rechecks and bounded one-child result. It
requires separately bound current conversation/expected owner; this is not
registration, busy policy or admission authority. Source-known normal SERVER/
client configuration remains necessary before startup, with no store/export or
claim for arbitrary default already-running sessions. Unicode/multiline literal
argv tests are stand-ins, not native compatibility proof for every payload.

SEND candidate invokes PRODUCTclient once after verified same-ID first Stop and
first native user/reply. PositiveAPI alone cannot pass: same-TUI secondUSER+reply,
ordered four-message native history and one verifiedUUID are required. Snapshot
prefix equality is separate; idlewake only actualfullyIdletrue. Model fixture
requires prior context/current unique second input and readiness; twoMain ceiling.
NEW negative cap2percontrolledturn/4total is explicitly manager-scoped, all fixed400/
unknownpurpose; old failures/caps remain preserved. No retry/extraagent/service.

Same45/60/85s/fullnetwork+completion/16MiBparent2MiBchild/ownedexport-remove-absence.
Forced ownedTUI cleanup does not prove End. This accepts private component and
finite SEND preparation only, not fulltask/capability/busy/import/admission.
Manager revised conditional scope bindsexact9a19d4b/caaa70e1 for ONE fresh
send-result after this PASS without further acknowledgement; old565ec44 remains
unauthorized. No required correction; actual originalreview next/026incomplete.
