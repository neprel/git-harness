# TASK-012 initial investigation

Executor developer/1. Started after committed TASK-011 fault6d93c27 clean boundary;
manager authorized TASK-012 as sole implementation. All four dependencies are in
done/. TASK-011 stays incomplete, its unsafe writer witness is not reused.
Root LICENSE preserved; no product code changed or native Claude launched yet.

Read approved SPEC/TASK and FEATURE-003/005/006/008, TASK-001 report and common
contracts. Claude candidate remains2.1.209, Node22.19 unchanged. Existing full
npm lock SHA256f58322a78d5ef245c8c314de2efae22673b5df345f9f60cd9de308c3e6a740b6
contains Linux arm64 glibc and musl packages. Read-only npm metadata verification
matches exact versions, public artifact URLs and SHA512 SRI for top-level/arm64
packages (claude-pin-metadata.json). No client execution or support claim.

MIT session-migrate fefb719 sources/LICENSE match TASK-001 hashes exactly; selected
files are retained in upstream/ with upstream-manifest.json and reproducible
research-sources.py. Adapt native parser/writer inside Claude package with notices;
no proprietary Claude implementation is copied.

Official current docs (read through web tool):
- https://code.claude.com/docs/en/hooks documents root hook identity and lifecycle
  reasons, including interactive resume/clear. Current docs contain version-specific
  changes after2.1.209, so they do not prove pinned behavior. In particular current
  End timeout text notes behavior changed at2.1.268. Verify actual pinned callbacks
  and deadlines rather than assuming current semantics.
- https://code.claude.com/docs/en/channels documents authenticated, explicitly
  opted-in preview Channels. No real authentication, guessed socket or sender
  inference is authorized. Native send remains unsupported unless a permitted
  actual protocol is independently proved; tmux needs separate prompt safety.
- https://code.claude.com/docs/en/settings documents project/user configuration
  scopes; selective merge must preserve unrelated settings/hooks/order.

Direct urllib retrieval of four .md documentation URLs returned403 and is retained
in official-documents.json; no failed content digest is claimed. Web reads of the
canonical official HTML pages succeed. Source hash verification above is independent.

Local amd64 emulation has previously failed positive syscall capture; never run
native clients there without a passing fresh audit. Existing native ARM64 helper
supports only Codex by explicit prior approval. Request manager approval to add
Claude-only Linux arm64 executable selection from the already locked2.1.209 package,
keeping all pins/locks/Node/x64 gates unchanged, before provisioning or native run.
Continue independent native history/source/fixtures while approval is pending.

## Approved provisioning and first native smoke

Manager approved only Claude2.1.209 Linux ARM64 glibc selection; product test
infrastructure commitf4b4852 keeps all lock bytes, Node and other versions intact.
37 focused tests and951 portable tests pass, no skips/one native deselection,
actual branch87.763%; Ruff/format pass. Initial formatting check failure is
retained, corrected before tests; no adapter functionality was added.

provision-arm64.py overlays exactf4b4852 works/ archive on prior verified
prerequisite image91efc293, uses existing verified Node22.19 and npm ci
--ignore-scripts with unchanged full Claude lock. No native execution in setup.
Actual binary ELF64 little-endian machine183 (AArch64), SHA256
278cb68ef7217cfcc5c949d2573bb8e59a8b1305f76689fba88eb722b0d9e2f0;
lock SHA remainsf58322a7. Final local image81024fe09cf0; full digest/source/archive
and manifest in arm64-provision*.json. Setup network disconnected, no mounts,
container removed. Existing Codex in base image is not invoked by TASK-012.

arm64-preflight passes actual external IPv4/IPv6/DNS denial, captured synthetic
grandchild loopback and rejection of a deliberately external synthetic attempt;
zero native calls and container removed. Native probes repeat mandatory preflight
before every root client call; no emulated-audit fallback.

