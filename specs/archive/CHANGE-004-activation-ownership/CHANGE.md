# CHANGE-004: Exact activation ownership for long-lived native processes

Status: completed; accepted implementation synchronized into current specifications.
Manager: manager/1. Assessment: TASK-022. Shared implementation: TASK-023. Native integration: TASK-013, TASK-014. Date: 2026-11-28.
This approved change supplements current requirements only in its explicit scope.
Current specifications will be synchronized after related tasks are accepted.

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
assessment and D1-D4 findings remain authoritative history. This revision subsequently passed source-only review and received owner approval
as recorded below; earlier rejected versions remain in Git and review history.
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

Owner clarified shared target/from path completion in FEATURE-002 R1. Existing
runtime inspection locates the same canonical registration and consumes only its
exact descriptor-keyed validated captured context; caller path spelling does not
rewrite that runtime's launch identity. Missing proof stays unknown, not repaired
from a ledger. New runtime discovery/launch retains its requested launch rules;
predecessor context is separate. This clarifies reference resolution, without a
new persisted field or weaker owner/tuple verification.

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
   Later native availability and automatic actions must independently verify
   their exact binding. Explicit user trigger stop is separately preserved below.

The target lock serializes Core mutations and trigger registration; current
read-only check does not take that lock. Neither path freezes native transitions. Registration linearizes its native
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

### Durable intent compare-and-publish and recovery

Intent schema version1 contains: canonical target/launch identity; local boot,
namespace and process identity; harness/SID/activation; fresh transaction ID;
exact BoundOwner and responder identity; predecessor descriptor digest (or
explicit absent sentinel) AND predecessor owner-proof digest; complete proposed
descriptor digest/content and proposed proof digest/content; and terminal phase.
Proof digests above are over the canonical, validated descriptor-keyed owner
entry (including its boot/enrollment binding), NOT the entire owners.json map.
Validate the enclosing proof-file schema/version separately. Staging another
entry leaves the predecessor entry digest unchanged; changes to that exact
entry fail comparison. Descriptor digests cover the complete canonical descriptor.
Equality includes transaction, target, responder and the full owner tuple. Local
proof/intent files have owner-only permissions, finite size and no credentials.

Under the target lock EVERY retry first compares current descriptor/proof with:
(a) the exact predecessor pair, or (b) the exact proposed successor pair bound
to that transaction. Any other pair conflicts without modifying data, native
IDs/endpoints, pending tuple or label. Partial/malformed/foreign intent state
is uncertain; never repair it by guessing. A changed native SID is not permission
to reassign an existing intent.

The two-file commit is not a multi-file or native transaction. Persist/fsync the
intent first, then atomically replace owners.json retaining the predecessor's
proof plus the proposed successor proof. Finally atomically replace agent.json;
THAT descriptor replacement is the durable publication point. Directory fsyncs
and the existing boot/digest discipline must be included. Enrollment verification
immediately before publication is the native observation point, not an assertion
of multi-file atomicity. No native acknowledgement is itself descriptor commit.

| Durable state after interruption | Recovery under target lock |
|---|---|
| Intent, predecessor descriptor/proof, no successor proof | Verify/resume SAME enrollment; current required before publish; unknown blocks |
| Intent, predecessor descriptor, predecessor+successor proofs | Enrollment may have succeeded; same tuple verification before descriptor CAS; unknown blocks |
| Intent and exact successor descriptor/proof | Commit recognized even if helper reply/phase write was lost; no second enrollment/label |
| Exact committed successor, intent already removed | Repeated init fast path below; ordinary later activation uses a fresh intent only after normal guards |
| Any descriptor/proof outside predecessor/successor pairs | Conflict/uncertain; do not overwrite or retire another transaction |

For the SAME activation with an already committed descriptor/enrollment, repeated
init freshly verifies that exact existing binding and returns its existing label;
it creates no new enrollment. Duplicate enroll requests with identical tuple
are idempotent. Each acknowledgement must match a fresh request challenge as well
as transaction/tuple; replayed response bytes cannot authorize a new request.
Retired/unknown existing bindings cannot make repeated init report current.

