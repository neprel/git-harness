# Pi exact-pin investigation

Developer/1, TASK-014, 2026-11-28. Assigned after TASK-013 probe boundary b433be6.
Accepted dependencies001/004/009/010 verified. Initial36e13e3 was source/metadata only. Subsequent approved selector, provisioning
and initial native evidence are recorded below; no lock/pin/dependency/common or
public capability change.
Respect reviewer/1's request for no concurrent native experiments during its
independent TASK-013 replay. Earlier adapters remain incomplete and unsupported.

## Exact candidate and source provenance

Existing lock `abd97ba795f2589962f851fe2ae8071870b264fd51390c98e4f03113162aa0db`
selects @earendil-works/pi-coding-agent0.80.6. Official npm root metadata version,
tar URL and SRI match. Actual tarball SHA2562a77634640b2d86d90d24087bb67559ecf2366e0fb52a42c55eed416147da411
is SRI-verified before source-only reading. Metadata gitHead is
2b3fda9921b5590f285165287bd442a25817f17b, repository earendil-works/pi.
Exact GitHub tree/source blob hashes also verify that commit. This records npm
provenance and matching public source, not a local reproducible-build claim.
MIT root license, original packaged JS/types/docs and pinned session-migrate
MIT reference files are retained unchanged; manifests record URLs/hashes.

The CLI is architecture-independent Node JS, official bin dist/cli.js, SHA256
af302f231437eaf6f37691bce4b34234fcb626bcb5eb3910d4fc3f6519bf78ca.
It requires Node>=22.19.0, exactly satisfied by existing pin22.19.0. Proposed
Linux ARM selector is existing node_modules/.bin/pi, resolving to this entry,
as on x64. Six official nested/core/TUI/clipboard ARM+x64 metadata records match
the unchanged lock. The existing optional clipboard ARM GNU archive is also
SRI-verified; its native addon is ELF64 little-endian machine183. No addon is
loaded or executed. This is artifact feasibility, not working ARM/native support.
No selector change/native execution precedes separate manager approval.

Reproduce source-only checks from works/:
`uv run --locked python ../probes/TASK-014/verify-pin-source.py`, then
`uv run --locked python ../probes/TASK-014/fetch-exact-source.py`, then
`uv run --locked python ../probes/TASK-014/verify-arm-candidate.py`.
Do not confuse newer installed Pi1.6.1 observations with this exact candidate.

## Preliminary contracts and gaps (not native observations)

Exact source loader/runner implements assertActive/invalidate state, and Pi API
methods including sendUserMessage check that extension runtime before delegation.
Dispose invalidates the old runtime; official lifecycle docs distinguish startup,
reload, new, resume, fork and quit. This is a promising native stale-instance
seam, but timing, suspended callbacks, shutdown timeout, process/file writer
safety and same-ID replay still require actual isolated tests. Never infer an
external callback's epoch by reading the current registration.

A concrete admission gap needs investigation: public pi.sendUserMessage returns
void, and AgentSession's runtime binding invokes its async implementation with
catch-to-extension-error reporting. Awaiting that void result does not prove
queue admission. The underlying implementation disables prompt template/command
expansion itself and passes followUp to prompt; no nonexistent public expansion
option should be invented. Input extensions can asynchronously handle/transform
before queueing; successful synchronous invocation is not a receipt. Public
replacement-context helpers return promises, but they are documented for an
actual replacement session; do not replace/resume a session just to deliver.
No accepted result or fallback may follow an ambiguous admission.

Source discovery checks current cwd/.pi/extensions plus agentDir/extensions;
ancestor inheritance is not established. Exact native nested discovery and any
explicit link/-e instructions remain open. SessionManager exposes exact ID/file
and a version3 JSONL tree; active-branch selection/native resume and writer
ownership are not verified yet. Reuse pinned session-migrate code with its MIT
notice, preserve branches and report unsupported/native-private content losses.

## Approved selector, provisioning and initial native checkpoint

Manager c06b332 approved only the existing Pi .bin/pi Linux ARM test selector.
Product a65334f adds that selection plus test/documentation changes; client0.80.6,
Node22.19.0, lock bytes, dependencies and other selectors stay unchanged.41
focused checks and1217 portable tests pass (zero skips/one native deselection),
Ruff/format pass. Test-only selector changes do not affect packaged product code;
previous product branch/distribution results remain qualified to their revision.

