# CHANGE-004: Exact activation ownership for long-lived native processes

Status: proposed; independent design assessment and owner approval pending.
Manager: manager/1. Related assessment: TASK-022. Date: 2026-11-28.
No current requirement or common implementation is changed by this proposal.

## Problem and evidence

The common registration guard rejects a different runtime while the previous OS
process is alive. Verified native clients can change sessions or reload an
extension inside one process. Process birth alone cannot distinguish those
activations. Reusing a current descriptor for an old callback is unsafe.

TASK-021 independently falsified the Codex inode witness; it remains rejected.
The newer OpenCode peer-bound control has independently verified exact-witness
current/revoked/unknown responses and immutable old callbacks, including kernel
peer identity and on-wire mismatch refusals. It does not implement Core owner
binding or atomic lifecycle mutations. Pi independently demonstrates that its
native stale-extension guard does not revoke an old getter on reload; its socket
controls prove mechanics with fixture IDs only. These results justify assessing
a different contract, not claiming an implementation is already safe.

Evidence: probes/TASK-013/peer-bound-review/review.md;
probes/TASK-014/reload-review/review.md;
probes/TASK-014/socket-review/review.md;
probes/TASK-014/codec-review/round2/review.md;
tasks/done/manager/TASK-021.md. These are repository-relative references.

## Revision after TASK-022 negative assessment

Original proposal6b98061 was not implementable. TASK-022's accepted negative
assessment and D1-D4 findings remain authoritative history. This revision is a
concrete candidate for another source-only review, not an approved contract.
No native adapter currently implements it. Read-only three-state attestation
alone is insufficient; enrollment and recovery ordering are also required.

## D4: Proposed target semantics and owner alternatives

The proposed policy makes a target identify one registered interactive
activation. A different native session may replace that activation inside the
SAME verified native OS process only after its exact predecessor is positively
revoked. The predecessor's logical backend/session may remain alive or busy.
This is an explicit exception to FEATURE-002 R3's prohibition on replacing a
different confirmed live session. It applies to same-SID reentry and different-SID
switches; both require a fresh activation identity and new Core label. Repeated
init for the SAME activation preserves its enrolled Core label.

A second simultaneously current view cannot win by being newer. Distinct-process
replacement while the old process lives is excluded from this first contract.
Unknown after reload, endpoint loss or state loss blocks same-process replacement.
A positive view revocation never proves logical writer inactivity. TASK-009
history/launch exclusions and known-writer records must remain unchanged; retain
former logical writers even when a target's selected native session changes.

Owner alternative: retain current conservative live-session prohibition. That
choice leaves same-process switching unsupported under existing guards. Neither
policy makes Pi's asynchronous void send into a receipt, proves a live history
leaf/writer, or revives the rejected Codex inode witness.

Owner approval of the semantic policy, approval of a precise implementation
contract, and acceptance of native support are three separate decisions. Only a
reviewed safe contract is eligible for the first two; neither advertises support.

## D1: Typed binding and enrollment candidate

Use an optional harness-neutral adapter contract; common code knows no native
client name, path or protocol. Unsupported adapters retain current behavior.

- ActivationKey: canonical target and fixed launch identity, harness, native SID,
  boot/process identity (PID, birth and namespace), and fresh activation token.
  Track separate backend/writer identities independently.
- BoundOwner: ActivationKey plus final Core agent_id and runtime_id. Its equality
  is exact, not a match on SID, PID or supplied label alone.
- Enrollment: fresh transaction ID, BoundOwner and independently verified native
  responder identity. Native enrollment is idempotent for that exact tuple and
  rejects a different tuple for the same activation.
- VerifyResult: current, revoked or unknown for one exact BoundOwner/enrollment.
  It does not enumerate, infer or return a newer owner's binding.

Core must generate the final label under the target lock BEFORE enrollment,
not ask discovery to predict it. A private, bounded, per-target intent records
the exact proposed tuple and prior descriptor digest durably before requesting
native enrollment. New enrollment is accepted only from a verified native
integration invocation with captured ActivationKey and fixed target. Ordinary
manual CLI arguments do not provide this provenance and remain unsupported.

The adapter must independently verify both invocation provenance and responder
identity, including the actual native process; matching JSON fields is not
verification. The exact mechanisms remain adapter proof gates. Linux socket
peer checks are one candidate responder mechanism, not proof of invocation
origin or actual installed extension code. A fixture epoch is never a Core label.

The native integration freezes BoundOwner for its activation upon successful
enrollment. A real shutdown/route callback captures that exact immutable object
before any delay. If it has no enrolled object, it has no cleanup authority. It
must never resolve today's descriptor to invent a binding. The init helper reply
must identify the same transaction and tuple; replay/mismatch fails closed.

## D2: Mutation, crash and trigger ordering candidate

Registration holds the existing canonical target mutation lock throughout:

1. Re-read descriptor/owner and all guards. For same-process replacement require
   positive old BoundOwner revocation; unknown conflicts. Capture the old digest.
