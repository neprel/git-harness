# TASK-013 OpenCode findings

Started by developer/1 after final Claude checkpoint8395c5c and manager assignment.
Read current SPEC/TASK/FEATURE003/005/006/009 and TASK-001 source/protocol evidence.
All declared task dependencies are accepted. Keep pinned @opencode/cli2.0.23
separate from legacy opencode-ai and observed newer installed2.2.7. Existing
LinuxARM lock artifact is present, but current provisioning rejects this client
on ARM; no native execution or product change yet. Need official artifact/SRI
and plugin/API/source evidence before any native run or support claim.
Use official export/import, never native database writes. No public capability
or common-contract change, inference, user-state access or extra agents.
TASK-006/011/012/018 remain incomplete, owner LICENSE preserved.

## Initial source/artifact verification

Official npm metadata matches unchanged lock f89f1483... for root, LinuxARM and
Linuxx64 v2.0.23 records, URLs and SHA512. Actual ARM tarball SRI verified without
extraction/execution: `package/bin/opencode`, ELF64 little-endian machine183,
SHA256371820cf2721c90459f9a7c36a3d64ede2250d94af4d1bed3cad37849e200671.
Temporary archive removed; reproducible inspection script/manifest retained.
Reviewed session-migrate source fefb719... files hash-match TASK-001 manifest,
including MIT license and v2 converter; source copies retained under upstream/.

Official release v2.0.23 links commit0fd7e2829449b052abf0078666669302923d77af.
Current public docs are reference only; source/tag/native behavior must establish
exact-pin plugin/API compatibility. No installed newer2.2.7 or legacy schema use.
Before native execution request narrow LinuxARM provisioning selector for locked
@opencode/cli-linux-arm64/bin/opencode, no pin/Node/other-client/lock change.
Positive descendant syscall audit/external denial remains mandatory.

## First native run and trace payload counterexample

Provision product23e4660 passes38 focused/1082 portable tests. Actual ARM image
51c96e... has verified native hash/ELF and unchanged lock; setup executes no
client. No-client mandatory audit/IPv4/IPv6/DNS denial preflight passes.
`native-initial`: exact version and five help commands pass, but fixed run FAILS
strict audit on external DNS. Two local provider requests/no rejections do NOT
make an acceptance pass. Audit raises before stdout/stderr return, so those
particular run streams were not saved. Container removed.

Bun HTTP writes use sendto, whose ordinary strace buffers contained private
standalone Basic auth. Before committing, quoted sendto payloads were removed
from the saved failed trace; original SHA/transform recorded in trace-redaction.json.
Address metadata and failure remain unchanged; no credentials retained/committed.
No further native run until payload suppression is proved without suppressing
sockaddrs. Synthetic-only `audit-payload-control` failed because its prepended-s0 was
overridden by the foundation -s256; it does NOT establish -s0 semantics. No native invocation, no credentials in that synthetic
control; failed trace/result/removal retained. Next investigate bounded strings
plus streaming payload sanitizer that preserves socket address fields, with
positive/negative full-family syscall controls and fail-closed parsing.

Corrected effective-s0 control2 suppresses payload strings but abbreviates
sendmsg iov/sendmmsg array metadata; its limited pass is insufficient for native
reuse. Expanded control3 verifies additional IPv6 negatives, then fails its own
variable-shadowed source construction before external-sendmmsg/DNS checks.
Both are preserved as partial/invalid-oracle evidence. Control4 tests -v -s0
together, asserting full array/address/length metadata plus empty quoted buffers,
with all negative cases. No further native client was executed.

## Concrete zero-payload trace option proof (no sanitizer)