Clean prerequisite image91efc2 plus exact sourcea65334f is provisioned with
npm ci --ignore-scripts. Actual installed CLIaf302f23, Node binary digest/ELF183
and locked clipboard ARM addon digest/ELF183 verify before image creation. Image
71f4d26ace0d143ebcf215e6f4721783cfb5abfe5755c9f2fe1f6b8b47b7cb50;
setup invokes NO coding client, has no host mounts, disconnects bridge and
removes setup container. Exact report/commands/manifest are retained.

Reviewerfaf28c3 independently qualified TASK-013's peer evidence with no correction
and cleared its native resource boundary. That is not TASK-013 integration/task
acceptance; its gaps/capabilities remain unchanged.

Fresh arm64-preflight passes actual external IPv4/IPv6/DNS denials, traced
loopback grandchild and intentional audit-rejection controls without any native
client. Then native-initial PASSES actual version0.80.6, help and a fresh completed
fixed print turn, one local provider request/no rejects and actual provider-port
trace. Source-verified PI_OFFLINE/PI_SKIP_VERSION_CHECK are fixture-only. Own
models.json uses a documented local provider/dummy key. All165 root packaged JS
module hashes match the verified tar source before/after each command. The only
native transcript is generated synthetic v3 header/model/thinking-level controls
plus user/assistant records. No TUI/extension/lifecycle/receipt/history-resume
support is claimed. All owned containers are removed; no inference resources
beyond the fixed mock provider are used.

## Additional source boundaries to test

SessionManager.branch/resetLeaf can change the active leaf in memory WITHOUT
appending bytes. A live file's last record cannot identify its selected branch.
The private codec will require an explicit verified leaf input (or a qualified
cold-resume/own-import leaf), preserve graph identity and refuse divergent cursor
lineage; do not silently borrow physical-tail selection for a live session.

Concrete receipt options remain limited: ordinary pi.sendUserMessage is void
and does not expose its async result. Input/agent events and hasPendingMessages
are global observations, not a uniquely correlated native receipt. Fresh
replacement-context sendUserMessage returns a promise but exists only after an
actual session replacement; replacing/resuming merely to deliver is forbidden.
The underlying SDK AgentSession has an async method, but private internal access
is not an approved TUI transport. Until an actual supported admission point is
proved, no successful-call/await-void test may return accepted, retry or fall back
from an ambiguous native attempt. Native fixture probes may verify the delay/
error boundaries and stale-instance guards without claiming receipt support.

## Actual lifecycle counterexample: reload does not revoke the old Pi API

`native-lifecycle` is FAILED: normal project-trust prompt was not answered, no
extension event/provider call occurred, bounded controller force-killed its own
TUI. No lifecycle claim follows. Exact script c4efec9f... retained separately.

`native-lifecycle2` answers only the generated workspace's REAL native dialog:
two down-arrow actions select 'Trust (this session only)', the controller checks
that visible selection, then Enter confirms. No trust file/flag/policy response
is injected. Real extension loads; same TUI PID56/birth21287825 runs native
startup A -> new B -> resume A -> reload A -> quit. Four factory epochs and
start reasons startup/new/resume/reload differ; all current getter calls work.
Shutdown reasons new/resume/reload/quit are actually observed. Two fixed model
requests, no provider rejects; TUI exits0/no force and container is removed.

The overall probe is **FAILED**, because the hypothesized per-extension stale
oracle is false across reload. Genuine old handlers freeze their original
ID/file/epoch before waiting on a gate (gate contains no identity). After A2,
old A1 and B `pi.getSessionName()` calls throw the native stale error. After A3
reload, the old A2 API **does not throw**, despite a new factory epoch/start and
observed old shutdown. This is not an error-string classification issue:
nativeGuardThrew=false and nativeGuardStale=false. All gates actually released.
No send/stop/register/writer-death action is inferred from any result.

