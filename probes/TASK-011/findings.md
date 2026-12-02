## Current resumed source gap and next implementation step

TASK011 resumed after acceptedCore/CHANGE004 foundation and acceptedOpenCode;
TASK006 wasindependentlyacceptedbfedb37 duringthis sourcework. ExistingCodex
pin0.165.0/source360319d8, procpsARMimage3e1fb03d andpriornativecontrols remain
qualified; no newpin, nativecampaign or paidinference started.

| Piece | Existing verified source/evidence | Current gap / action |
|---|---|---|
| Read-only native RPC | remote.rs /rpc WebSocket-over-UDS; native-api2 exactID/cwd/version/loaded/status/canAcceptDirectInput anddaemonOSpeer verified | Adapt existing smallclient into Codex-local bounded readonly API withmockUDS regressions, no publiccapability yet. |
| Native idle/busy queue | queue_cmd.rs andnative-tui-queue3/native-busy actualfixedproviderwake/queue, owneddaemon/updatercleanup | Connect throughcurrentdeliver withfresh exactnativechecks/receipt; acceptance is not processing. No --resume delivery. |
| History | ExistingMITadapted history.py/storage.py, exactnativeimport/media/compaction/read-resume evidence | Wireexistingcomponents tocurrentread/write requests withorigin/cursor/projection andcurrentwriterchecks; no duplicateconverter/runtime session-migrate. |
| Config/hook discovery | Nativehooks JSON merge/discovery/session snapshot source; native-hooks2 ordinarytrustconsent evidence | ImplementselectivePythonfragments/installedinvocationguard; preserveuserhooks/trust/nestedroots. Do not enableunverifiedlifecyclehelper. |
| Runtime and delayed callback | Start/End schema containsstableSID/cwd/path/source/reason, no pairedgeneration; nativeparentdaemon survivesview changes; oldwriter-inode candidatefalsified | Re-evaluateactualnativehook snapshot/process/readonlyevents againstcurrentprocesscontract andoptional004. Needimmutableoldcallback association; no rereadtoday'slabel, inodeauthority ornewframework. Unsupportednativepaths stayexplicit; don'tinventuniversalnewconstraint. |

Implementedinitial Codex-local nativeRPC readonlyclient, adapting
existingAPI2probe: exactpeer PID/birth andpinnednativeversion/home, bounded
WebSockethandshake/frames/totaldeadline/JSON andstrictsessionmetadata checks.
This neitherstartsdaemon norinvokesinference anddoesnot itselfgrantlifecycle
authority. 101 focusedAPI/history/storage tests pass, includingactualprivateUDS, handshake/frames/notifications, strictRPCid/version/home/threadfields, deadlines anddaemonbirth/peer checks. Mac unitrun mocks onlyunsupportedOSpeer call; Linux useskernelSO_PEERCRED. Initialmockserver teardownracefailed1/25 thenfixedjoin-before-close; originalfailure preserved. No publiccapability/nativeproductreplay yet.

# TASK-011 initial interface investigation

Developer/1. TASK-007 independently accepted at5ff9e3a. No Codex product changes
or native client execution yet; capabilities remain empty. Root LICENSE preserved.

The current native test lock/provisioning pin is Codex0.144.4. Its verified release
source inventory has SessionStart/Stop but no SessionEnd runtime handler, and the
complete CLI subcommand enum has no queue command. This is source evidence, not a
runtime support claim. Existing baseline cannot cover the full current FEATURE-007
interface. Release tag peels to8c68d4c87dc54d38861f5114e920c3de2efa5876; root tree
is d6dab766c34a30ef1cd9c963c6ed6754e7367234. Per-file Git blob/SHA-256 checks and
Apache LICENSE/NOTICE are under codex-source-0.144.4.json and codex-source/.
The initial source assertion equated a ref-tree response sha with the commit tree
sha; the API response uses the commit sha for that request. Separate immutable
commit/tree/blob checks now establish provenance; codex-ref-check.json preserves
all observed values and git ls-remote independently confirms annotated tag/peel.