`audit-payload-control4` passes effective `-v -s 0`: complete message arrays and
zero quoted buffer bytes. Control5 adds connected/unconnected IPv4/IPv6 sendmsg/
sendmmsg, actual IPv6 sendmmsg external attempt, and checks EVERY non-address
quoted token is empty (first-byte leakage also fails). Control6 repeats complete
checks and records21 actual final-option argv prefixes plus exact straceSHA
0e69fa123b3d9732645ce1ac8c89819d100f83cdc9e52a80565d9ad8e7d8cf28.
Every effective invocation has -v and final-s0; neither option is shadowed.

Actual positive grandchild, loopback IPv4/IPv6 and full sockaddr/port/fd/length/
errno/PID evidence pass. Deliberate external connect/sendto/sendmsg/sendmmsg
both families and actual DNS are rejected. Missing, empty and malformed traces
refuse. Native client invocations remain zero in all six control attempts; all
containers removed. No sanitizer/parser, raw-network mode or allowlist change.
The first three limited/invalid attempts stay explicit; no unsupported universal
strace-platform claim. Current native image supports this exact simple option
route. Generic foundation adoption/native resumption awaits manager review of
this immutable proof.

Content-free pending-artifact credential scan passes; script/report retained.
Initial failed native trace has only payload redaction, with original SHA and
unchanged external-attempt status. No raw credential-bearing copy is retained.
Official strace.io manpage was inaccessible through web tool; no documentation
claim relies on that failed fetch. The effective-option native-tool controls
above provide the observed semantics.

## Approved generic foundation adoption

Manager approved only effective-v/-s0 with option/first-byte and later-external
batch regressions; no sanitizer, runtime/common guard or allowlist change.
Control7 verifies mixed sendmmsg first-loopback/later-external for IPv4/IPv6,
including actual partial return1; both later destinations remain decoded and
rejected.25 actual effective invocations are recorded.
`audit-foundation-options` overlays EXACT new test-foundation module SHA256
60a77e203763d8c0f146de6e15a6455f2d2f5c72d1ae30e20bd3691a28b22950
and uses a transparent trace-option recorder with NO option override. All
controls pass on this exact implementation; every actual argv contains exactly
one-v and one-s0. Synthetic-only, no native client, private container removed.
Product35c8e36 passes40 focused/1084 portable tests and Ruff/format. Native
resumption can now use verified no-payload foundation, same audit rules.
Manager receives independent TASK-018 infrastructure snapshot.

Source-qualified fixture-only offline setting for next native attempt:
ServerProcess at native release0fd7e282... explicitly maps
OPENCODE_DISABLE_MODELS_FETCH to ModelsDev.fetch=false. A fresh test profile will
set it without modifying the binary/catalog or impersonating remote responses.
Earlier external-DNS failed run remains failed. Next script native-initial2.py
embeds exact foundation source and requires actual provider-port trace plus
provider evidence; it is not yet executed at this checkpoint.

`native-initial2` PASSES on exact zero-payload foundation60a77e... plus verified
fixture-only OPENCODE_DISABLE_MODELS_FETCH=1. Exact2.0.23 version/five help
commands pass; standalone run exits0 with fixed response, two provider requests
(title/main, not two turns), zero rejections. Actual provider-port loopback trace
is asserted; full child audit/external denial passes and container is removed.
This is only fresh isolated non-TUI fixed-turn evidence. Earlier failed DNS
probe remains failed; no plugin/lifecycle/queue/history/API safety acceptance.

## First local TUI recorder

A local generator broad replacement initially touched its embedded controller;
AST validation refused before container/native execution (setup-failure record).
Corrected recorder uses ONLY public Plugin.define, Solid route reactivity,
server.info and session.execution.succeeded. Actual2.0.23 auto-discovers project
.opencode/plugins/git-harness/tui.ts without global cli.json or injected trust.
It records setup/home->session/success/cleanup-begin/cleanup-end, exact launch
cwd and TUI PID125/birth, distinct backend PID132/version/loopbackURL.
OPENCODE_SESSION_ID is absent in this observation, so no manual discovery claim.
Setup nonce equals cleanup closure nonce, but no runtime authority is claimed.