Exact source explains the boundary: AgentSession.dispose invalidates its runner,
whereas AgentSession.reload at line2544 emits old shutdown, reloads resources
and builds the new runtime without invalidating the old runner first. The
read-only getter therefore cannot alone attest old extension generation across
all lifecycle transitions. Native error wording/docs mentioning reload do not
override the counterexample. It may reflect continued AgentSession/backend
lifetime; it is not authority for replacing/cleaning a newer extension owner.
No claim is made that a delayed old send was executed or safely admitted.

The negative run retains full mandatory child audit/denial/positive controls;
all165 root JS digests still match. It fails before the outer final explicit
provider-port correlation assertion, which remains unexecuted for this run.
Provider records and loopback syscall metadata are present; do not relabel the
whole native run as passing acceptance. Exact scriptccfe49e8... and raw outputs
are retained. This is a concrete limitation, not a reason to relax shared guards
or rewrite a native runtime. Continue independent private history/admission
investigation; public Pi capabilities remain empty.

## Separate bounded negative diagnostic for independent falsification

Manager requested a separate expected-negative diagnostic, not relabeling the
failed lifecycle probe. `native-reload-diagnostic` PASSES exactly that diagnostic:
same native startup/new/resume/reload/quit sequence, frozen old A1/B getters throw
stale and frozen A2 getter remains callable after reload/new factory. Current
getters work in all four epochs. Normal session-only trust is selected through
the real UI, TUI exits0/no force, three actual gated callbacks finish. No stale
send or other side-effect action is executed.

Unlike the original failed assertion run, this script records provider port42149
and completes the final actual provider-port correlation, two fixed requests/no
rejects, full child egress audit/positive prechecks and165 JS digest checks.
Private image/source remain71f4d2/a65334f; no host mount, fresh HOME/PID/network
namespace, fixed provider only. Container is removed and no native work remains.
Exact script SHA256b23dbe842fc82e87b50554c41ddd836bb8df2179add009a4c70bc2f3fb1feab6.
Reproduce from works/ with run-native-probe.py native-reload-diagnostic-exact.py
UNIQUE_DEST. Original failed scripts/results remain byte-for-byte preserved.

This confirms a negative read-only guard boundary; it is NOT lifecycle, native
writer/exclusive owner, delivery receipt, or adapter acceptance. No authority
proposal/common/public capability is implemented. Original reviewer/1 is asked
to independently inspect/replay/attempt falsification before any integration.
Private Pi history code is a separate UNVERIFIED working draft, not part of this
native image or diagnostic checkpoint's claims.

## Private history component checkpoint 1c8cc22

Private package codec `works/src/git_harness/harnesses/pi/history.py` SHA256
611b5d20911909335186c40c650eb3615856713855a369644bdabc3b5f181158 is committed
at1c8cc2205205e2dd98d40dbb292f90b27702d9cc. MIT upstream adaptation notices
are retained. It strictly decodes pinned0.80.6/v3 JSONL with an explicit verified
leaf, selected parent lineage, complete linked tool pairs and stable raw-prefix/
branch cursors. It preserves repeated text, inline images and selected compaction
archive history, and reports omitted private/context metadata. It refuses
divergent prefixes/branches, malformed graphs, foreign sessions and ambiguous
input. Incomplete tool origins withhold the selected tail. Serialization creates
fresh linked native IDs in memory; no active-file write/storage/liveness or
public adapter integration is implemented. Explicit leaf=None means empty branch,
not an inferred native file tail. Live leaf moves can occur without file writes.

Latest macOS Python3.12.13 verification:78 focused tests;1295 full portable
passes, zero skips, one deliberate native deselection; actual branch coverage
86.50088809946715%. Ruff check/format, uv build and29 installed distribution
checks pass (`history-safe-number-*`). Wheel module bytes match611b5d.
`history-linux-verify.py HEAD` archived exact1c8cc22 source and independently
passes1295 portable checks/Ruff under LinuxARM Python3.12.12, actual branch
86.76731793960924%; no native invocations, no mounts/network; image/source archive
and container removal are in `history-linux/report.json`. Earlier intermediate
logs are retained and do not represent the final module.