An exact committed successor proves intent completion from durable descriptor
and proof, without needing a lost helper reply or a still-current native view.
Mark committed durably, then retire/unlink the intent with directory fsync only
while the same successor pair remains. Keep sufficient committed enrollment
identity in the owner proof for future verification/repeated init. A crash before
or after unlink is idempotent: a reappearing intent recognizes that same commit.
Retirement is local mutation recovery, never a side effect of read-only verify.

An uncommitted enrolled activation that is positively retired (or whose exact OS
process is verified dead) can be aborted ONLY while the exact predecessor pair
remains. Persist an aborted phase, remove only the uncommitted successor proof
while retaining predecessor proof, then retire the intent with fsync. Each step
is idempotent for that exact transaction. A fresh transaction never reuses its
token/label. Native state remains retired; local abort does not reactivate it.
Unknown native state or uncertain death retains the one intent and blocks; user
stop of triggers alone cannot justify abort. Do not remove native paths/state to
force recovery. Logical writer exclusions remain independent of process death.

### Automatic cleanup versus explicit user stop

Automatic callbacks use the captured exact BoundOwner, compare it with the
current descriptor under the target lock, and verify that exact enrollment as
current or positively revoked for cleanup. They signal only that owner's
verified worker PID/birth records. A delayed callback after replacement fails
owner comparison and signals nothing. Native uncertainty cannot give a callback
new authority or a newer label.

Explicit user `stop` retains FEATURE-002 R5's existing target/selector and verified
worker contract. It does NOT need native endpoint availability or an activation
response to stop a positively verified selected worker. It remains usable when
native proof is unknown. It neither establishes activation revocation nor allows
same-process replacement on that basis. Existing record/owner rechecks before
signaling still apply; this is not permission to kill an unverified process.

Neither caller class gains native socket/path deletion authority. Preserve the
existing rule permitting only verified-obsolete runtime metadata cleanup and
never deleting an active socket; unknown is insufficient. Native integration
cleanup of its own endpoint remains separately scoped and proved.

### Read-only check and trigger creation

Check creates/opens no mutation lock or runtime file and repairs no intent. Use
at most TWO coherent snapshot attempts within its one total budget: read a
complete descriptor and matching owner proof, obtain an exact-binding native
result, then re-read both descriptor and matching proof and compare their
digests. A changed pair discards the native result and permits one retry. Do not
combine a new label with an old native response. A stable pair can report the
bounded observation, never a continuing availability guarantee.

If both attempts change or the budget/proof is uncertain, report available:null,
status:unknown and exit5 for the last complete captured descriptor with native
availability unknown; do not attach a native result from another pair. If no complete valid descriptor was captured before timeout/instability, return
the standard CLI error uncertain_snapshot, exit5, diagnostic on stderr and no
check report on stdout (including --json); never fabricate an owner label. Existing
stable malformed-descriptor validation errors remain unchanged. Worker/history
fields are separate bounded diagnostic snapshots, not authorization under the
reported native binding. They must not infer native activity or repair files.

Trigger creation holds the target lock, re-reads exact descriptor/owner and
verifies its current native binding before publishing/starting an owned worker.
That is its activation observation point. A later native transition can make the
worker stale; EVERY delivery still needs fresh exact expected-owner checking,
and unknown/refusal never admits a message. The registration old-trigger barrier
requires cleanup before a later owner can supersede it. Explicit user stop can
clean verified workers during native uncertainty without revoking activation.

Delivery is excluded from this contract's authority extension. A future native
send must bind actual admission to the exact owner at a defined native operation
point and return a real receipt; otherwise it stays unsupported/uncertain with
no retry. View revocation cannot authorize history import/write or launch.

## D3: Native state lifetime and initial support boundary