`native-tui-recorder2` completes native fixed turn and normal /exit0 without
forced kill, BUT FAILS external-DNS audit; keep overall failed status. Two title/
main provider requests/no rejects, no support acceptance; container removed.
Exact release updater.ts456 independently supports
OPENCODE_DISABLE_AUTOUPDATE=1 to skip update checks. Next fresh fixture uses this
source-verified flag with prior model-fetch disable, unchanged denial/audit.
No external proxy/allowlist, auth/trust bypass or binary changes.

Independent reviewer accepted interim audit-option snapshot e3a6304 with no
correction: exact module35c8e36,40focused and actual25call replay. FullTASK-018
remains open and no native/support acceptance is implied.

## Passing local lifecycle, persistent backend and queued API

`native-tui-recorder-offline` passes with both source-verified test-only fetch
controls. Actual local plugin setup, home->native-session route, completed fixed
turn and cleanup-begin/end occur; /exit0, no forced kill, no external attempts,
provider-port trace+2 title/main calls, clean removal.

`native-server-views` passes: explicitly started own serve--stdio backend PID125/
OSbirth20724144, valid own dummy auth and wrong-auth401. No-service HTTP request
fails without a native command; read-only info/session calls do not add provider
requests. First TUI PID134/setup nonce44a65347... exits/cleans normally while
backend+session stay alive. Second same-ID replay TUI PID154/noncebd42673f...
loads prior reply with zero new model calls, captures its own cleanup nonce.
Backend stays alive through both exits; stdin EOF stops it0 without force.
These are view/backend distinctions, NOT activation-generation authority.

`native-busy-queue` passes exact public2.0.23 API contract: holds tools-bearing
main model request; active-session API reports running. POST documented prompt
endpoint with delivery=queue returns matching session/admissionID in5.25ms.
Provider count2->2 before release; after release the queued follow-up completes.
Official public export contains two user/assistant pairs plus native idle record
(5 native records, not5 conversation events). Replay-only second TUI adds no
model calls. Same backend/birth survives views; clean EOF0, strict audit and
container removal. No headless sender, guessed socket/body/path or autostart
probe. No runtime/common guard/public adapter or capability changes.

`native-phases` first attempt FAILS overall: normal A->home(/new)->B occurs
under one TUI PID/birth with distinct recorder activation UUIDs, but public test
return command is absent from native slash completion. Controller times out and
kills native TUI; no A->B->A/delayed callback proof, no lifecycle acceptance.
Four fixed title/main requests/no rejects, strict audit still passes; container
removed. Inspect exact keymap implementation before correcting the test command.
No authority/lease files, registration/stop calls or common edits are implemented.

## Official transfer and extension closure ABA observation

`native-transfer` passes official public export/import (no database access). It
clones only actual settled synthetic text/idle messages, freshens session and
message IDs using schema-verified prefixes, imports at explicit own location,
and verifies exact message readback. Duplicate import returns409 with unchanged
source/destination messages. Import/export make no model request (source report's
numeric no_model_calls_for_import_export=3 is the unchanged BASELINE counter,
not3 calls). A real TUI resumes imported ID, continues with source+queued+new
text verified in actual provider context, retains5-message prefix and appends3
native records (new user/assistant/idle). Native exit/backendEOF0, strict audit
and removal pass. This is native transfer protocol proof, not canonical codec.

`native-phases2` also fails custom slash return exposure despite palette flag,
forces cleanup and has no ABA claim. Pinned native setup-keymap fixture uses a
global layer/binding; the optional test command path is not product behavior.
Corrected `native-phases3` uses documented public router.navigate triggered by
actual second-session success, plus native /new and normal /exit. It PASSES
one TUI OS process/birth A->home->B->A,3 unique extension-owned activation UUIDs.
The genuine old route handler freezes its old value before waiting; after A
reenters, released old callback carries oldA token0ba532c4... while current A
has token0b06362b... (same native SID). OldB token is also separate. Normal
cleanup/exit0,4 fixed title/main calls, strict audit/removal pass.