`native-history-hardened-exact.py` SHA256
2c51ef175c7bf22fc9949a9d0f8128c07640e85d0a926d265365e595cd432822
passes with exact611b5d module overlay on image71f4d2/base sourcea65334f, not
a rebuilt latest-tree image. Run from works/: `uv run --locked python
../probes/TASK-014/run-native-probe.py native-history-hardened-exact.py UNIQUE_DEST
--python /workspace/works/.venv/bin/python`. Native public SessionManager SDK
opens generated cold histories and supplies actual leaf/branch; reads preserve
those file bytes and cause no model call in this fixture. Actual print resumes
rich9-event and summary7-event histories; each keeps native prefix/SID and yields
exactly2 new events with repeat-cursor0. Fixed provider sees repeated text,3
images, distinct colliding-source tool pairs and summary context boundary.
Both ±9007199254740991 argument values survive actual SDK/provider unchanged.
Two fixed provider requests/no rejects, actual port38099 syscall correlation,
mandatory real denial/positive grandchild checks and all165 root JS hashes pass.
No user/native shared state, no mounts/external network, own container removed.

Original `native-history-exact.py` SHA256
3b2743571459b300546d92af614c072c59d5418ef503c772f02e1d2e15cc2b88
proves the earlier fceed824 module. Sanitized rich/summary fixtures and manifests
retain that provenance, not a retroactive611b5d label. Header cwd normalization
and exact native SDK cold leaf are recorded. `native-number-diagnostic-exact.py`
SHA2561389fb492fec41e0f53badbef3a9bb07454892d0c19f74908710a3cc8f8c540c
uses that original module to demonstrate native SDK rounding9007199254740993
to9007199254740992 without changing tested file bytes or adding inference calls.
The final codec therefore rejects integers outside the JavaScript safe range
in tool arguments on decode and serialize; this is a qualified compatible
subset, not universal numeric/history support. All original raw results remain
unchanged.

This is a verified private component, not TASK-014 acceptance. Reload authority,
positive per-request admission, lifecycle mutation, socket/nested integration
and full Harness methods remain open. Public Pi capabilities remain empty.

## Native current-instance admission counterexample

`native-admission-exact.py` SHA256
cef6a92355441c698b0791993eee702ad0efe986fce4dce8c3094bcf0f26526f
is generated by prepare-admission-native.py from the qualified reload diagnostic
framework, with recorder-admission.ts and pty-admission-controller.py retained.
Run from works/: `uv run --locked python ../probes/TASK-014/run-native-probe.py
native-admission-exact.py UNIQUE_DEST`. Image/source remain71f4d2/a65334f;
no latest product overlay is used. `native-admission-final` PASSES.

Normal native session-only project trust is selected through the actual UI.
While first fixed provider request is held, the CURRENT extension invokes public
pi.sendUserMessage once with deliverAs followUp. A normal async input hook holds
that exact message before queue insertion. Actual input event source=extension.
The public call returns undefined while pending=false/idle=false and provider
count remains1. Recorder reports only uncertain, never accepted. Releasing input
permits native pending=true while provider remains1; only then the controller
releases the first fixed turn. A second fixed request includes the exact literal
`/gh-should-not-execute TASK014_QUEUED_FOLLOWUP`; its registered native command is
never executed. This agrees with pinned source expandPromptTemplates:false.
Global pending is an observation of this controlled single-message fixture,
NOT a correlated per-request admission receipt in a general extension/session.

One epoch/PID/SID throughout; no stale API, replacement, socket/service startup,
retry/fallback or owner mutation. Actual provider port43361 trace correlation,
two fixed calls/no rejects, mandatory real external-denial/positive grandchild
checks and165 pinned JS digests pass. Normal /quit exits0/no force; own container
removed. No model inference resources used. This establishes the void-return
gap and bounded follow-up/literal semantics, not positive delivery acceptance.
Socket, idle admission, lifecycle authority, nested discovery and full adapter
remain unproved. Public capabilities stay empty.

Initial run `native-admission` also passes the same assertions, but retained an
inherited reload-diagnostic scope string; its bytes/results are preserved with
`native-admission-initial-exact.py` SHA5b935096234fd2bd9cdebcfa1a60c79d57ae9cb5f99b91792797bd336efc9431.
The separate final run corrects only that descriptive scope string; it does not
retroactively relabel initial evidence. Both own containers were removed.

## Review R1 correction, product39a821b