native-initial verifies actual version/help exit0, then print times out. Fixture
mistake: API key was credential-free-loopback, whereas strict mock accepts only
local-dummy; its code rejects this key before parsing/recording requests. Initial
provider diagnostics were not collected after invocation raised; do not claim an
observed saved401 response. Trace shows only local retries, failed report and
cleanup retained. native-initial2 corrects key and collects provider diagnostics
in finally: actual2.1.209 bare print exit0, one Messages request, fixed reply,
zero provider rejection, matching session UUID/cwd/version transcript. This is a
headless history-oracle smoke, NOT send, lifecycle hooks or TUI acceptance. Bare
skips hooks. Native transcript includes queue metadata plus UUID parent graph and
last-prompt leaf, confirming upstream shape. Strict socket audit passes; removed.

## Fresh interactive startup audit blocker

native-tui-observe attempts ordinary interactive startup (no bare/print, no
permission bypass) in a new private home. Actual version/help pass, but TUI sends
HEAD / to configured loopback gateway, then attempts external DNS and shows
Unable to connect to Anthropic services. Strict audit correctly fails; no provider
Messages request. This is not lifecycle evidence. Controller only observes then
interrupts; no onboarding/trust state is written or guessed.

native-tui-head adds a fixture-only HEAD / 200 health response for the observed
local gateway request, preserving exact existing POST auth/schema/fixed replies
and network audit. It records one local HEAD, but ordinary TUI still attempts
external DNS and exits with the same startup error. Thus a missing local HEAD
route is not sufficient explanation. Both failed probes/trace/UI are retained
and containers removed. Do not fake remote Anthropic responses, modify native
client code/auth/trust state, permit external egress or silently substitute bare
print for TUI/hook acceptance. Investigate officially supported offline/gateway
startup behavior and continue independent history work.

Official primary documentation narrows the startup blocker:
https://code.claude.com/docs/en/errors#unable-to-connect-to-anthropic-services
explains that initial setup probes Anthropic service endpoints before login. It
also identifies later gateway-policy exceptions: managed gateway configuration
began skipping this probe after2.1.247, and ordinary user gateway settings after
2.1.295. These are newer than candidate2.1.209, not proof of a supported path at
our pin. Current official env-vars reference has no documented general onboarding
or connectivity-skip switch. Do not inject completed-onboarding state, exploit an
unreadable policy file, spoof remote service responses, or assume gateway auth can
be bypassed. No candidate pin/configuration policy changed. Manager notified;
continue actual cold-resume history proof independently.

## Private Claude codec checkpoint

Private native history.py now implements strict2.1.209 UUID graph selection,
source/cwd/version validation, physical-prefix plus active-branch cursors, completed
linked tool pairs, ordered text/images, compatible plain compaction summaries,
scoped tool-ID normalization and content-free omissions. Unknown/replaced/rewound
branches, malformed/duplicate/nonfinite JSON, subagent roots, pending/orphan tools,
invalid media and unproved preserved-segment compaction fail closed. Pending tools
and descendants beyond a lagging saved leaf hold the physical cursor; future
records are not prematurely counted as lost. MIT provenance/notices retained.
Adapter.py remains untouched and capabilities empty; no product storage or hook
method has been advertised. This is NOT a completed adapter or final task review.

62 focused tests pass (history-focused4.log); final1013 portable tests, zero skips/
one native deselection, actual branch87.9050925926%; Ruff/format pass. Wheel/sdist
build and29 installed distribution checks pass. history-final2-* and distribution
logs retain exact results. Earlier focused2 had57 pass/two fixture errors: one
nonexistent helper import and invalid noncanonical tool roles in the test; both
corrected without weakening shared validation. Selected source fixture is
unchanged; no historical native fixture relabeling.

native-product-codec first completes native cold resume and loads all expected
repeated text, valid generated PNG and two distinct linked tool pairs, but fails
the incremental oracle. Native appended an assistant message explicitly marked
model=<synthetic> plus a metadata user prompt; the reader initially exported that
runtime assistant message. Exact raw evidence retained. Codec now omits only the
explicit native synthetic-model marker with a content-free counter; it does not
filter message text. Regression confirms an ordinary model reply containing
No response requested. is preserved. Lagging-leaf and NUL-path guards also tested.