Codex0.165.0 release source at360319d8dee62d87e2d59fc0c21805d79519cfed has Queue
and SessionEnd handlers. End defaults to1s and caps at3s, within native shutdown's
5s bound; generated shutdown must reserve time for stop even if sync fails. This
matches the newer installed version observed by TASK-001, but hooks/queue/native
resume still require fresh isolated runtime verification. See codex-source-0.165.0.json.
Request manager approval to update only the Codex test pin/integrity lock to0.165.0
for native verification; no other client or Node version change proposed. Do not
edit those pins before reply.

Pinned uv base index supports Linux arm64 and amd64. Existing native provisioning
is Linux x86_64 only, so a no-network amd64 bootstrap is being tested before any
client launch; image download remains in progress. Verify actual egress denial
and syscall auditing before native execution. macOS's existing helper refuses
client launch because syscall audit is unavailable; do not waive that boundary.

Pinned session-migrate Codex/common/model/jsonl/error/LICENSE files were retrieved
and match TASK-001 SHA-256 manifest. Retain MIT notices when adapting applicable
history code. No experimental code is product code or native acceptance evidence.

## Confirmed local amd64 audit limitation

The pinned base bootstrap completed as Linux x86_64; own /proc/exe is the expected
Python path and real IPv4/IPv6/DNS errors are ENETUNREACH with loopback reachable.
The Git/strace prerequisite image completed. A fresh no-network/no-mount container
with SYS_PTRACE ran a synthetic Python loopback connect under strace: child exits0
and connects, but trace contains no loopback connect. Audit is therefore unproven
under amd64 emulation on this arm64 engine. No native client was launched. Probe
returns4, result unavailable, and container removal is confirmed. See
amd64-audit-probe.json, amd64-audit-driver.json and commands. The initial archive
attempt had a relative Git pathspec error before any container; attempt1 metadata
is retained and the corrected source archive was used for the actual probe.

The native audit helper should positively verify it can capture a synthetic
loopback syscall before any client, rather than accepting an empty trace as proof.
A native arm64 route needs the existing Node22.19.0 arm64 archive (official digest
recorded), Codex's already locked linux-arm64 artifact, and generic provisioning
architecture selection. Request manager approval for these test-infrastructure
changes; no runtime dependency/Node/client version or foreign harness change.
Keep x86_64 native support/gates unverified locally; do not bypass the audit.

## Verified infrastructure checkpoint

Approved candidate pin bdf36bb contains only Codex0.165.0 lock/provisioning/docs
changes. Generic audit/arm64 infrastructure is68b4757; 36 focused tests and the
corrected full884-test suite pass, actual branch88.28%. The original full run's
timer output-synchronization race (883 pass/1 fail) is retained; five targeted
rechecks plus full rerun pass after waiting for the existing send outcome before
Ctrl+C. Timer product behavior/accepted requirements were not changed.

Actual arm64 preflight on68b4757 passes mandatory grandchild trace capture, real
loopback, child IPv4/IPv6/DNS denials and rejection of the deliberate external
attempt. Container removed. Source-archive and script/image hashes are recorded
in arm64-audit-driver.json/probe.json. No Codex client has run yet. Node/client
provisioning and native behavior remain required. Old baseline preflight is
retained under baseline-arm64-audit/; amd64 failure remains unavailable.

## Native arm64 provisioning and first execution

`provision-arm64.py` runs the checked source provisioning script from works/ in a
fresh container, installing only public Node22.19.0 and Codex0.165.0 artifacts.
No Codex client executes during this connected setup. The observed arm64 vendor
path matches the provisioner; lock/archive/binary hashes are in
arm64-provision-manifest.json. Container is disconnected before a local-only
prerequisite image is saved, then removed. No image is published. Native probes
use fresh no-network/no-mount containers from that local image. Reproduce from
works/: `uv run --locked python ../probes/TASK-011/provision-arm64.py`, followed by
`uv run --locked python ../probes/TASK-011/run-native-probe.py SCRIPT NEW_DIRECTORY`.
Use new evidence directory names; preserve earlier attempts.

`native-initial` passed exact --version but FAILED the exec syscall audit:
blocked DNS attempts for chatgpt.com, api.github.com and ab.chatgpt.com. All were
ENETUNREACH; no exception/allowlist is applied. This is failed offline evidence.
The container was removed. Source config schema from the exact pinned commit is
verified by Git blob and SHA-256 in codex-0.165.0-config-source.json.