Formal reviewer finding2d47234 identifies valid literal native IDs colliding with
generated source-scoped names. Confirmed; correction committed separately at
39a821b66967f02e1f1128bd97255d613ef94aef. Module SHA256
b69f32cec05ccd6c7b42b46522434429236bd78fa120e912aa40e3e1912d3291.
All unique valid literal names are reserved before allocation. Generated names
are assigned deterministically in input order and must be unused across the
whole namespace, with bounded-length numeric fallback when necessary. Call and
result retain the same allocated name; existing per-event rename loss accounting
compares final name with original ID. No decoder/common/public contract change.

Regression holds four concurrent source-scoped tool pairs open, covering both
literal-before/after source order, the exact generated-versus-literal collision
and an additional literal first-fallback collision. It verifies four distinct
IDs, exact result links, max64-byte ASCII names and decode roundtrip with
arguments/result content retained.80 focused tests pass. The original reviewer's
unchanged exact repro now emits3 unique IDs and own decode accepts; output is
history-correction-repro.log. All prior failure evidence remains unchanged.

MacOS Python3.12.13:1297 portable passes, one deliberate native deselection,
actual branch86.53675819309123%; Ruff check/format, uv build and29 installed
distribution checks pass (history-correction-*). Product source remained fixed
during all checks. No native rerun is claimed for39a821b; earlier exact native
artifacts bind their original modules and are not relabeled. This correction
needs independent component re-review, not full TASK-014 acceptance.

Exact39a821b LinuxARM Python3.12.12 verification also passes1297 portable
tests/Ruff, actual branch86.80248007085916%. Reproduce from works/: `uv run
--locked python ../probes/TASK-014/history-correction-linux-verify.py
39a821b66967f02e1f1128bd97255d613ef94aef` (fresh evidence destination required).
Image91efc293/source archive4c7b271d..., no network/mounts/native invocations;
container removed. Exact commands/runtime/source hashes in
history-correction-linux/report.json and commands.json.

## Remaining discovery source boundary

While original reviewer owns corrected-component native replay, source-only
discovery inspection is recorded in discovery-source.json with exact0.80.6 file
hashes. Actual resource-loader delegates package resolution; package-manager
uses cwd/.pi for project extensions and project-trust gating. Its ancestor skill
search is separate and does not prove ancestor extension loading. Loader accepts
symlink extension entries, and docs describe explicit -e as a temporary CLI
resource, with auto-discovered paths recommended for reload. Native initial
project discovery is observed; nested role no-link, explicit -e and symlink
behavior remain untested. No nested acceptance/configuration behavior is claimed.
No product code or native execution accompanies this source-only observation.

## Remaining acceptance map after independent component re-review

Reviewer e700e83 independently resolves R1 at39a821b/0825df7, including corrected
module native replay. This is private codec subset verification only.

| Acceptance area | Verified boundary | Remaining requirement |
| --- | --- | --- |
| Lifecycle/reload | Normal native startup/new/resume/reload/quit observed; negative reload counterexample independently reproduced | Safe owner activation/reload cleanup and logical-writer lifetime authority |
| Unix socket/owner | No native socket claim yet | In-extension endpoint modes, bounded framing, expected IDs, peer binding, owned close/reuse, authenticated owner contract |
| Follow-up/admission | Current public void return precedes queue; controlled busy follow-up/literal text observed | Positive correlated receipt, idle/busy failure semantics; never infer accepted from void/global pending |
| History/resume | Independent private codec plus actual SDK cold leaf/import/print resume | Guarded storage/native metadata, live leaf provenance and exclusive writer safety; common Harness integration |
| Nested discovery | Pinned source actual-cwd paths/symlink/-e documented; native root discovery | Actual nested no-link/link/explicit-extension observations/config install |
| Public adapter | Empty capability set/unsupported preserved | All common Harness methods and verified register/check/message/run/stop integration |

Guarded history storage is not the next justified product step: native branch()
and resetLeaf() can change the live leaf without writing a JSONL record; the
public cold SDK leaf is not a live-writer witness. No exclusive writer/activation
proof is established, so filesystem snapshots/getter success cannot authorize
active import, MissingHistory, owner replacement or cleanup. No common relaxation
or cold storage facade claiming live safety is proposed.