2. Require no live OR uncertain old-generation trigger record. Do not kill
   workers as an initialization side effect. The exact old callback may stop its
   own triggers first under the same Core lock; new init can otherwise conflict.
3. Generate/resume the one durable intent; enroll its exact new BoundOwner. A
   failed or ambiguous enrollment leaves the descriptor unchanged and retains
   the intent. Do not invent a second label to bypass an uncertain enrollment.
4. Verify the exact enrollment is current immediately before publishing. This
   verification is the registration operation's native observation point.
   Publish proof then descriptor atomically with existing digest/boot checks.
5. Return success only for the committed tuple. Bound native state can become
   revoked after the observation point, just as an OS process can exit after a
   liveness check. Publication is a snapshot, not a continuing availability grant.
   Every later check/send/stop must independently verify its exact binding.

The target lock orders Core descriptor readers/writers and trigger registration;
it does NOT freeze native transitions. Registration linearizes its native
observation at step4 within the operation. Later native transitions may leave a
stale descriptor, but cannot authorize actions: all actionable consumers must
reverify the exact BoundOwner. A caller must not infer present availability from
init success. This snapshot interpretation must be explicitly accepted by review
and reflected in the approved contract; it cannot be silently assumed in code.

A native transition before step4 fails new-current verification. One after it
may precede descriptor publication; fresh consumers then see revoked/unknown and
refuse. A new activation's competing init waits for the Core lock and must prove
the published predecessor revoked. No captured old callback can act on that new
label. Do not accept cached current proofs for later mutations.

On crash before enrollment, the intent can be resumed only after fresh exact
verification. After enrollment but before descriptor commit, recover the SAME
intent/label or remain blocked. After commit but before helper acknowledgement,
recover by exact descriptor/enrollment equality, not by minting another owner.
Retain uncertain intents; at most one per target. Do not remove active native
paths or unknown bindings to force recovery. Reconcile death through existing
verified OS-death rules. Cancellation must not turn unknown into revoked.

Stop compares the captured BoundOwner with the descriptor under the Core lock,
then verifies current or positively revoked exact enrollment as appropriate for
cleanup. It signals only exact old-owned worker PID/birth records. A delayed
callback after replacement fails owner comparison and signals nothing. Trigger
registration under the same lock prevents stop/start races. Registration's
step2 avoids a new-owner publication before old trigger cleanup is complete.

Delivery is excluded from this contract's authority extension. A future native
send must bind actual admission to the exact owner at a defined native operation
point and return a real receipt; otherwise it stays unsupported/uncertain with
no retry. View revocation cannot authorize history import/write or launch.

## D3: Native state lifetime and initial support boundary

Native state must give each activation a never-reused token. States are current
then irrevocably retired. An enrolled retired binding can answer revoked while
its trusted responder/state exists; it can never become current again. Lost
state, changed peer, missing/rebound endpoint, reload or malformed proof is
unknown. Unknown never permits replacing a live process owner. Bound tombstones
may be forgotten only by losing the ability to prove revocation, not by making
the old token current. Bounded state exhaustion must refuse new enrollment.

First candidate scope is Linux, same native process, route transitions with the
original trusted responder/state retained. Reload/reattachment/state migration
and distinct-process supersession are unsupported until separately proved.
OpenCode's verified route controls are inputs, not an implementation of Core
enrollment. Pi's native getter guard is invalid for reload authority. Claude
and Codex have no established binding mechanism for this contract. No adapter
or platform gains support from this proposal.

## Implementation gates and lifecycle

Before implementation authorization, independent review must accept a precise
ordering, trust boundary, state machine and semantic delta. Adapter provenance,
Core enrollment/recovery, actual native transition races and resource limits
still require scoped implementation/verification tasks after owner approval.
No broad native probe loop is authorized now.

Proof must cover ABA, duplicate/delayed hooks, exact old callbacks, crash at each
intent/enrollment/commit boundary, concurrent views, forged/mixed binding,
endpoint reuse/tampering, absent/unknown proof and old worker cleanup races.
Preserve bounded total deadlines, connections, framing, private permissions and
safe cleanup. Do not patch native clients or bypass trust/auth. Required native
tests retain existing positive audit, network denial and no-inference rules.

Current FEATURE-002/003/005/006 and shared guards remain authoritative. This
change stays pending until independent review and explicit owner decision.
Only explicit owner approval permits scoped implementation. Sync current specs
and archive after all related implementation tasks are independently accepted.

## Independent review history

- TASK-022 round1 at6b98061: accepted negative assessmentef40046; D1-D4 unresolved.
- Reviewer/1 round2 atdd7932d: policy choice now concrete, further contract
  revisions required. Explicit user stop/callback cleanup, durable-intent
  completion/recovery and read-only snapshot consistency need clarification.
  Findings: `probes/TASK-022/round2.md`. No owner or implementation approval;
  original assessment remains preserved and this change remains proposed.