`native-offline` uses supported explicit check_for_update_on_startup=false,
analytics.enabled=false, feedback.enabled=false, OTEL exporters=none, and feature
remote_models/plugins/remote_plugin/recommended_plugins=false in the private home.
It passes the positive grandchild audit, real external denials, exact version,
actual exec with one fixed loopback Responses reply, no provider rejections and
no non-loopback attempted connection in the actual audited process tree. Native
rollout is preserved from this synthetic-only session. No user configuration,
authentication or session is read. This proves only pinned arm64 exec behavior;
TUI lifecycle/delivery/import/resume remain required, and adapter is unsupported.

## Native import and TUI checkpoints

`native-import` uses the exact retained MIT upstream serializer in the private
container to generate a new legacy session, then actual Codex0.165 exec resume.
Provider input contains two copies each of the repeated user/assistant messages;
the same native ID receives the new completed fixed turn and transcript append
preserves the original prefix. All real connections pass unchanged syscall audit.
No existing native session is overwritten. This establishes the legacy writer
candidate's compatibility, not acceptance of a future product converter.

`native-tui-initial` reaches the fixed reply but fails the audit because the TUI
unconditionally requests raw.githubusercontent.com announcement_tip.toml.
Exact pinned lib.rs/tooltips.rs confirm the call without a local disable at that
call site. Subsequent TUI probes use the supported HTTPS_PROXY/NO_PROXY route
verified in pinned http-client/outbound_proxy.rs: a private loopback fixture
returns503 for every CONNECT without DNS, socket forwarding or tunnel creation.
The direct loopback model endpoint bypasses that rejecting proxy. This is test
configuration only, never product/user configuration. The announcement is NOT
disabled; attempted destination/rejection are recorded honestly. Real network
namespace denial and positive child tracing remain mandatory and unchanged.
Manager explicitly accepted this fixture route with these constraints.

`native-tui-offline` and `native-tui-complete` pass connection auditing and provider
response, but fail controller assertions (first waited for idle instead of done;
next wrote /quit and Enter in one burst, which the TUI treated as pasted text).
They are preserved failed probes. The final `native-tui-quit` separates typing
from Enter, observes completed response and native exit0, and passes actual audit.
TUI makes a second local Responses call for its generated title; this is explicit
fixed provider traffic, not paid inference. Both requests are saved and checked.
Every probe's container is removed, including failed controller attempts.

`native-tui-queue` attempts the shared-daemon path, but Codex exits1 before model
requests because `ps` is absent from the minimal image. The explicit stop returns
notRunning. No queue acceptance or wake is claimed. Requested procps as an OS test
prerequisite; no client/runtime Python dependency change. Native lifecycle/queue
and product implementation remain incomplete.

## Daemon, metadata API and consented hooks

Manager approved procps only as an OS test prerequisite. Its version, ps hash,
parent/final image digests are procps-arm64-image.json; fresh synthetic denial/
positive grandchild/audit preflight passes on that exact image. An initial Docker
FROM sha256-only spelling was resolved as a registry repository and failed before
build; attempt1 Dockerfile/log are preserved. Final build uses a local-only tag
of the verified parent image, no publication or native version changes.

`native-tui-queue2` sees queue acceptance, a second response, native quit0 and
native daemon stop, but the full audited command times out because Codex leaves
its detached pid-update-loop helper running. Overall result is failed, not a pass.
`native-tui-queue3` adds owned cleanup: exact private executable path/hash checked,
PID/start identity recorded, pidfd signals only the pinned private native process;
trace now exits normally. Real queue message reaches provider and two canonical
turns complete without terminal input between queue and processing. All actual
connections audit as loopback; daemon stop and updater termination/container
removal are recorded. TUI reports four local requests (two generated title calls).
No paid inference. Historical `native_clients_executed: 2` in TUI reports counts
only top-level audited invocations, not detached native child count; newer probes
rename this to `audited_root_invocations`. All children are traced with -f.