Next bounded step within existing FEATURE-010/TASK-014 scope: probe-only readonly
Unix server inside CURRENT native extension, using builtin node:net, no daemon,
no inference/send/register. Prepared native-socket.py/recorder-socket.ts test
0700 parent/0600 endpoint, bounded4096-byte canonical LF frames/timeouts, exact
expected fixture agent/session IDs and caller-observed SO_PEERCRED PID/UID/GID/
process birth, malformed/foreign requests and normal owned quit. These files are
UNVERIFIED preparation at this point. This tests a socket foundation, not sender
authentication, Core agent_id, writer exclusivity, reload or replacement authority.
No synthetic current owner label is read by an old callback. Reviewer native
resource is explicitly clear; one such zero-provider run is the next native
experiment. Keep existing audit/denial/provenance requirements and fail closed.

## One bounded readonly Unix endpoint result

Manager authorized exactly the scoped current-extension probe.
`native-socket-exact.py` SHA256
34ba93d9e13a94cb5fce5c047393ed6a589590d1bebad24273fc543da3afcc24
PASSES in native-socket/. Reproduce from works/: `uv run --locked python
../probes/TASK-014/run-native-probe.py native-socket-exact.py UNIQUE_DEST`.
Prepared draft4f0f154 remains in Git; exact run additionally waits for TUI-ready
settling and asserts socket/parent UID. No product module overlay is present.
Image71f4d2/sourcea65334f, exact entry/Node/addon and165 root JS hashes pass.
No mounts/external network, fresh private HOME/PID namespace and unchanged
mandatory denial/positive-grandchild audit controls precede native roots.

Real Pi TUI PID56 (controller55) loads own current project extension after normal
session-only trust UI. In-extension builtin node:net listens under mkdtemp0700
parent, endpoint0600, both UID checked. Two correct fixture-agent/SID/challenge
requests get observed, two wrong expected identities get unknown with no native
readonly call. Kernel SO_PEERCRED PID/UID/GID matches independently spawned TUI;
/proc native birth remains exact around every request. Six negative cases
(duplicate keys, malformed JSON, multiple frames,4097 bytes, partial-frame
700ms timeout, invalid UTF8) yield no response/action. Exactly two readonly
getter calls occur. Canonical one-LF JSON is a probe framing rule, not a public
protocol decision. Actual syscall trace has10 AF_UNIX connects from controller55
to the exact endpoint; this is socket traffic evidence, not a provider-port
claim. Zero provider requests/rejections. Normal /quit exits0/no force; endpoint
absence is asserted after quit and own container removed.

Qualification: fixture agent_id is a fresh local epoch, NOT an authenticated
registered Core owner. Kernel credentials bind this connected endpoint to the
known process in the private PID namespace, not to logical writer exclusivity
or sender authorization. No challenge replay attack/authenticated server claim
beyond exact request echo; no reload/replacement/socket-path swap/reuse,
cross-UID/macOS or stale callback authority tested. Parent rmdir is attempted
on owned server-close, but parent removal is not independently asserted.
No after-quit connect/no-autostart experiment was run; only socket absence was
asserted and the probe never starts a daemon. Current-instance readonly getter
success cannot repair the independent reload counterexample. No send/register/
stop/import/native-session mutation action or product/common/capability edit.

This completes one bounded foundation observation, not full socket/owner or
TASK-014 acceptance. No further native loop is launched at this boundary.
Guarded storage remains blocked on live leaf/writer provenance; positive receipt
and authenticated lifecycle/owner integration remain open as mapped above.

## Finite nested discovery: four launches, preserved controller failure

Manager limited scope to two generated nested role/instance directories, default
versus explicit -e, at most4 TUI launches. Exactly4 were used across2 disposable
containers. No symlink/config/product/common/socket/send/register experiment.
Both roots use the same generated root extension bytes9a2d22a9... at
/tmp/task014/work/.pi/extensions/git-harness.ts. Remaining three cases share
one private fixture HOME sequentially; this is not four independent HOME tests.

