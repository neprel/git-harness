# TASK-022 independent activation proposal assessment

Reviewer reviewer/1, 2026-11-28. Exact proposal6b98061eae0c5cfb3d609fde12326820f15a24da.
Assessment complete. CHANGE-004 verdict: **revisions required; no safe design is
established**. Not ready for owner approval of an implementable contract. The
manager's conclusion that current evidence is insufficient for implementation
is correct. Completing/accepting TASK-022 authorizes no implementation and does
not accept CHANGE-004, a capability or any native adapter task.

## Evidence and current implementation

Checked accepted TASK-003/009/021 dependencies, current FEATURE-002/003/005/006
and relevant native specifications; read the proposal and referenced independent
OpenCode/Pi/codec assessments. Inspected current RuntimeOwner, registered_owner,
register/discover/init, delivery verification and stop_workers. Product and
current specifications are unchanged. This review launches no native client,
container, service or model and changes no requirement.

`session.py:369` register holds the canonical target mutation lock, rejects a
different runtime while the stored OS owner is alive, preserves a same runtime's
label, and generates a new label for replacement. New Core agent_id is generated
AFTER discovery and conflict checks (`session.py:465` vicinity), then overrides
the discovered owner label in persisted proof. Proof is written before descriptor
replace, retaining the old descriptor digest until commit. Boot proof wraps the
owner in owners.json; RuntimeOwner itself has agent_id/process/runtime_id.

Delivery holds the target lock, rereads descriptor/owner, calls adapter.probe,
then adapter.send with expected_owner. stop_workers compares expected ownership
under the same lock before verified worker signaling/removal. Those locks do not
serialize native route/extension transitions by themselves. TASK-009's stronger
logical-writer/history/launch guards are a separate safety boundary.

Evidence supports limited useful primitives, not the complete proposed authority:

| Evidence | Establishes | Does not establish |
|---|---|---|
| OpenCode peer controls/faf28c3 | Known native server peer, exact view/token/SID exchange, captured old callbacks and tested ABA/on-wire refusals | Actual Core owner enrollment, atomic mutations, exclusive backend writer |
| Pi reload/69512dc | Old getter remains callable across reload despite a new factory | Old extension revocation or cleanup authority |
| Pi socket/156654a | Native current-instance socket/mode/peer/framing fixture behavior | Authenticated registered Core owner, absolute deadlines/reuse/lifecycle proof |
| Pi codec/e700e83 | Qualified pure history conversion/cold resume subset | Live leaf provenance or native writer safety |
| TASK-021/93831fb | Native unlink failure permits same-inode reacquisition and false old-current | Any valid Codex inode-based acquisition generation |

The optional current/revoked/unknown vocabulary is plausible as an attestation
result. Its read-only nature and explicit unknown default are appropriate. It
is not yet a sufficient authorization protocol for the listed mutations.

## Blocking revisions

### D1 — Define actual Core binding and the trust boundary

The proposal correctly admits this is unsolved. A request that merely includes
expected agent_id/runtime_id and receives them echoed is not binding. Today
the final label does not exist when discover returns; substituting a fixture
nonce for it cannot fix the ordering. Specify who originates the activation,
how Core's final label/owner is enrolled back into that exact activation, what
independently verifies that enrollment, and what immutable object each real
callback/helper captures. Do not let an arbitrary supplied label become authority
or let an old callback resolve today's descriptor after a wait.

Define the complete bound key: canonical target/launch identity, harness/native
SID, actual Core owner, boot/process identity and exact activation identity, with
endpoint/responder provenance where needed. Distinguish registered process from
separate backend/writer process. Explain same-runtime repeated init, manual
unsupported cases, cross-target/cross-harness refusal and foreign/restored proof.
Public agent_id must remain a label. Define the trust model (trusted extension
closure/helper versus untrusted stale/foreign input); do not imply protection
against a fully compromised same-UID native process from0600 modes or PID checks.

An enrollment protocol might require mutation distinct from read-only verify;
the proposal must specify this rather than hiding enrollment/repair in a probe.
Typed request/result fields, version/capability declaration and exact result
binding are absent. Do not overload logical ProbeResult.available with activation
state, because the native backend may remain available after a view is revoked.

### D2 — Specify operation ordering and a safety linearization point