This demonstrates a trusted extension closure seam unavailable to the prior
CLI hook recorders. It does NOT establish a durable lease, authenticated external
attestation, hot-reload continuity, parent-death handling, callback cancellation,
concurrent-view exclusion or a safe common contract. Test code writes only
observations: no lease/owner publication, register/stop calls or common edits.
Manager coordinates any next concrete design/investigation and owner decision.
Private codec/history work can proceed independently inside OpenCode package.

## Private pinned transfer codec, developer/1, 2026-11-28

`works/src/git_harness/harnesses/opencode/history.py` is a private, pure codec.
It adapts the verified MIT session-migrate OpenCode formats at fefb7190, preserves
the notice, accepts only peer version2.0.23 and public transfer envelopes with
matching native ID/location. It never reads/writes the native database, starts a
service, sends a request or changes configuration. Native-ID acceptance is a
conservative generated alphanumeric subset of the native prefix schema; forks,
reverts, subagents, legacy data and unknown record shapes refuse.

The cursor hashes canonical complete native message records, not export-file
bytes. Title/root metadata and JSON whitespace do not affect it. Stable completed
prefixes preserve repeated text and source positions; mutable assistants/tools
and running compaction/shell records hold the remaining tail. Prefix edits,
rollback and cursor tampering conflict. Inline tool identities are qualified by
source SID/message/block/native call ID; new projections qualify colliding
source-scoped calls and keep completed result linkage, with explicit losses for
renames, inline reordering, normalization and omissions. Images use inline
base64; origin URIs are never fetched. Reasoning/provider/runtime context is not
portable. Compaction preserves summary and later events, not old model context.

`native-codec` and `native-codec2` are FAILED checks: rich import/resume passed,
but the equality assertion detected native stripping of compaction
`time.completed`. Actual2.0.23 compaction schema has only base `time.created`.
The serializer was corrected. `native-codec3` PASSES both cases, then expanded
`native-codec4` PASSES repeated text, two colliding source-scoped tool pairs and
three images in actual provider context. Both cases officially import fresh IDs,
read messages back exactly, reject duplicate409 without model calls, resume a
real TUI normally, retain the imported native prefix, and produce only the new
user/assistant events on incremental decode. The historical model placeholder
does not override current fixture/test model choice. Summary provider context
contains the checkpoint and later turns while omitting old pre-summary content.

Final tested codec SHA256 is
`ba51c2874654fd293f939e0dc84ff0564f566b7a2fd791fe509b11079865e3df`.
Native image remains base23e4660/image51c96e; the exact codec plus reviewed
foundation60a77e are explicit script overlays, not a new whole-image revision.
Each audited root has actual external-family/DNS denials and a positive traced
grandchild precheck; native provider-port socket traffic and fixed provider
requests both pass, with no payload capture, rejects or forced exit. All four
probe containers are removed. `native-codec*-exact.py` are byte-exact scripts;
`retain-codec-scripts.py` verifies every driver-recorded SHA, including failures.
The inherited report scope string describes earlier version/help probes only;
case-specific reports and assertions define these additional codec checks.

`sanitize-codec-fixtures.py` copies actual before/after public exports, changing
only generated root location/project metadata. Manifest records original and
sanitized hashes; native message bytes/values remain unchanged. Portable tests
consume these actual exports alongside malformed/pending/cursor/tool/image cases.
Reproduce native check from works/ with
`uv run --locked python ../probes/TASK-013/run-native-probe.py native-codec4-exact.py UNIQUE_DEST --python /workspace/works/.venv/bin/python`.
This verifies a component, not lifecycle authority, safe API storage/probing,
public adapter capability or full TASK-013 acceptance. Existing guards remain.