`native-import-media` fails an assertion after a successful native turn; its
initial PNG fixture was unsuitable and request capture occurred after assertion.
`native-import-media2` fails at Python parse time due to a generator string
replacement (no native execution). Both attempts remain. `native-import-media3`
uses a valid stdlib-generated PNG, captures requests before assertions, and proves
actual native resumed provider context includes the image plus linked tool call
and result, repeated messages and a new same-ID completed turn. Audit passes.

`native-api` fails initialize: the native app-server proxy passes raw transport,
not newline-delimited JSON RPC. `native-api2` uses the pinned /rpc WebSocket-over-
Unix-socket contract with ordinary RFC6455 fixture framing and passes read-only
initialize/thread/read/loaded/list. Actual SO_PEERCRED gives daemon PID/uid/gid.
Thread metadata proves exact ID/cwd/idle/canAcceptDirectInput=true and no parent;
root source is vscode despite real TUI, so cli-only source filtering is invalid.
An extra ephemeral loaded thread exists for generated titles; do not register it.

`native-hooks` fails controller cleanup/consent sequencing (initial arrow input
was discarded by native startup screen transition, later Enter opened browser).
`native-hooks2` explicitly selects option2 after screen input is ready, then Enter:
normal native trust UI for the two fresh private recorder hooks, no bypass flag
or direct trust-state injection. SessionStart and SessionEnd both execute and
captured stdin/ancestry is preserved. End was collected after daemon stop; this first two-hook probe did not
isolate its exact dispatch point. A separate phased probe is needed. The hook parent is daemon, CODEX_THREAD_ID is absent in hook env.
The real stdin supplies session_id/cwd/transcript_path and Start source=startup.
Native ownership across same-ID backend reload/view attachment still needs proof;
no generated product lifecycle helper or capability is implemented yet.

## Product codec checkpoint and phased identity

Product codec daa073d has33 focused passes and917 portable passes (no skips,
one native deselection), actual branch88.1653%, Ruff passes. Original focused
command passed20 tests but failed the global coverage floor because it selected
only one test module; preserved as failed command, then focused --no-cov and full
unchanged coverage gate pass. Native-shaped derived fixtures have explicit source
hashes/transformation manifest; historical v1 fixtures remain unchanged. Adapter
capabilities remain empty and task is not submitted.

`native-product-codec` first fails before any client because the minimal image
lacks declared Python dependency namer. `python-dependencies.Dockerfile` installs
only existing locked project/dev packages, no dependency changes, in connected
setup without native client execution. A fresh venv-interpreter synthetic
preflight passes. `native-product-codec2` overlays the exact daa073d codec file
(hash in report/script) on recorded68b4757 base source, uses the installed locked
Python environment, then actual0.165 resume. It proves repeated text, linked
tools/results, combined text+valid image, same-ID append and two-event incremental
readback. Omitting model_provider in fresh native metadata uses the target's
fixture provider without copying/overriding runtime configuration; all actual
sockets stay audited loopback. This is module-level native proof, not installed
adapter acceptance or an assertion that the whole image source is daa073d.

`native-product-compaction` adds the exact upstream-compatible plain compacted
message envelope to that projection and actual native resume loads its summary
while retaining both prior repeated user records. Incremental append and audit
pass. This supports a compatible legacy summary codec; replacement-history and
unproved paginated compaction continuity remain fail closed.

`native-resume-views` fails its second-view controller timeout (idle TUI produced
no subsequent frame to trigger delayed quit); first native view exits0. Corrected
`native-resume-views2` completes two ordinary TUI exits with same-ID resume. Root
is idle/loaded before and after, same daemon SO_PEERCRED PID60, different view
PIDs43/154. After first exit only Start(startup) is logged. After resume/second
exit Start,End are logged; after explicit daemon stop Start,End,End are logged,
all same root ID/cwd/transcript and daemon process creation. There is no second
Start. Thus the earlier inference that End exclusively occurs at daemon stop was
incorrect; the phased result supersedes it. Neither callback count nor daemon
PID+session ID alone establishes a per-view generation. No product lifecycle
helper uses these ambiguous callbacks.