native-product-codec2 overlays exact final codec SHA256
6f17c2541dcd78de0d490f1f5f50e08d4e00f0a269840d6fbb10b3c1e19ba249 on
recordedf4b4852 image source; actual pinned2.1.209 cold resume passes. Twelve
canonical events, repeated identical text, user/tool-result PNGs, two same-ID
source tool pairs normalized into distinct linked native pairs; one fixed local
turn, exact same native UUID/prefix retained, precisely two new portable messages.
Private publication here is fixture-only, not product storage/adapter acceptance.

native-product-compaction uses that exact module and compatible native summary
in original relative position. Thirteen canonical events and actual summary load
pass, repeated text/remaining linked tool/image context and two new messages
verified. Provider context keeps only the post-compaction tool pair (older pair
absent), while physical transcript and portable export preserve older events.
Do not claim lossless old model-context restoration across compaction. Both final
native probes pass strict external denial/positive child tracing/socket audit,
zero provider rejection, container removal. No paid inference or TUI/hook claim.

Manager has separately approved candidate test/provision pin2.1.295/full lock to
investigate documented normal gateway onboarding. The codec checkpoint above
proves only2.1.209; old sources/fixtures/evidence remain unchanged. New candidate
binary/schema/auth/lifecycle must be verified independently, without injecting
onboarding/auth state or simulating a new gateway stack without a concrete approved
protocol/fixture plan. No shared edits or support claim.

## Approved2.1.295 candidate provisioning

Pin/complete integrity lock update9973414 changes only Claude candidate selection,
its nine-record npm lock and related test/docs expectations. Other clients and
Node remain unchanged. Generated through existing pinned Node22.19 npm
--package-lock-only --ignore-scripts in a disposable setup container, zero native
calls; all nine exact official npm version/URL/SHA512 records verified, complete
optional graph and unchanged original209 lock retained. New lock SHA256
3d995fd1f7a4982a89b49d9c2c82fa077677b283b4f0ef5837beb8c0a157446b.
37 focused tests/Ruff/format pass; this pin-only step does not claim a new full
adapter test matrix or change old209 codec evidence.

provision-295-arm64.py uses clean prerequisite91efc293 image (no existing Claude),
exact9973414 source archive, npm ci ignoring scripts, verified existing Node.
Actual295 binary ELF64 machine183, SHA256
cfb9dc1332fb6f92a683f835823e91b3179a803398ca7852cd2381a3cb1dea3b.
Local image43fafc9df937529fceb4d491db95fa74fb5ac4b3b089407f0fd0d9cdd2f70e6c;
setup disconnected/removed with no client invocation. Separate candidate driver
reads arm64-295-provision.json, preserving old image/source reports unchanged.

arm64-295-preflight passes mandatory positive child tracing, real external denial
and external-attempt rejection, zero native calls. native-initial295 then passes
actual version/help and one fixed bare-print local Messages turn/transcript,
strict socket audit, zero provider rejection, removed. No hooks or delivery claim.

native-tui-user-gateway295 writes ONLY documented forceLoginMethod=gateway and
forceLoginGatewayUrl=own local endpoint into the fresh private USER settings, not
managed/project policy/onboarding/auth stores. No fake remote service or auth
response. TUI now reaches ordinary theme screen without external activity, zero
provider/HEAD requests; strict audit succeeds. This is onboarding observation,
not complete TUI acceptance: controller interrupts and ultimately kills its own
native PTY child (recorded native exit-9) before removing container. The wrapper
exits0 for successful observation only. Next normal theme selection observes
whether native sign-in requires a genuine gateway protocol fixture; no new auth
stack/dependency is authorized by this observation.

native-tui-theme295 selects the normal default theme through native UI only,
then observes native custom-API-key confirmation: native detects the explicitly
supplied local-dummy environment credential and asks whether to use it. No Cloud
gateway auth exchange has been requested at this stage. Strict audit still passes,
no provider requests, interrupted/forced native exit recorded honestly. Next step
is normal explicit confirmation of the OWN test key; do not prewrite approval
state or implement an unnecessary gateway sign-in stack.