### Final codec error boundary and checkpoint

Product07ead1f passed1138 macOS/Linux portable checks, actual branch86.075%/
86.373%, lint/format, build and29 installed distribution checks. Final inspection
found nested array/object tag fields could raise TypeError; hardening6e592f0
uses equality membership without hashing untrusted JSON tags and adds six
confirmed malformed-input regressions. It passes1144 tests on macOS3.12.13 and
Linux3.12.12/aarch64, zero skips/one native deselection, actual branch86.1744%/
86.4718%, Ruff/format, build and29 installed checks. No new dependency or public
adapter/common change. Root owner LICENSE remains untouched.

Final module SHA256 is
`a2c581e238baf093f7fb7c36b9f92d9f486b2255a0a3f96529c21dd51c59ca89`.
Exact script `native-codec5-exact.py` replays both expanded native cases with this
module and PASSES all earlier rich/summary/context/prefix/409/normal-exit/audit
assertions. Both native TUI exits and backend EOF are0, no forced termination;
container removed. Fixtures remain explicitly sourced from prior successful
native-codec4/moduleba51c2, not relabeled as the hardening run. Final Linux
verification archives exact committed6e592f0; native image base stays23e4660 with
explicit overlays. Earlier failed probes and their exact hashes remain retained.

## Recorder-only exact witness and nested discovery, developer/1, 2026-11-28

`native-readonly-proof` PASSES12 direct HTTP observations of the trusted private
TUI recorder's exact expected `{view,token,sessionID}`. The endpoint returns only
`{state: current|revoked|unknown}` and never enumerates a current token. Actual
native A->home->B->A revokes old A/B; the genuine old callback freezes its witness
before waiting, then receives revoked after A2 and cannot select A2's test label.
The test label is NOT a registration; no product register/stop/owner changes occur.
Missing/foreign/mixed witnesses return unknown. A real native source-watched
plugin hot reload keeps the TUI PID but creates a new setup/activation nonce;
new witness is current, old endpoint is unknown and old view cannot query the new
endpoint. Normal exit also makes the endpoint unknown. It does not supply durable
revocation proof when the endpoint is gone.

`native-concurrent-view-proof` PASSES14 direct checks with one explicitly started
native backend and three later same-ID replay views. Two simultaneous native
TUIs each return current for their own distinct witness; foreign/mixed witnesses
return unknown. A queued follow-up reaches an actual held fixed-provider request.
The controller deliberately SIGKILLs only its own first view (expected exit-9),
then verifies its endpoint unknown, the second view current, the SAME backend
PID/birth still alive and public native active-session state still running.
After release, a third view is current and cannot use the dead view's witness;
normal peer exit does not revoke it. All views end, backend/session still alive,
provider counter2->3->3, then backend stdin EOF exits0. No unexpected forced
cleanup, no extra model call for replay/proof, strict full no-payload audit and
owned-container removal pass. A view token is demonstrably NOT an exclusive
logical backend-session/writer lease. Preserve existing backend busy/liveness
guards even for a revoked/dead view.

These are recorder-only probes, NOT an authority implementation or neutral
contract proposal. Callback origin is bounded only to this trusted installed
extension's frozen in-process handler. The fixture HTTP endpoint is unsigned and
unauthenticated: UUID comparison alone does not authenticate a response from a
replacement listener. That is a source-level unresolved origin risk, not an
executed spoof experiment or a verified mitigation. No arbitrary caller's claimed
nonce/label is product authority. OS/socket or cryptographic response binding,
secure handoff to helpers, durable hot-reload/unknown-owner handling, timeouts,
platform behavior (Linux ARM only here) and full logical-writer exclusion remain
unproved. Do not convert unavailable/unknown to revoked/dead, read current owner
as old callback authority, or force frontend identity onto backend lifetime.