“Revalidate before mutation” is not a complete ordering rule. For example:

1. Core acquires its target lock and verifies A1 revoked/A2 current.
2. Native moves A2 to A3; native code need not take Core's lock.
3. Core publishes A2 or starts/stops/delivers based on the older observation.

Another immediate verify before step3 merely moves that window. Define which
effects need native serialization, conditional execution bound to the expected
activation, or an explicitly acceptable stale snapshot with all later operations
failing safely. The design need not promise a descriptor can never outlive an
exiting process; it MUST identify the authorization point and prove no mutation
or side effect can borrow a newer activation's identity. A read-only reply is
not a lock or permission to perform future arbitrary actions.

Provide an operation table for enrollment/register, repeated init, check/probe,
worker creation/delivery, shutdown sync/stop and endpoint cleanup. Include lock
order relative to history->target, no deadlock when a native event awaits its
Core helper, bounded cancellation and helper lifetime. Preserve run's exact
history pin/known logical writers and stricter cross-harness launch handoff.
No contract may create a duplicate launch or turn a revoked view into native
inactivity/MissingHistory.

Specify crash/timeout recovery at least before/after enrollment acknowledgement,
owner-proof staging and descriptor replace. Preserve old binding until a valid
commit or fail closed; define duplicate retries without reading a new label.
Specify old/new trigger attribution, retirement or preservation and exactly why
a delayed stop cannot select the new owner's workers. Merely mentioning existing
mutation locks leaves these new cross-domain transitions unproved.

### D3 — Define monotonic revocation and proof lifetime

Differentiate state from knowledge: unknown is an inability to attest, not a
native transition or permission. Define whether revoked proof can be cached,
for how long, and what independently makes it irreversible for the FULL bound
activation. A current result is a snapshot and may cease to be current; a revoked
activation must not reactivate under an aliased key. Define retention/GC and
identity non-reuse before claiming permanent revocation with bounded state.

Give explicit cases for same-ID ABA, multiple views, route changes, replacement,
hot reload, normal exit, abrupt death, endpoint close/rebind/path replacement,
boot/process reuse and callback replay. Existing OpenCode old-endpoint loss on
reload is UNKNOWN, so it does not currently meet the proposed live-process
supersession rule. Pi getter success does not supply revocation. Codex's pinned
inode can be reacquired without recycling; TASK-021 remains a decisive rejection.
No adapter is established as implementing the complete contract at this point.

### D4 — Present the live-backend policy as an explicit owner decision

There is a concrete semantic conflict, not merely a possible wording conflict:
FEATURE-002 R3 says not to replace a different confirmed live session in the
same target. Under a view-based interpretation, A's view can be irrevocably
retired while its native logical session/backend remains alive/busy; registering
B would replace the selected target session while A remains live. The OpenCode
concurrent/death evidence directly demonstrates that separation.

Revise the proposal to state the proposed exception/scope and exact affected
requirement definitions. Contrast it with retaining the current conservative
live-session rule; do not present it as something the evidence automatically
authorizes. The owner must decide what a target represents. In particular,
specify same-SID versus different-SID switch, same-process versus distinct-view
processes, simultaneous current views (must not arbitrarily select a winner),
agent label/endpoints and trigger behavior, and how history source conflicts
remain explicit when the former logical session is still active.

Approving a semantic policy in principle must be distinguished from approving
the implementation contract or native support. Do not condition a material
behavior change on the vague “if this conflicts” clause. Current specs and guard
stay authoritative until an explicit reviewed/approved change defines the scope.

## Required next artifact and decision

The current document is a sound problem statement and proof checklist, not a
precise safe design. Revise it with concrete typed bindings/state transitions,
operation/crash ordering, monotonic proof lifetime and exact semantic deltas/
owner alternatives. Identify unimplemented/unsupported adapter cases explicitly.
Only a design with a reasoned safe ordering and bounded unresolved scope is
ready for an owner decision; an unsafe or unproved path remains unsupported.

No new native experiment, common implementation or current-spec edit is required
or authorized by this assessment. Owner approval has not been requested or
granted here. Preserve proposed CHANGE-004 and all failed/qualified evidence;
manager coordinates revisions. TASK-011–014/018 remain incomplete. Root LICENSE
and peer work are preserved.