| Generated launch cwd suffix | Loading | Observation | Normal quit |
| --- | --- | --- | --- |
| agents/developer/1 | default | Idle TUI, no factory recorded; initial controller failed readiness | FAILED: bounded timeout, child killed/removal |
| agents/developer/1 | -e root extension | Exact root path/hash, nested cwd/context cwd, nativePID24/birth21641018, one factory/start/quit | PASS0/no force |
| agents/reviewer/2 | default | No extension callbacks during5.014s after rendered startup readiness; nativePID44/birth21641667 | PASS0/no force |
| agents/reviewer/2 | -e root extension | Exact root path/hash, nested cwd/context cwd, nativePID64/birth21642326, one factory/start/quit | PASS0/no force |

The first run FAILED. Exact native-discovery-exact.py SHA256
71a5f6463ed6bebcbf0109deec817b70d7e8d10d56a8ff28e5be127933e201ce
incorrectly searched raw bytes for 'pi v0.80.6'; actual ANSI formatting separates
'pi' from ' v0.80.6'. TUI reached the correct idle nested cwd with no factory,
but the controller never issued /quit, hit its55s loop bound and force-killed
child24. Birth/final startup-period oracle was not reached. All raw failed
outputs and generator/controller exact snapshots are retained, not relabeled
passing. Full child audit,165 JS digest and provider0 checks completed; container
removed. This does not satisfy that case's normal-quit acceptance requirement.

Corrected native-discovery-remaining-exact.py SHA256
e8f4270e5727ad72c22996a756757064efb57078a38b9d9d54418a080e58b544
normalizes rendered ANSI text and runs ONLY the remaining3 cases, never retries
the first case. native-discovery-remaining/ PASSES its3-case assertions. Explicit
loads observe5.026s/5.094s after ready before quit. Factories report actual
import.meta.url realpath, loaded-file SHA, process.cwd/native context cwd,
/proc birth and native session ID, independently matched to controller childPID
and birth. Default reviewer/2 has no callbacks; absence is a bounded observation,
not a proof of every future lifecycle/discovery behavior. No nested local .pi
is created before/after the passing cases. Two explicit cases record startup
and session_shutdown(reason=quit), with no owned resource cleanup action needed.

No trust dialog appeared in these four generated nested cases; controller would
select normal session-only trust if presented. No trust store/flags/policy was
seeded or bypassed. Explicit CLI resources load by the documented native -e
mechanism; these results do not establish project trust or automatic inheritance.

All runs retain exact Pi0.80.6/Node22.19 entry/addon/165 root JS provenance and
reviewed trace foundation; image71f4d2/base sourcea65334f is not the latest tree.
Mandatory positive traced-grandchild and actual IPv4/IPv6/DNS-denial preflight
apply per native root, full child metadata egress auditing passes. No observed
provider traffic; zero calls/rejections. Actual native commands are four TUI
roots (no extra version/help roots). Fresh private containers have no mounts or
external network. Both own containers removed. discovery-manifest.json binds
exact scripts/controller/extension, launch count and removal. Product tests are
not rerun for probe-only changes. Root LICENSE remains unchanged by developer.

### Reproduce and explicitly load from nested launch directories

From repository works/, each immutable probe uses:
`uv run --locked python ../probes/TASK-014/run-native-probe.py SCRIPT UNIQUE_DEST`.
Original SCRIPT=native-discovery-exact.py is the preserved failed first attempt;
corrected SCRIPT=native-discovery-remaining-exact.py covers ONLY the remaining
three cases. Their combined native launch count is4. Original failure must not
be reported as a successful reproduction. Current finite authorization is now
exhausted; no fifth native launch is performed.

For this verified0.80.6 loading behavior, start in the intended nested directory
and explicitly name the root-local extension: `pi -e
/absolute/project/.pi/extensions/git-harness.ts`. For the generated offline
fixture, commands additionally use --offline --provider fixture --model test and
the prepared private models.json; those are test configuration, not installed
product defaults. This preserves the nested cwd rather than changing to project
root. Do not assume ancestor .pi/extensions auto-discovery from nested roles.
Explicit -e is temporary CLI loading: reload/persistent installation, symlink
behavior, arbitrary projects/platforms and configure integration remain untested.

This is qualified discovery evidence, not an accepted full four-case test or
full TASK-014. First default case lacks normal quit. No owner, active writer,
positive receipt, live leaf or storage authority follows. Prior independently
verified private codec/socket and negative reload verdicts remain unchanged.
All own native work ended; resource CLEAR for manager/reviewer coordination.
