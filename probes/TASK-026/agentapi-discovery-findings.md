# Ordinary CLI agentapi discovery and lifecycle — bounded source checkpoint

Source checkpointdeb77bb.

Source-only, Native0/no host or capsule client invocation. Existing verified pin
1.5.20 ELF SHA30fad8ef4f3c725f52933c111aaea17c601b9a775873369a6c08ed472cd36b64.
The previously executed agentapi --help already proves command availability in
this CLI, not an accessible ordinary-TUI service or recipient admission.

## Exact command discovery path

inspect_agentapi.go compiles standard-library Go inspection code, reads ELF as
DATA, verifies artifact SHA and the previously assessed moduledata.text relocation
0x75920c0, then resolves pclntab names/PCs. agentapi-source-metadata.json retains
function names/file-line/address ranges and exact external call targets. No native
command or proprietary function source is copied. Reproduce from repositoryroot:

```
go run probes/TASK-026/inspect_agentapi.go /tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity
```

HandleAgentAPI0xaca05e0..0xaca0e20, main.go:101, reads
ANTIGRAVITY_LS_ADDRESS atliteral0x67c3ff3/22 and CSRF_TOKEN at0x67c4009/22 via
os.Getenv0x76995c0. At0xaca07c4..07c8 it tests LS length and branches over its
missing-address error path only when nonempty. Missing path printJSONResponse at
0xaca0844 then os.Exit(1) at0xaca084c. gRPC DialContext target0x7b8b680 is reached
later on the nonempty-address path. [Sparse proof](agentapi-discovery-proof.json)
retains100bytes at3specific windows and hashes, not a full private disassembly.
Local private assembler output is not committed. Source does NOT establish that
nonempty CSRF is mandatory; it proves that the command reads it. Current probe
refuses to synthesize missing endpoint/token context.

Thus this exact command's ordinary body has NO automatic fallback discovery when
LS_ADDRESS is absent. It cannot discover the CLI merely from a conversationUUID
in that branch. This does NOT prove a local service is impossible or that the
parent has no other verified discovery mechanism. No embedded/default port,
secret extraction, listener guessing or native API invocation was attempted.

## Ordinary backend and lifetime evidence limit

Bounded metadata includes ordinary cli/backend.NewServerBackend (server.go:291)
and ServerBackend.Close (server.go:599), plus direct call targets from only those
two bodies. Close invokes async.Group.Close/summary-store Close and backend
cleanup methods; neither its symbol name nor call list proves an exposed API
endpoint, parent-exit callback, or that Close equals registered owner death.
Construction has indirect/native client calls whose receiving-service binding is
not established by this checkpoint. No in-process/server absence is inferred
from missing symbol substrings or lack of a direct net.Listen call.

Existing semantic-result audit only shows private DNS and local model-mock
connections, not verified ownership of an agentapi listener. strace numeric IDs
may be threads; do not relabel them as standalone native processes. No observed
port is adopted as an API endpoint.