`native-nested-discovery` is retained FAILED because the single-view recorder
oracle accumulated prior-view rows and asserted exactly one setup on the second
run. Both native exits/provider turns occurred, but this is no passing check.
Its byte-exact failed script is preserved. `native-nested-discovery2` corrects
PTY records to the actual child PID and PASSES launches from both
`repo/agents/role/1` and `/2`, with one root `.git` and root-only
`.opencode/plugins/git-harness/tui.ts`. Each plugin setup/route/cleanup reports
its own nested launch directory and native location, never the config root; no
local plugin copies/links or global plugin config were created. Both native
exits0/no force, fixed provider4calls/no rejects, distinct audited child traces,
strict denials/positive prechecks and container removal pass. Ordinary root
launch is covered by earlier recorder probes. No automatic target registration
is implemented or accepted by this discovery evidence.

## Private public-API protocol boundary, developer/1, 2026-11-28

`works/src/git_harness/harnesses/opencode/api.py` is private protocol code;
public adapter/capabilities remain unsupported/empty. Only an explicit literal
loopback HTTP origin and positive caller-supplied expected PID are accepted.
Credentials are explicit constructor inputs with no native credential/config
reads, URL userinfo, credential repr or response-body diagnostics. Direct
HTTPConnection avoids proxy environment, redirects, cookies, command invocation,
service discovery and retries. Requests/responses have a private32MiB bound.
Each operation shares one caller budget; a timer shuts down its exact owned
socket at the deadline, including slow-drip headers/body. Timers are cancelled
and joined before connection close; no socket/background timer is retained.

Version2.0.23/PID/session-location checks surround pinned activity/export/queue/
import operations. They are consistency checks, NOT OS/socket authentication or
lifecycle/writer authority. Native activity remains separate from view nonces.
A queue attempt uses exactly one POST with `{text,delivery:"queue"}` and accepts
only a matching user/SID/message-ID/time/text/delivery acknowledgement. Any
unverified result, including later peer change or disconnected/ambiguous POST,
is uncertain; never retry or fall back. Official import checks settled input,
uses explicit location, exact prefix readback and existing-ID409 refusal. A
failure after attempting import can leave an orphan; there is no deletion,
replacement/retry, projection sidecar, missing-history attestation or full
storage implementation. Caller must establish trustworthy native peer/owner
provenance independently; this module cannot turn supplied PID/HTTP JSON into it.

Product `b791be6` has module SHA256
`0f08e8e0fe2a8007bc4659250c8bb3e568a743b58910ca0ab25a2a92253db33e`.
It passes72 focused API tests,1216 full portable tests on macOS3.12.13 (zero
skips/one native deselection), actual branch86.3020%, Ruff/format/build and29
installed distribution checks. Built wheel's API module bytes match source.
Tests include invalid/nonlocal endpoints, private credentials, native peer and
location mismatch, busy/idle, queued matching versus malformed acknowledgements,
HTTP errors/redirects, request/response bounds, actual disconnects, total deadline
under slow-drip header bytes, no subprocess launch on refused connection,
malformed/pending import, conflict/readback ambiguity and no retry.

`native-api` is FAILED: the PTY reported forced cleanup even though native exit
was0, a race after terminal EIO before waitpid reaping. The original attempted
kill flag is not hidden. Corrected controller grants only a bounded2s natural
reap grace before any forced kill. `native-api2` is FAILED due to missing uuid
import in the probe controller after actual queue/export checks; no transfer
claim. Both exact scripts and results are preserved.

`native-api3` PASSES exact-module proof. The client reports native busy while an
actual provider request is held, refuses wrong auth without admission, admits
queued follow-up in37ms with provider count2->2 until release, then verifies idle
and4 portable exported events/incremental no-op. Both source TUI views exit
normally. The same client officially imports10 rich events and7 summary events,
reads back native messages exactly, refuses duplicate409 without inference,
resumes each through real TUI and returns2 new user/assistant events. Provider
context assertions verify repeated text, colliding tool linkage,3 images and
compaction checkpoint behavior. Backend EOF exits0, then client API read refuses
connection as unknown without native command/autostart. No unexpected forced
kill, external attempt or provider reject; all owned containers removed.
`native-api3-exact.py` hashes to its driver record and embeds API0f08e8 plus
codeca2c581 and reviewed foundation60a77e over unchanged base23e4660/image51c96e.