Pinned Hook wire fields have no explicit runtime generation; current ThreadExtra
is empty and thread attachments persist content references, not runtime leases.
This does not assert universal absence of another native interface. Further
true backend unload/reload/restart proof is needed. Common registration currently
rejects a changed runtime_id while prior owner process is alive (session.py
395-407), so daemon-owned in-process generation rotation also requires manager
interface review; this adapter task cannot change common services. Lifecycle is
an explicit unresolved blocker, not a requirement waiver. Continue independent
codec/read-write work and native negative probes; no native lifecycle support claim.


## Guarded history storage checkpoint, 2026-11-28

Product86bf6f1 adds private storage.py and expands the codec; adapter.py remains
an unsupported scaffold with empty capabilities. No task completion or installed
adapter acceptance is claimed. Native home/index lookup is exact and read-only;
unknown UUID/path cannot become MissingHistory without fresh native-index or own
publication attestation. Fresh private0600 rollout/sidecar files publish without
replacement and are read back before verified return. Sidecars bind canonical
projection and the complete physical native prefix. Prefix mutation, symlink,
nonregular/FIFO, outside-history/auth path, index contradiction, duplicate JSON,
invalid budget and UUID collision fail closed. Existing native files/DB are never
written. Scoped source tool-ID collisions get deterministic linked renaming and
an explicit loss counter. Compatible plain legacy compaction is supported;
replacement/paginated compaction continuity is still refused.

66 focused tests pass (storage-focused6.log); final portable suite950 passes,
zero skips/one native deselection, actual branch87.76315789473684%; full Ruff and
format checks pass (storage-final-*). Earlier failed selected-coverage commands
and intermediate focused fixture failures remain. storage-build.log and
storage-distribution.log record built wheel/sdist and29 installed checks passing.
This is not final full-task cross-version verification. storage-linux2 additionally
passes950 portable tests on actual Linux arm64/Python3.12.12 (branch87.6973684211%),
no mounts/network/native invocations; removed. First storage-linux failed runtime
selection before tests in its fresh HOME, retained with original script; selecting
the existing image interpreter and uv --no-sync explicitly passes without network.

native-product-storage3 passes actual pinned0.165 cold resume after exact final
history.py/storage.py overlays, their hashes match86bf6f1. It proves repeated
messages, valid image, two source-scoped colliding tool pairs with distinct linked
native IDs, projection/readback, native index lookup and incremental two-message
append. Four-runtime/adapter acceptance is not implied. Driver retains original
68b4757 image base plus exact changed-module hashes; container removal confirmed.

native-product-storage first failed its oracle after native exit0: the oracle
incorrectly expected pre-compaction assistant/tools/images to remain provider
context. Native plain compaction preserves the physical transcript but resets
that prior context (older user text plus summary remain). storage2/3 put summary
before all newly imported context and verify that complete later context. Do not
claim lossless model-context preservation across compaction. Original failure,
requests and codec compaction probe remain available.

## Backend generation controls and writer-witness candidate

native-unload/ native-unload-turn archive then unarchive through actual native
API, verify unloaded/notLoaded state, then resume the same native ID. The first
replay-only resume has no second Start; a new completed turn triggers Start
(source=resume). native-view-turn gets that same Start sequence while continuously
loaded. Start is lazy; hook counts alone cannot prove a backend generation.
native-restart changes actual daemon peer after stop/resume/new turn. All use
fresh private homes, strict positive child tracing/external denial and local
fixed provider only; controllers stop daemon, terminate only exact owned updater
by pidfd and remove containers. Historical failed controller/API attempts remain.

Pinned writer_lock.rs uses .coordination.lock to serialize UUID.lock acquisition
and removal. Native owns an empty per-thread file with an exclusive FLOCK. Guard
Drop closes and removes it under coordination. native-writer-witness pins this
empty inode via an explicit private hardlink without native content/config writes:
same daemonPID62 owns inode577433 before actual unload, then old witness becomes
unlocked, resumed writer owns inode577473. Keeping the old witness prevents inode
recycling. native-writer-hook-order observes native SessionStart and End each
while the expected writer object is held by its exact daemon parent; boot and
process birth are recorded. This is a candidate, not public lifecycle authority.