Owner clarified OpenCode root-family behavior in FEATURE-009 R1: viewing a
verified descendant preserves the main/root activation and Core label, and
messages still address that root. Only a verified switch to another root (or
existing end/unknown conditions) changes eligibility. No child is independently
enrolled. The adapter's effective activation scope follows that verified root;
all exact-binding, never-reused-token and unknown-state rules remain. No new
Core field or protocol is introduced.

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

Current FEATURE-002/003/005/006 plus this owner-approved change define the
requirements in its explicit scope. TASK-023 may implement that scope; existing
behavior remains required for adapters without the verified optional capability.
Sync current specs and archive after all related implementation tasks are
independently accepted.

## Independent review history

- TASK-022 round1 at6b98061: accepted negative assessmentef40046; D1-D4 unresolved.
- Reviewer/1 round2 atdd7932d: policy choice now concrete, further contract
  revisions required. Explicit user stop/callback cleanup, durable-intent
  completion/recovery and read-only snapshot consistency need clarification.
  Findings: `probes/TASK-022/round2.md`. No owner or implementation approval;
  original assessment remains preserved and this change remains proposed.

## Review history

TASK-022 initial assessment ef40046 rejected the incomplete original model.
Round2 23450e0 required R2.1 explicit-user stop preservation, R2.2 complete intent
CAS/retirement rules and R2.3 read-only snapshot semantics. This revision
addresses those requirements for another source-only review; no approval implied.

Reviewer/1 round3 reviewed0c9242f plus clarificationscfdc94a: prior design blockers
resolved; narrow policy and conditional neutral contract ready for owner decision.
Assessment: `probes/TASK-022/round3.md`. This is not owner approval, implementation
authorization or native capability acceptance. All adapter provenance/race/
durability/resource gates remain; current specs/guards stay authoritative and
this change remains proposed pending explicit owner decision.

## Owner approval

Owner confirmed “confirm, go” after the concise explanation that registration
may switch inside the same native process only after proving the old interactive
activation ended, even if its backend remains running, while uncertainty blocks
switching and history writer protections remain unchanged. This approves the
reviewed policy and conditional contract (`0c9242f`/`cfdc94a`, independent readiness
`e7d6fae`) for scoped implementation. It grants no native capability acceptance
or waiver of provenance, enrollment, recovery, race or resource proof gates.

Manager assigns TASK-023 for the neutral common foundation first. Native
integration resumes under TASK-013/TASK-014 after foundation acceptance and
separate concrete scopes. Earlier negative/pending assessments describe the proposal review lifecycle;
this explicit approval is the current authorization status.

## Completion — manager/1, 2026-11-30

TASK-014 independently accepted434aad5; related accepted TASK-013/023 history is
preserved. Current FEATURE-002/003/006/010 and implementation plan are synchronized.
The exact approved delta is complete; historical proposals, rejected findings and
review records remain below their original headings. No broader native platform, route or release acceptance follows from archiving.


## Completion synchronization review — reviewer/1, 2026-11-30

PASS exact717c549 documentation synchronization/archive. Independently compared
both archived changes against434aad5 originals: all prior bodies/approvals/reviews
are unchanged apart from current status and appended completion. CHANGE009 R1
remains withdrawn/unimplemented; WriteHistoryRequest unchanged. Current003R5
transfers approved004 contract with current configured-file naming and accepted
OpenCode optional/Pi legacy scope; no new common interface, owner approval or
native capability is inferred. Current002/006/010 and plan preserve required
writer/stale-callback/uncertainty guards and qualified TASK014 acceptance.

TASK027 assignment is source-only official Channels/native/mock feasibility;
implementation/material changes and native/model execution are not authorized.
TASK015 dependency preserves owner's Channels-primary requirement and accepted
Claude fallback; current12routes unchanged. Proposed026/CHANGE010 still need
owner approval. Maintained Markdown links resolve; task history preserved.
One editorial note to manager: coordination's accepted developer-task enumeration
still omits014 although current-work/table correctly mark it accepted; update that
list for consistency. No requirement/approval/history-loss or scope blocker found.
No product edits, tests, native/model work or new artifact required by this review.