Current [official hooks](https://antigravity.google/docs/hooks) read2026-11-30
list SessionStart, Pre/PostToolUse, Pre/PostInvocation and Stop; no SessionEnd is
listed there. Stop denotes loop termination. This aligns with actual verified
SessionStart+Stop and absent LS/CSRF in both hooks, not normal parent exit proof.
No cleanup callback/admission capability is implemented from those observations.

## Next source and continuation boundary

The command needs source-verified native service/address association. Next bounded
source question is ordinary NewServerBackend client/service factory wiring and
whether it exposes or intentionally omits an external existing-TUI endpoint;
then exact recipient and lifecycle linkage. Do not start a new service or App,
replace the target conversation, or infer that App sidecar context is CLI context.
If no supported discovery seam is found, report that concrete limitation before
choosing a workflow change. History candidate/native resume verification remains
independent; no public capability is enabled by source-only metadata.

## Owner-requested normal-configuration cross-check — 2026-11-30

Reread the official pages before further control design. The prior command-path
finding remains narrow; neither missing hook environment nor a page badge proves
that ordinary CLI cannot use a normally enabled sidecar. Further disassembly and
control implementation are held while this simpler path is assessed.

[Sidecars](https://antigravity.google/docs/sidecars/#configuration) documents
`~/.gemini/config/sidecars/<id>/sidecar.json` with command/args. It separately
requires `sidecars.<id>.enabled=true` in `~/.gemini/config/config.json`; merely
creating the command file does not enable it. Native management supplies the
sidecar's agentapi command, including send-message to an existing conversation;
projectId is required for creating conversations, not stated as a prerequisite
for existing-ID send. Its availability badge currently says Antigravity App.

That badge is NOT decisive: the [overview](https://antigravity.google/docs/overview?tab=cli#core-agent-capabilities)
describes shared scheduled cron sidecars across surfaces. The
[CLI changelog v1.4.3](https://antigravity.google/docs/changelog#v143) explicitly
adds validation for sidecar.json/sidecars.json and plugin component lists. This
proves CLI configuration validation, not by itself runtime launch or linkage to
the particular ordinary TUI. Documentation thus supplies a concrete normal-
configuration lead, with runtime applicability still to verify on pin1.5.20.

Shortest candidate configuration: one native-managed command sidecar at that
documented global path, explicitly enabled under its exact ID in global config;
observe native startup/managed environment before designing any custom control
layer. If ordinary CLI launches it and provides a verified agentapi context, use
that supplied executable/context and existing conversation ID. Do not substitute
a handcrafted daemon, hardcoded listener, App conversation or sender model call.
No such configuration was written or process started during this docs check.

For an ALREADY running ordinary CLI, the documented shortest remote path is
[/remote-control](https://antigravity.google/docs/remote-control/#enable-remote-control-in-an-active-session-remote-control):
enable it inside the current prompt, open its printed conversation link in a
browser signed into the same Google account. This controls the existing TUI and
is distinct from `agy remote-control start`, the background-daemon mode. The
interactive reverse tunnel ends with the CLI. The docs describe this cloud/UI
path, not an offline/local programmatic agentapi endpoint. Account availability
also applies. Nothing was enabled and no account/tunnel/API call was made.

[Hooks](https://antigravity.google/docs/hooks#managing-hooks-in-antigravity-cli)
remain the normal CLI configuration seam for lifecycle observations; their
documented discovery locations and six event types do not describe sidecar
activation or an LS endpoint. The [CLI reference](https://antigravity.google/docs/cli/reference/#command-line-flags)
confirms remote-control and exact-ID resume flags, not an agentapi discovery flag.

Conclusion: the simplest LOCAL candidate is documented native sidecar activation,
not more backend reverse engineering. A working local path is not yet verified;
the precise remaining gap is whether normal standalone CLI starts the enabled
sidecar with context for its own existing conversation. Current docs do not settle
that runtime question. Any bounded native verification needs a separate exact
preflight/scope; there is no current authorization or need for another owner
permission request. History work remains separate and preserved.


## Actual normal-HOME witness follow-up

sidecar-config-results.md retains a successful directNative49 open of the
HOME/.gemini/config/config.json and verified marker-command file/stat/hash, but
no non-controller sidecar-manifest/marker open or startup marker in12s. Native
migration/config rewrite may affect activation; postNative enabled map unknown.
Actual ordinaryCLI log now reports its own localhost gRPC/HTTP listeners before
CLI backend initialization. This is positive evidence against inferring no local
server from hookenv absence, not a verified API endpoint/token/admission. All
instances/ports expired at ownedcleanup; no connection attempted. Original review
must preserve these distinctions before further normal-setup decisions.

## Current shortest connection/context assessment

The documented local agentapi handover is still the native-managed command:
Antigravity supplies agentapi on its PATH, and the verified pinned client reads
LS_ADDRESS/CSRF context. No reread official page supplies a separate standalone
CLI endpoint/token discovery procedure. The native startup log now reports local
services; this is not permission to guess between their HTTP/gRPC roles or copy
an expired port. Retained file-open metadata has no private-profile filename lead
containing port/csrf/token/socket/connection/instance; this is a bounded filename
check, not proof no other provisioning exists. No credential value was inspected.

The immediate setup question is simpler than transport design: Native performs a
first-run global configuration update, but only the PRE-start enabled map was
retained. Migration is observed; loss of the enabled entry is NOT established.

### Normal initialization before configured launch — preparation decision

Rechecked official [sidecars](https://antigravity.google/docs/sidecars/) and
[customization update timing](https://antigravity.google/docs/customization-discovery/#when-changes-take-effect)
on2026-11-30. Sidecars documents enablement and child restart_policy, but no
live config reload/watch contract. The customization page describes per-turn
rules/skills refresh and /skills reload, not sidecar reload. Absence in these
pages is a bounded documentation finding, not proof the implementation cannot
watch. Do not assume editing config in a running CLI activates a sidecar.

Manager directs the simpler normal setup. The next source preparation is:

1. Start the pinned ordinary CLI in the same private normal-HOME fixture, with
   NO sidecar installed yet. Complete the already verified normal consent path.
   At the verified stable empty composer, record only the config hash and selected
   sidecar entry presence/enabled state; do not export Native config contents.
   Request the documented normal [/exit](https://antigravity.google/docs/cli/reference/#interactive-slash-commands) once after exact command readback. Require
   actual owned process exit0 before continuing; forced cleanup ends this case.
2. With Native stopped, parse its initialized config and selectively merge only
   sidecars.task026-startup-observe.enabled=true, preserving all other keys.
   Install the same documented command manifest/marker. Retain safe before/after
   selected-entry facts and file hashes; no credentials or unrelated Native values.
   Missing/malformed config aborts; no live rewrite, migration emulation or retry.
3. Launch the ordinary CLI ONCE with that same initialized private HOME/workspace.
   Retain the enabled-entry snapshot at stable composer and after owned cleanup,
   existing full network/file-open audit, redacted logs and optional startup marker.
   Reuse existing marker parent/PID/birth checks; add no listener inventory. A
   Native-provided API context remains evidence to assess, not permission to call.

These are TWO intentional ordinary launches (initialization and configured
launch), not one launch plus an implicit retry. Proposed bounds remain12s per
phase,25s audited per controller phase,85s total outer case; no scope is active.
The initialization phase can only use /exit after guarded exact composer/command
readback; a timeout or failed exit prevents the second launch. No input prompts,
model/API calls, hooks, seed, EOF, cloud account, custom service or agent threads.
All existing positive-grandchild/network-denial/completion/export/cleanup checks
remain. Forced configured-launch cleanup stays a limitation, not normalEnd proof.

Prepare focused merge/sequencing/refusal tests and exact source binding, then
original reviewer preflight and manager finite scope before any Native execution.
The previous in-process restore/listener draft was discarded without execution.
This setup tests normal sidecar activation/config survival only; existing-TUI
agentapi delivery and history admission remain separate unverified requirements.

## Bounded ordinary-server versus agentapi assessment — after a80d8a6

Material gap: no verified NORMAL provisioning contract for an external agentapi
caller to obtain the current ordinary CLI's address/context and reach that exact
existing TUI. This is not proof such a mechanism is impossible. Manager directs
no more sidecar bootstrap variants, no broad reverse engineering or new service.
This assessment uses retained actual evidence and existing exact source windows;
Native0/no endpoint connection/new disassembly/credential inspection.

| Observed or sourced | What remains unverified |
| --- | --- |
| Normal initialized HOME, selected enabledtrue survives configured startup; directNative110 globalconfig read; no target sidecar/marker open outside controller and no marker in12s pre-first-turn. | A native-managed command actually receives current CLI context. No conclusion about later phases, another account, version or mode. |
| Ordinary Native110 logs localhost HTTPS(gRPC) and HTTP listener startup before CLI mode. | Reported gRPC port's receiving-service/method/transport/auth association with agentapi and exact current conversation. Log presence is not admission or token provisioning. Ports expired during owned cleanup. |
| Existing exact pin HandleAgentAPI reads LS_ADDRESS and CSRF env; missing LS exits1 before grpc.DialContext. | No automatic missing-address discovery in that body. CSRF is read, but mandatory nonempty enforcement was NOT established. Do not synthesize a token or infer no server. |
| Actual normal SessionStart/Stop supplied exact UUID/origin, no LS/CSRF context (semantic-result). | Native session ID alone cannot provision the external command's address/context. Stop is loop end, not process End. |

Rechecked official documentation/search narrowly for agentapi, LS_ADDRESS and CSRF.
[Sidecars](https://antigravity.google/docs/sidecars/#agentapi) supplies agentapi on
the managed child's PATH and documents existing-ID send. It does not document
standalone ordinary CLI endpoint/context discovery. [CLI reference](https://antigravity.google/docs/cli/reference/)
and [hooks](https://antigravity.google/docs/hooks) provide no such local attach
contract in the reviewed material. [Interactive remote control](https://antigravity.google/docs/remote-control/#interactive-mode)
attaches to the existing CLI through account/cloud browser linkage, not the
required verified local agentapi handover. No account/tunnel was enabled.
Absence in this bounded documentation search is not universal interface absence.

A retained configured.trace filename-only scan under this case's private profile
for port/csrf/token/socket/connection/instance/agentapi/ls-address basenames finds
no discovery-file lead. Only open metadata was examined, not file contents or
secret values. The pinned MIT session-migrate snapshot contains history/native-
format/offline-provider material, not a reusable agentapi attach implementation.
No further constructor-body or proprietary broad disassembly was performed.

The shortest candidate connection, IF supplied by a verified normal native seam,
is native agentapi with that current address/context and existing UUID; reuse the
existing ownership/current-conversation checks. An expired logged port, guessed
HTTP versus gRPC choice, absent-secret assumption, account/browser tunnel, custom
server or replacement agent would not establish that contract. No API invocation
or positive delivery capability is implemented/advertised from this assessment.

Report this specific material gap to the owner through manager: normal local
CLI context provisioning remains unresolved despite successful normal config
initialization and enablement survival. A concrete supported provisioning source
is needed before an actual attach/delivery test; do not repeat startup variations
or invent a replacement transport. Approved private history work remains a
separate partial checkpoint: full1.5 native import/load/admission/index/current-
conversation/recovery verification is also still open. Neither gap closes026 or
changes approved requirements; all earlier observations/failures remain frozen.

### Independent bounded assessment review — reviewer/1, 2026-11-30

Qualifiedc030f98 assessment agrees with independently reviewed actual/source facts.
Existing command-path missing-LS exit-before-dial is verified; nonempty CSRF
requirement and all alternative discovery paths were not established. Actual
ordinary local-server reports are positive evidence, not target/context authority.
Normal selected enablement survives, yet managed startup/context was unobserved.
Independently repeated the retained configured.trace private-profile basename
scan: zero port/csrf/token/socket/connection/instance/agentapi/ls-address filename
leads. A filename scan and reviewed docs cannot prove universal API absence.

The concrete unresolved item is how an external caller receives the current
ordinary CLI's native connection context. Preserve it as a material verification
gap for manager/owner, without changing requirements or accepting unsupported
capabilities. No further bootstrap variants, native connection, broad disassembly,
credential inspection, new server or architecture are justified by this review.
Private history checkpoint remains partial and separate. ReviewerNative0; whole
TASK-026 incomplete. Prior successful exchange, normal-exit/config facts and
failed cases remain preserved.

## Minimum own-server native metadata check — source plan

Manager's new direction authorizes preparation of a concrete read-only diagnostic,
not a new service or current Native run. A current CLI-reported gRPC endpoint plus
live owning PID/birth can be tested with its own native agentapi; missing hook
LS/CSRF env must not forbid the diagnostic. CSRF nonempty is not assumed.

Actual initialized-sidecar-confirm logs show no conversation created before first
input: ListConversations0 and redraw for blank conversation. A previously expired
UUID cannot identify a fresh target. To obtain an ACTUAL existing UUID, reuse the
already verified controlled semantic SEED input/local fixed response and native
SessionStart hook (semantic-result). Plan one ordinary fresh TUI, Main0..1 mock,
one controlled paste/CR as already tested, no sender-side model. SessionStart
supplies currentUUID/workspace/ancestor origin before invocation. That callback
can perform ONE native metadata read, before any optional later Stop. No fabricated
UUID, new-conversation command, reused profile or second ordinary CLI launch.

In that verified callback, read only its fresh private ordinary log for matching
'language server process with pid CURRENT' and reported localhost HTTPS(gRPC)
port. Require same live executable/pin/cwd/PID/birth and existing process-owned
loopback LISTEN on that exact port, reusing marker/context ownership checks.
Set ANTIGRAVITY_LS_ADDRESS only for the native metadata child, to that actual
current localhost:port. Retain any actually supplied native context; do not set
or invent CSRF if absent. Invoke existing native `agentapi get-conversation-metadata
UUID` once using the same pinned executable. This is a native read-only client,
not an extra agent/model/ordinary TUI. Bound1.5s/64KiB, existing owned cleanup.
Retain address/ownership facts, exit/timeout/hash/JSONshape/actual-ID-match and
fixed refusal categories only; no raw metadata/body/token/secret values.

Keep semantic mock caps and all existing audit/resource/privacy checks. Existing
known auxnegative<=1 stays unchanged; its repeated-request failure, if reached,
remains failure and cannot authorize a retry or erase prior API observation.
The objective is actual metadata behavior/refusal for this own endpoint, not a
full new turn or adapter/native-admission acceptance. No sidecar bootstrap,
service/listener framework, account/cloud path, public capability or send call.
Focused origin/port/native-client/refusal tests and original exact preflight plus
manager finite scope precede any Native execution. The extra mock turn is needed
only to create/identify the actual target and is explicit in this proposed plan.

## Minimum transport diagnosis — exact pinned client, Native0

Likely cause of actual bbf000a/2b0d653 preface EOF: the native agentapi client is
configured for plaintext gRPC, while the test selected the ordinary CLI port
explicitly reported as HTTPS(gRPC). This is source-backed transport mismatch
inference, not a demonstrated TLS handshake capture or token rejection.

Reused the existing private HandleAgentAPI assembler window; inspected ONLY its
two constructed DialContext options. [Reproducible stdlib inspector](inspect_transport.go)
reads the pinned ELF as DATA/hash-guards/text-base-checks, resolves exact Go
function metadata and interface relocations. [Sparse proof](agentapi-transport-proof.json)
retains92bytes at two narrowly selected sites plus metadata, not proprietary
function bodies. Reproduce from works/:

```
go run ../probes/TASK-026/inspect_transport.go /tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity
```

At0xaca0910..0930 the option closure is
`grpc.WithTransportCredentials.func1` (0x7bad4b0, dialoptions.go441), capturing
interface0xd01a368 and zero-sized data. Five exact interface function relocations
resolve to `credentials/insecure.(*insecureTC).ClientHandshake/Clone/Info/
OverrideServerName/ServerHandshake`; not TLS credentials. The second option
closure0x7ba9cb0 is WithUnaryInterceptor.func1, with agentapi csrfUnaryInterceptor
closure0xaca0ef0. At0xaca0a44..0a80 these TWO options are supplied to grpc.DialContext.
No client/server code was changed and no TLS bypass/custom client was introduced.

The upstream [grpc-go insecure API](https://pkg.go.dev/google.golang.org/grpc/credentials/insecure)
documents disabled transport security. That establishes the meaning of this
credentials implementation, not an exact Google fork version guarantee. Combined
with the pinned interface targets, it directly identifies the client's non-TLS
transport choice. CSRF interceptor presence does not establish that its value
must be nonempty or explain a connection-preface failure before normal RPC.

For the server, current retained runtime reports distinct localhost
HTTPS(gRPC) and HTTP listeners. Bounded ELF metadata locates exact
setUpServerPortListeners at0xa5d7490..0xa5d78f0/server.go1331 and
setUpHTTPServeMux at0xa5da780..0xa5dd000/server.go2101. A transport-only direct-call
metadata check of those/constructor sites does NOT establish that the HTTP
listener accepts plaintext gRPC/h2c or agentapi's methods. Method/handler/server
negotiation on that port remains unverified. Do not switch to a guessed alternate
port or assume every HTTP listener serves gRPC. No further server body expansion,
new service, TLS bridge, bypass, binary patch, account or metadata rerun occurred.

Concrete conclusion to manager: selecting reported HTTPS with this native
insecure-credentials client is inconsistent and likely explains EOF. A corrected
normal connection needs a source-confirmed plaintext gRPC receiving endpoint for
that CLI, or a verified supported TLS mode of the native client. The existing
logged HTTP counterpart is a concrete native lead, not yet a verified gRPC route.
Do not infer no native API or missing token. Preserve all actual failures and
source/data provenance;026/fullhistory admission remain open.

### Independent transport assessment — reviewer/1, 2026-11-30

Qualified68dc35a. Reproduced inspect_transport.go against pinned ELF as data:
exact JSON metadata/relocations and92 sparse bytes/hashes match. Five credential
interface slots resolve to insecureTC methods; option closure resolves to
WithTransportCredentials, with separate unary CSRF interceptor. The official
[grpc-go insecure API](https://pkg.go.dev/google.golang.org/grpc/credentials/insecure)
confirms the implementation disables transport security. Combined with actual
logged HTTPS(gRPC) selection, plaintext-client/TLS-endpoint mismatch is a supported
likely explanation for EOF, not a captured server handshake or token finding.
ReviewerNative0; no product/runtime code or extra private bodies copied.

Manager now authorizes preparation of the same harmless one-read experiment on
the current own CLI's separately reported HTTP counterpart. This is a concrete
observed endpoint lead, not arbitrary port/protocol enumeration. It does not need
prior proof of h2c/method support before a finite native read-only test; actual
response/refusal will assess that. Reuse liveowner/currentUUID/bounds/diagnostics,
no port sequence/custom transport/bridge/service/source expansion. Exact focused
preflight and finite execution scope still precede Native. Earlier source warning
about unproved HTTP gRPC support remains a limit on claiming success, not a ban on
this manager-directed experiment.026incomplete/015held/018open.

## Normal native local-server token provisioning lead

Pinned ResolveCsrfTokensFromEnv0xa5e9b00..0xa5e9ba0 (server.go4726) reads the
literal ANTIGRAVITY_SERVER_CSRF_TOKEN at0x6826aaa/29 through os.Getenv, calls
strings.TrimSpace, and fills the native config string at offsets0x158/0x160 ONLY
if input is nonempty and config field is empty; then syscall.Unsetenv removes
that SERVER variable. This is native configuration, not server-token guessing.
Direct callsites are ordinary cmd/cli main.go891 at0xacd9190 and language-server
CreateLanguageServerAndServe/server.go2848 at0xa5de538. The latter/ordinary CLI
wiring is present in the exact pinned binary. Runtime acceptance is not yet tested.

The smallest configuration experiment can generate ONE private random local test
value before startup and supply it through this verified native SERVER setting;
supply that SAME configured value through native agentapi's client CSRF env in
the same disposable launch environment. Native consumes/unsets SERVER env while
client CSRF is available to its hook; observed own HTTPaddress remains derived
at SessionStart, not preset. No token file/store/framework/account/userinstance,
no extracted secret value or export, no disabled auth/empty-token bypass. If the
native config field was already nonempty or handoff did not take effect, record
the normal refusal, never replace/guess the actual server token. This is a
proposed normal provisioning check, not an assertion we recovered the earlier
expired server's random token. Needs exact preparation/review/manager finite
scope before Native; current missing-CSRF actual remains failure/qualified.

## Next existing-TUI send and normal-user setup

Manager directs minimal approved implementation and existing-TUI send proof after
cdc45b4/d4d7963. Default already-running CLI without configured CSRF is NOT covered;
normal user launch must receive actual SERVER/client CSRF settings BEFORE startup.
This fits configured interactive workflow, but cannot be retroactively injected
into an unconfigured TUI. No current-spec/public-interface change is made.

Smallest external-caller candidate: verify registered actual PID/birth/executable/
workspace, read its own normal client CSRF env when invoking nativeagentapi, derive
HTTP from that same process's open ordinary CLI log and ownedlistener. This avoids
persisting a token or borrowing later caller's HOME/env. Existing product uses
psutil parent.environ/open process ownership; this cross-process Antigravity
handoff itself needs actual acceptance before a support claim. No auth framework,
central store, sidecar or server is needed. Normal run/resume can supply the same
native env configuration in memory; user launch setup must document both values.

Proposed SEND check: ONE ordinaryTUI, initial controlled SEED/localREPLY creates
actualUUID, then ONE nativeagentapi send-message to that SAME TUI after verified
first Stop. Retain Native's fullyIdle/continuation flags as qualified observations,
not processEnd proof. External controller obtains actual target context, never
starts a second agent. Verify ordered firstUSER/assistant plus exact unique API-
USER and second fixedassistant in that SAME native SQLite/UUID/current owner.
This requires Main0..2 local fixed responses; API0..1SEND, no extra metadata replay.

Existing <=1 knownauxnegative fixture cap has repeatedly interrupted every case
after the first real Main+Stop. The failed cases remain immutable. For the new
TWO-turn objective propose an explicit finite negative-only budget2 per controlled
turn /4 total, same exact known model/route/query/semantic marker/byte bounds,
unknown purpose retained/no positive auxiliary inference response. This is a
proposal for NEW reviewer/manager finite scope, not permission to raise an old
budget or replay a failed case. If exhausted, preserve failure/no retry. Source
implementation/preparation can continue independently; original exact review and
manager finite scope precede any new Native execution. No publiccapability yet.