writer-proof-helper.py is Linux-only experimental evidence. Explicit capture
publishes a private hardlink; inspect opens files read-only, takes only a temporary
advisory coordinator lock, validates pinned object/coordinator and exact native
PID/boot/birth/executable plus both global kernel lock row and matching peer FD.
Unknown evidence returns unknown. native-writer-proof2 conservatively failed
revocation because separate recorder hooks had additional witness links; it did
not report false revocation. native-writer-proof3 uses read-only recorders and one
controller witness: current -> revoked -> distinct current passes, as do eight
wrong/foreign/tampered evidence refusals. Symlinks and substituted empty witnesses
are rejected. No native lock is unlinked/replaced or has its bytes modified by
these fixtures. native-writer-proof/README.md records a prior generation syntax
failure and missing-script driver failure, both before any native execution.

Source proof: codex-0.165.0-writer-lock-source.json and shutdown-order-source2.json
verify official exact360319d8 Git blobs/SHA256. session/handlers.rs awaits End
before live_thread.shutdown; command_runner.rs puts the native hook in a new
session, kills its process group on timeout/error, and caps End to3s. The group
kill is best-effort; successful hooks can intentionally leave descendants, so a
managed helper must never detach. A delayed helper capturing current inode alone
is not accepted authority. Continuous-view and timeout controls are in progress;
immutable old binding, refusal on ambiguity and neutral shared-contract review
are still required. Unexpected native drop/acquire failures can leave a reused
path/object, so simple inode equality is not asserted as universally monotonic
writer-acquisition identity. Linux proof does not establish macOS support.


native-writer-continuous failed its assumed same-inode oracle: ordinary native
quit/resume/new-turn replaces the writer even without explicit archive. Native
loaded/list snapshots do not establish a continuously surviving backend. Both
old/new objects and callbacks are retained. native-writer-stability first proves
five current read-only checks and unchanged native lock namespace during a single
idle view, then fails terminal quit due stale controller clock after those checks
(rapid Enter becomes pasted input). native-writer-stability2 corrects quit timing,
passes both views and proves stable one-view idle object, then revoked old object
and distinct resumed writer. All containers removed; no fault/source behavior
is inferred from a controller failure.

native-writer-end-timeout records actual End entry against old parent-held writer,
sleeps4s despite native3s cap, and both after-delay markers stay absent after full
child trace completion. Native then revokes old writer and a new same-ID writer
completes a turn. This supports timeout cleanup for this exact Linux/client route;
it does not replace integrated immutable-binding/delayed-worker cleanup tests.
[Qualified neutral-contract candidate](lease-contract-candidate.md) records a
concrete proposed generic interface and unresolved proof gaps for manager review.
No common interface or old-alive-owner rejection was changed. Source cleanup
failure could permit inode reacquisition; requested manager direction for an
explicit fresh-private-directory permission fault probe without changing native
lock/transcript bytes or replacing/unlinking native lock paths.


## Authorized native directory-mode fault: candidate falsified

Manager67531b8 authorizes this one bounded fresh-private fault. Actual experiment
native-writer-directory-fault completes with unchanged strict audit, no external
network, native file content/path replacement or paid inference. Controller/native
UID0 have only SYS_PTRACE, no DAC override; owned canary unlink errno13 and native
TID66 exact root-lock unlinkat EACCES prove the mode0500 fault is effective. True
native unload leaves old inode603160 unlocked at its original path; ordinary
same-ID/same-daemon resume reacquires that SAME pinned inode and old helper returns
current again. Thus inode witness is NOT a valid runtime-generation authority.
This successful investigation is a counterexample, not a lifecycle acceptance.
[Detailed evidence/reproduction](writer-directory-fault-findings.md) records exact
identities, modes, syscall proof, limitations and complete cleanup. Original mode
0777 restored in finally, daemon stopped, only exact private updater terminated,
container removed. Candidate document now records its falsification. No product
or common guard change; TASK-011 remains incomplete. Proceed to separately assigned
TASK-012 only after committing/notifying this immutable clean boundary; TASK-021
independently assesses evidence. TASK-006/018 stay open and LICENSE unchanged.
