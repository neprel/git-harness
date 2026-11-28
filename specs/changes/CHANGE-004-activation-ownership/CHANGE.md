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

## Proposed decision

Permit an optional harness-neutral, read-only activation verification contract.
It answers only about an exact immutable expected activation and owner tuple,
with current, revoked or unknown. Absence of this capability preserves existing
OS-process checks and fail-closed behavior. Native mechanics stay in adapters.
No common code may contain client names, native paths or native protocol rules.

A different activation could supersede a registration inside the same verified
OS process only if the old exact activation is positively and irreversibly
revoked, the new exact activation is current, and both are tied to the expected
native process and fixed target. Unknown, lost/replaced endpoints, reload,
process liveness, current session ID, inactivity and arbitrary JSON assertions
cannot supply revocation. A previously revoked activation must never become
current again, even after same-ID resume, reload or endpoint reuse.

This deliberately distinguishes the registered interactive activation from a
logical backend session/writer. Supersession must not authorize history writes,
imports, duplicate launches or claims that a native logical writer has stopped.
All logical writer exclusions and known-writer tracking remain independent.
If this distinction conflicts with current FEATURE-002 live-session wording,
the owner must explicitly approve that semantic change before implementation.

The contract is unusable until the design establishes how init binds its actual
Core agent_id/process/runtime tuple back to the trusted native activation and
how callbacks capture that binding immutably. agent_id remains a public label,
not a security token. A stale callback must not read or borrow a newer label.
A fixture nonce or matching supplied PID is insufficient. Manual discovery
without verified activation provenance stays unsupported.

## Required proof before implementation or advertising support

- Define typed request/result fields, immutable owner binding and proof lifetime;
  authenticate the native responder independently of its response assertions.
- Define registration and stop ordering under existing mutation locks, compare
  expected owners before publication/signals, and resolve check/use races.
  A snapshot cannot be treated as a future lock. State exactly which changes
  can invalidate a result and how final mutation revalidation is performed.
- Establish monotonic old-activation revocation and exact callback/helper
  acknowledgement binding across ABA, same-ID resume, delayed/duplicate hooks,
  hot reload, concurrent views, abrupt death, endpoint/path reuse and tampering.
- Keep backend activity, exclusive history writer checks and trigger ownership
  separate. Preserve no-autostart, bounded probe, no inference and no retry
  after uncertain message admission.
- Bound framing, total deadlines, connections/state retention and cleanup;
  prove normal/crash/reload behavior without deleting another owner's endpoint.
- Record platform/version support and fail closed on unproved platforms.
  Existing Linux UID0 fixture evidence is not a general security/platform claim.

This proposal does not solve Pi's void asynchronous delivery acknowledgement,
Codex's falsified inode witness, Claude lifecycle provenance, or live Pi branch
leaf/writer provenance. No capability is added by approving a design document.

## Lifecycle

TASK-022 is a source/evidence-only independent assessment. A negative verdict is
valid and does not authorize implementation. If the reviewer finds a precise
safe design, present the reviewed decision and unresolved limits to the owner.
Only explicit owner approval permits subsequent scoped implementation tasks.
Update current specifications and archive only after implementation and related
independent task acceptance. Preserve all prior archives and failed evidence.