Exact committed b791be6 Linux3.12.12/aarch64 check also PASSES1216 tests,
zero skips/one native deselection, actual branch86.5924% and lint. Portable,
installed-distribution and native checks have all ended. No developer-owned
container remains; owner root LICENSE is the only unrelated dirty file.
`api-verification.json` records this final component boundary; TASK-013 remains
assigned/incomplete. No safe public integration follows from these private
consistency/protocol observations without the unresolved authority decisions.

## Source-only next ownership bridge scope after TASK-023 submission

Manager permits planning only while original reviewer assesses TASK-023
a07b4e1/bb9ee93. Implementation/native runs/public integration still wait for
foundation acceptance and a concrete manager scope. Existing evidenceb433be6/
faf28c3 verifies kernel-peer exact-witness mechanics only.

Smallest next candidate is ONE private Core-library enrollment bridge in the
existing isolated pinned2.0.23/LinuxARM fixture. Keep production HARNESSES,
Adapter.capabilities, plugin.ts and common code unchanged. An isolated private
adapter/helper exercises the accepted Core library with real native-owned
state; it must not replace native state with the neutral test adapter. Reuse
peer-bound/peer-plugin.ts and peer_client.py mechanisms, exact binary371820cf...,
image51c96e/base23e4660 and reviewed audit foundation with qualified Core overlay.
No send, import, launch/config installation or backend activity authority follows.

Concrete interface map:
- Route closure captures fixed canonical target/launch, native SID, fresh token
  and stable setup/responder epoch before any delay. Helper independently maps
  actual kernel identity to Core ProcessIdentity.created_at, local_boot and
  namespace(); prior witness start ticks/ns readlink must not simply be copied
  into differently typed Core fields. Responder identity may hold an adapter-
  parsed opaque exact-witness record, keeping Unix endpoint out of new public
  descriptor fields. Keep it fixed across routes and reject changed setup/peer.
- authorize_activation must verify actual invocation origin and actual responder.
  Parent PID/executable, copied JSON, source-file hash or caller-supplied PID
  alone do not establish closure origin. Candidate: a fixed-code ephemeral
  child spawned by the trusted native closure, with private inherited request/
  reply channel and closure-owned per-child grant. Native enrollment runs only
  through that owned channel, never the generally reachable read-only witness
  listener. Actual process/birth/channel ownership, fresh challenge and exact
  target/key/child grant need independent proof. No bearer credential belongs
  in argv/env/intent or persistent invocation_id. Ordinary manual CLI and raw
  socket enrollment attempts must refuse even with copied identity fields.
- enroll_activation freezes exactly Core transaction/final agent_id/runtime_id/
  full key/responder once, handles exact duplicates and rejects rebinding. Native
  helper consumes the captured RegistrationReceipt/committed tuple, not today's
  descriptor. verify_activation is read-only exact EnrollmentRequest/current/
  revoked/unknown; it never enumerates another tuple. Route end captures the
  enrolled object before any deferred callback. Retired tokens never revive.
- Lost endpoint/state, reload, wrong peer/helper or exhausted state is unknown
  or refusal. Retain original responder/tombstones for the supported route scope;
  add finite state/helper/connection/frame caps and absolute per-exchange deadlines
  within Core's remaining budget. Existing probe's unbounded known map and lack
  of server absolute/connection bounds are not production-ready.