native-tui-complete295 follows native default theme, OWN key confirmation,
security notice and explicit trust of generated private workspace. Native
SessionStart recorder executes, root reaches a fixed-provider reply (two requests:
local title generation consumes the first scripted response, then main turn).
Overall probe FAILS unchanged audit: native/child attempts external DNS after
onboarding. Controller also fails its quit oracle because main reply got the
provider's default marker instead of the first scripted marker; native ultimately
killed, no normal-exit/End acceptance. All source/trace/UI/provider/hook evidence
and container removal retained. No gateway auth stack was needed or simulated.
Pin295 help explicitly calls normal permission mode manual, not default; any
subsequent fixture selects that documented ordinary mode, never bypassPermissions.
Test-only repeated fixed replies will cover legitimate title+main ordering.

## Native295 normal TUI and recorder hooks pass

Approved bounded rejecting HTTP(S) proxy route is implemented only in the private
fixture: every request gets503, no resolution/forwarding/tunnel/TLS disable, local
model bypass via NO_PROXY, unchanged socket audit and positive/negative controls.
The successful bundle also selects pinned native permission-mode manual and the
documented marketplace-autoinstall disable; fixed scripted responses cover both
title and main model requests. Do not attribute earlier DNS solely to any one
setting: several fixture controls changed. This successful run has NO proxy
requests; it does not claim a remote feature was disabled by a rejected request.

native-tui-proxy295 completes normal theme/OWN dummy key/security/generated-folder
trust UI, one fixed main turn (two local requests including title), then literal
/exit and separate Enter. Native exit0, no forced kill. Actual project SessionStart
source=startup and SessionEnd reason=prompt_input_exit both match native UUID/cwd/
transcript. End additionally carries prompt_id; this alone is not runtime authority.
Both callbacks expose CLAUDE_CODE_SESSION_ID matching stdin. Start has
CLAUDE_ENV_FILE under session-env/<SID>/sessionstart-hook-0.sh; End has no env file.
Parent ancestry records shell -> exact native CLI PID/birth, not a guessed owner.

Native TUI transcript is copied in controller finally (no auth/config files), and
current private reader recovers exactly original user prompt plus fixed assistant
reply. Twenty-two native metadata records are omitted content-free, including
rendered runtime attachments; their privileged context is not canonical content.
All actual sockets pass strict loopback audit, fixed provider has zero rejections,
proxy thread stops, container removed. This is native recorder protocol evidence,
not installed adapter lifecycle/delivery acceptance. Clear, same-ID in-process
resume, delayed End binding, nested targets and common registration remain unproved.

Source observation of295 bare output found native attachments between user and
assistant in UUID ancestry, physically written BEFORE their user parent. The first
research script incorrectly assumed a direct user->assistant edge and aborted before
changing the product module; its new tests then failed against unchanged209 code
(history295-focused.log). Corrected ancestry verification walks the full graph.
A derived295 fixture preserves physical order/UUID links and replaces rendered
context with a sentinel; manifest records exact source/hash/transformations. Reader
now explicitly accepts only209 and295 envelopes (including validated attachment
nodes), with a bumped strict cursor format; writer retains verified209 interchange
format until native295 cold resume proves it. Unverified intermediate versions and
old cursor formats refuse.102 focused checks pass;1016 portable tests pass with
no skips/one native deselection. Native295 rich cold resume is running separately.

## Public native administration metadata investigation

Pinned295 `claude agents --help` explicitly documents --json as a non-TTY array
of active interactive and background sessions. The initial fresh-empty-home
agents-json probe still triggers onboarding external reachability and fails audit;
no unsupported fresh profile is treated as a successful availability check.

