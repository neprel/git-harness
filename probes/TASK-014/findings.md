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