Source support and open gates:
Exact peer-plugin.ts:84 already spawns a real ephemeral Python helper and consumes
its owned stdout; this is not Core enrollment or client authentication. Exact
bun-types1.4.2 declarations support piped subprocess stdin/stdout (PipedSubprocess
8514; Subprocess7896), but the compiled native runtime's duplex origin channel
remains untested. No server-side AF_UNIX client-PID API was established by the
retained socket declarations. The owned-channel/grant candidate must therefore
be falsified on the actual binary before product adoption. Loaded plugin source/
installation and other-code-in-process trust boundaries still need explicit
review; kernel server PID alone cannot prove which closure invoked a helper.

installed_invocation() is a version/module-hash guard that dispatches CLI only;
it does not currently authenticate a harness-owned helper module or plugin
origin. First private fixture may call frozen Core library directly with exact
module-byte checks. Packaging/guarded lifecycle entrypoint selection is a later
concrete integration step, not permission for a native branch in common code.

First gate: real fixed-origin helper -> Core-generated label -> native exact
enrollment -> committed receipt and repeated-init same tuple, with no public
capability. Negative gate includes manually launched helper/same args, copied
invocation ID, forged pipe/parent, wrong peer/code and foreign/replayed binding.
If origin cannot be proved, record that blocker and stop before label publication.
After that gate only, manager can bound route-before-auth/between-auth-enroll/
prepublication races, lost helper reply/Core crash at intent/proof/descriptor
phases, old callback vs new label, concurrent views and old-worker barrier.
An authorized activation retiring before first enrollment needs a genuine exact
retired-binding acknowledgement/abort under the approved contract, or remains
blocked unknown; never fabricate revocation for an unenrolled tuple.

Quit helper completion before listener close is not established by the current
synchronous disposer. Initial scope should make no automatic quit cleanup claim;
explicit user stop/reconcile remains necessary until teardown ordering is proved.
Existing logical backend PID/session and writer/busy guards remain independent,
even when an interactive activation is positively retired. No native run, test,
product edit or new approval inference accompanies this source plan.


## Minimal real TUI/Core registration component, 2026-11-28

Scoped private bridge3ecf991 (initiale0130eb) passes actual pinned2.0.23/LinuxARM
Core enrollment, exact repeat receipt/label, native A→B revocation/new label and
captured old cleanup refusal. Zero inference/provider calls; native TUI0, backend
alive after view then server0, audit/denial and owned cleanup pass. Three earlier
failed runs retained; actual Bun socketpair observation corrected FIFO-only draft.
1441 macOS/Linux portable pass, branch85.6410/85.8242%, lint/build/29dist and
all packaged source bytes match the native-tested revision.
[Exact methods, failures, commands and limits](core-bridge/findings.md),
[verification](core-bridge/verification.json). Private component only: public
caps/config/registry/common source unchanged; TASK-013 remains incomplete with
external availability/delivery/history/lifecycle gates unclaimed. All own
checks/container ended; owner AGENTS/LICENSE edits preserved.


## Private external witness/check and worker gate, 2026-11-28

Product3ea7dcb extends reviewed572600a bridge with read-only exact enrollment/
challenge witness and independent captured-backend API activity. Actual pinned
Linux TUI verifies external common CLI-check path (private adapter selected in
controller), current B worker gate, stale A callback preserving B worker, own
witness loss→unknown/refused new worker/deferred existing worker, unchanged
registration bytes, normal TUI0/backend-retained/server0, provider0/audit/cleanup.
First extended run's incorrect exception oracle stays failed; only fixture
assertion changed to existing unknown/deferred behavior, no Core changes.
1444 macOS/Linux portable, branch85.2666/85.4827%, lint/build/29dist and all53
package-source byte comparisons pass. [Methods/limits/commands](core-witness/findings.md),
[verification](core-witness/verification.json). Public caps/config/registry
unchanged; alias interpretation pending manager/owner, no weakened guard.
Task remains incomplete; all own resources ended, owner AGENTS/LICENSE preserved.