native-admin-active295 queries the same documented command AFTER normal private
TUI onboarding/consent. Actual exit0 returns one interactive row with fields
pid,cwd,kind,startedAt,sessionId,name,status. PID55/session UUID/cwd match the live
controlled root; status=idle. Before/after query: local provider request count2,
hook count1, transcript count1 all unchanged. Thus this exact configured-profile
read-only command creates no native session/hook/model call. It is an admin
control process, not headless message delivery. No guessed socket/API used.
TUI then exits normally with End, unchanged socket audit, no forced kill and
container removal. Metadata is not yet advertised as product liveness; inspect
clear/resume/busy and process identity separately. startedAt alone is explicitly
NOT a runtime-generation witness or authority for an old End.

## Actual clear -> same-ID resume (ABA) under one CLI process

native-phases295 passes three real fixed turns, ordinary /clear, direct /resume
original-UUID and native /exit0 without forced kill. Four recorder events are
configured: Start, End, UserPromptSubmit and Stop. Snapshot public admin queries
at five boundaries have unchanged provider/hook/transcript counts. Root PID55,
OS birth and native startedAt1795823703891/namework-bc remain constant while
sessionId changes A03d7af60 -> B88ef9b7e -> A03d7af60. All snapshots say idle.
Thus the complete observed admin identity tuple returns to its old value (ABA);
it is NOT a per-activation generation or universal old-owner revocation witness.

Observed lifecycle order:
Start(startup,A), Submit/Stop(A), End(clear,A), Start(clear,B), Submit/Stop(B),
End(resume,B), Start(resume,A), Submit/Stop(A), End(prompt_input_exit,A).
Clear and resume Start fire before the next user turn at this pin. End prompt_id
is the slash action's ID, DIFFERENT from the prior Submit/Stop turn ID. The resume
Start shares its triggering action ID with the prior B End; startup/clear Starts
have no prompt_id. Do not equate these action IDs with immutable old-runtime IDs.

The unchanged common register guard (session.py live_owner branch) rejects a
new session/runtime while the old owner OS process remains alive. Native clear
retains that process, so full automatic clear/resume ownership needs a genuine
neutral-contract decision before common edits. No unsafe alias/timestamp/witness
or fake dead-process workaround is implemented. Existing guard remains intact,
adapter capabilities remain empty. Continue independent history/storage and
source assessment; manager notified of this concrete boundary.

Read-only admin validity is also still under assessment: previous counters prove
no model/hook/transcript creation, not absence of daemon/service startup or config
mutation. Manager explicitly requires process/listener/state comparisons plus
fresh/absent-service fail-closed before product discovery/probe can use it. Native
phased evidence has not yet provided those stronger query checks; do not advertise
it as availability support from these observations alone. All phase source/hook/
provider/UI/trace evidence and container removal are retained.

## Stronger administration controls and fresh-profile counterexample

`native-admin-controls295` and `native-admin-fresh295` complete under the same
2.1.295 hash, private ARM64 image, strict audit and removal. Active query PID90
returns the controlled root PID55 with exact OS birth, executable hash, cwd and
native UUID. Its before/after private-home file hashes/metadata, live processes
and listeners are unchanged. Native query descendants are runtime threads and
short-lived Git metadata queries; observed native daemon control connect returns
ENOENT, with no daemon executable launch. After normal exit, a separately audited
query returns [] without requests, live children or new listeners. The workspace
directory mtime alone changes because run_audited_client creates/removes its
mandatory positive audit temporary directory before invoking the client. This is
not attributed to the native command; preserve exact raw differences.

The fresh configured-profile control is a COUNTEREXAMPLE to unconditional
read-only availability: before any ordinary TUI onboarding, documented private
user gateway settings permit `agents --json` to return []/exit0 with zero model
requests, but it creates `.claude/.claude.json`, a backup and backup directory.
No supervisor/live process/listener is added; the state mutation is sufficient to
rule out calling this command on arbitrary fresh profiles as a read-only probe.
The prior unconfigured fresh-profile attempt remains an external-audit failure.
The experiment's overall passed status means its observations/cleanup completed,
NOT that the command met the read-only availability requirement. No product
discovery/probe wiring, safe activation-generation claim or capability is added.

Exact current dual209/295 module c9dd11d has1016 portable passes, actual branch
1520/1728=87.96296%, Ruff/format/build and29 distribution checks. Cold native295
resume verified rich209 interchange and same-ID prefix plus exactly2 new portable
messages. Native295 compatible compaction also passes (`native-product-compaction295`); no old
pre-compaction model-context retention is promised.

## Read-only native-published session metadata investigation

Manager directed investigation of observed native file/API sources, with the
command restricted to a test oracle. `native-metadata295` reads the actual
`sessions/PID.json` that the native command opens, bounded to64KiB with
O_NOFOLLOW/O_NONBLOCK and regular-file/stability checks. Only field names/types
and an allowlist of public identity/status values are retained. Native `.key`
files are never read; messagingSocketPath is not retained or used. Idle file's
seven public fields exactly match the native administration row. Native-published
additional procStart/version/pidDomain fields need OS validation and phase tests
before any product use. This is private research only.

The first metadata phase/busy probe FAILS its counter assertion and forces native
cleanup (driver still removes container). It held the auxiliary title request,
allowing the main turn to finish and Stop to fire during the query. Its busy label
is invalid: both file/command were idle. Do not treat it as successful busy or
read-only proof. The second probe holds only the tools-bearing main model request
matching the synthetic new prompt, preserving this failed attempt unchanged.

`native-metadata-phases2-295` corrects the title/main distinction and PASSES all
normal phases/exit with no forced kill. Five boundary snapshots are idle; the
held tools-bearing main request is busy in BOTH native file and command.
procStart exactly equals /proc/PID/stat start ticks at all six observations;
pidDomain includes the actual Linux PID namespace. These process values remain
unchanged through A->B->A and still do not identify a runtime activation.

Private package reader `metadata.py` (product0a45770, SHA256
bf7a1b694bf99c3ae67d3212407c032932b5822cb56c53bf0bfd68de6cede372)
recognizes ONLY the independently observed295 LinuxARM executable digest. It
never executes a command or reads keys/sockets. It opens the protected native
home/sessions directories by descriptor, reads bounded regular metadata without
following symlinks, matches PID/birth/namespace/binary/cwd/UUID/version and repeats
file/process/path checks. Unknown/stale/foreign/changed/missing means unknown,
never dead. Status is observational idle/busy, never prompt/delivery/cleanup proof.
Native published extra fields are neither required nor exposed.

37 focused tests include foreign PID/SID/version/cwd/domain/birth, malformed/
duplicate/oversized metadata, FIFO/directory/symlink/unprotected roots, changed
file/process and replaced session directory. Initial fixture used an already
created autouse-home name; corrected to its own generated native-profile path.
Actual final reader passes `native-product-metadata2-295`: all six phase/busy
observations, exact executable/hash, strict audit, normal exit and removal. The
prior module probe also passed; the final adds directory replacement refusal.
MacOS portable suite1053 passes/no skips/one native deselection; Linux portable
verification/build/distribution are separately in progress. Public adapter methods
and capabilities remain unchanged. No task submission or lifecycle acceptance.

Final metadata0a45770 checks complete:1053 portable passes on macOS3.12.13 and
Linux3.12.12, no skips/one native deselection. Actual branch87.4146%/87.7563%;
Ruff/format, wheel/sdist and29 clean installed checks pass. Native final module
bf7a1b... passes six-phase real-client proof; exact prior/final scripts are both
preserved by verified driver SHA. Linux has no client execution/mount/network and
container removal confirmed. No task submission/capability/common change.
Manager confirms guarded history storage is the next independent component.

## Guarded private history storage checkpoint

Product86f7eab adds Claude-local fresh storage, SHA256
d587dc4ab930d6a6a38b7322682b17b0c571a160b6312b1adaf9ce1543acb855,
with upstream MIT publication provenance preserved. Fresh UUID, cross-project
and published-session collision checks, complete exclusive0600 link publication
through an opened directory, original-prefix checksum/projection sidecar and
actual readback are required. Existing native files are never replaced.
MissingHistory needs a validated own import record; unknown UUID/supplied-path
absence refuses. Symlinks, unverified custom project-dir/long hashed layouts and
malformed evidence refuse. A failed sidecar publication leaves an unverified
orphan transcript (explicitly tested), never a verified return or invented
missing-history attestation. No config/auth/native service changes.

28 focused and1081 portable tests pass on macOS3.12.13 and Linux3.12.12, no
skips/one native deselection; exact branch figures in storage-coverage.json and
storage-linux/report.json. Ruff/format/build and29 installed checks pass. Exact
current history+storage modules pass actual295 rich and compatible-compaction
cold resume (`native-product-storage295`, `native-product-storage-compaction295`).
Both verify fresh publication/readback/projection, retained same-ID physical
prefix and exactly2 new portable events. Summary probe retains13 exported events
but only1 post-compaction tool pair in model context; no context-loss waiver.
Driver source9973414 is the provisioned base, with exact module overlays recorded
separately. All containers removed, loopback audits pass. Public adapter/caps and
common guards unchanged; TASK-012 remains incomplete, no submission/acceptance.

## Native End timeout and remaining lifecycle boundary

`native-end-timeout295` passes ordinary clear/resume/exit with a native End hook
timeout3s, a delayed8s recorder and its same-group synthetic child. Recorded parent
PID103/grandchild104 share process group102. End-clear to Start-clear is3.0262s.
Neither late marker appears, and no same-birth live grandchild remains. Native
exit0/no observer kill, strict audit and container removal pass. This proves the
controlled same-group timeout only; it does not prove escaped-child, parent-death,
macOS, callback activation binding or old-proof revocation. No new authority is
implemented. Clear/resume still retains OS process and native identity ABA.

A final boundary read found the private metadata error factory imported CLI
ExitCode, contrary to FEATURE-003. It is replaced with a private MetadataUnknown
exception; future adapter code must map observations internally. No public
capabilities/common lifecycle guard changes.37 focused tests pass after correction;
full/native/cross-platform checks are repeated for exact final module. Earlier
metadata native source snapshots are preserved unchanged, and new probe has a
distinct filename. TASK-012 stays incomplete; manager requested to coordinate
next independent assignment or concrete further lifecycle investigation once
this final checkpoint is clean.

Reproduce final native checks from `works/` using unique new destination names:

```sh
uv run --locked python ../probes/TASK-012/run-candidate-probe.py native-product-metadata-boundary295.py rerun-metadata --python /workspace/works/.venv/bin/python
uv run --locked python ../probes/TASK-012/run-candidate-probe.py native-product-storage295.py rerun-storage --python /workspace/works/.venv/bin/python
uv run --locked python ../probes/TASK-012/run-candidate-probe.py native-product-storage-compaction295.py rerun-summary --python /workspace/works/.venv/bin/python
uv run --locked python ../probes/TASK-012/run-candidate-probe.py native-end-timeout295.py rerun-timeout
```

Driver refuses an existing destination and always removes its private container.
Use recorded295 provision manifest/image; verify image provenance before a new
setup. The scripts embed exact private module source and record its SHA separately
from provision-base9973414. They do not exercise installed public adapter methods.
For the earliest reader probe, use `native-product-metadata295-first-source.py`;
for final pre-exception-refactor reader use `native-product-metadata2-295-source.py`.
Both source SHA values were reconstructed/checked against original driver records,
so their prior runtime evidence remains reproducible despite generator evolution.

Final safe boundary: product3be4786, metadata SHA256
8503447565010ce7d5b4abee821988aed290a5e560f8bb366189b671f6d3dc18.
1081 portable passes on macOS3.12.13/Linux3.12.12, no skips/one deliberate native
deselection; actual branch86.7137%/87.0390%, Ruff/format/build/29 installed checks
pass. Final native metadata six-phase proof passes; unchanged history/storage
remain at separately verified hashes. All owned native/portable containers are
removed, no running developer verification and no pending product changes.
TASK-012 remains assigned/incomplete: public methods/caps/common guard unchanged,
activation binding and authenticated delivery or safe terminal proof unestablished.
Manager prepares next independent adapter after this immutable boundary.
