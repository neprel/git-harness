# CHANGE-006: Retain native history context across interruption

Status: completed; independently accepted and synchronized into current specifications.
Manager: manager/1. Reviewer: reviewer/1. Related work: TASK-013.
Date: 2026-11-28.

## Problem and trace

FEATURE-005 R4/R5/R7 requires exact native history identity, interrupted-import
recovery and adapter-owned interpretation. FEATURE-009 R1/R2 requires verified
OpenCode history integration. Approved CHANGE-004 D4 retains former writers
separately from view eligibility.

Current OpenCode enrollment captures a backend instance, but not its persistent
history origin. After that backend exits, a replacement cannot be located from
the saved reference without guessing the caller's profile. A successful import's
native read context is transient; existing pending/checkpoint records cannot
restore it after interruption. Live captured-backend reads are independently
verified and remain separate from this proposal.

Source proposal and independent assessment:
- probes/TASK-013/former-context/cold-origin-proposal.md
- probes/TASK-013/cold-origin-review/review.md

## Proposed bounded change

1. OpenCode captures a versioned, noncredential managed-history origin from the
   verified live backend: mode, canonical native service-file path and effective
   database identity. The database identity accounts
   for OPENCODE_DB and native channel behavior. An in-memory database remains
   limited to its live instance. No data/configuration-directory or launch-input fields
   are added for future use.
2. Carry the origin in adapter-private responder v2. Preserve exact v1 live
   behavior; do not rewrite old bindings or infer missing origin. Common activation
   code treats native contents as opaque.
3. Add optional opaque history_context to NativeSession and the existing pending
   import candidate and SessionCheckpoint records. Preserve it through immediate
   readback, recovery and completion. The adapter interprets it; harness/SID remain
   separate. Do not extend LaunchRequest in this change.
4. The OpenCode context carries the origin, captured launch directory and, for
   imported history, the existing native-prefix cursor/projection information
   needed to verify readback. Reuse existing imported_cursor/projection concepts;
   do not create a second projection store. Validate the original native prefix
   before returning its projection, including after later turns, and preserve
   loss accounting. Context cannot be hidden in SID, cursor digests or endpoints.
5. Reconnect only to an already-running matching managed replacement. Read the
   saved native service file, obtain credentials fresh in memory, and verify the
   actual process identity, version, mode/profile and effective database plus
   official SID/export/cursor identity. Recheck after reading within the existing
   deadline. Do not start a service from probe, read, preview or launch planning.

## Compatibility and preserved behavior

Absent optional context remains None and is omitted on disk, preserving old-shaped
records and their current behavior. A provided malformed/unknown context is an
error, not permission to use caller defaults. New optional fields extend the
existing exact parsers explicitly; existing older binaries reject such extended
records, so downgrade readability is not promised. Candidate completion requires
the same context and promotes it unchanged into its checkpoint. Unknown native
write outcomes remain pending and are not retried.

Saved context is a locator, not owner authority. Current descriptor-keyed proof
validation takes precedence; no ledger/context repair of selected proof, token
revival, changed worker authority or backend-death-as-inactivity rule. Every
required former-writer check remains. Generic read-context ambiguity does not
disappear merely because v2 contains origin.

Public options, public environment settings, dependencies and registration-file
schema do not change. No password, full environment snapshot or native database
contents are stored in context.

## Verification and completion

The reviewer independently verifies the implementation against this scope:
- Old absent-context records and v1 live behavior remain valid; malformed provided
  context and selected missing proof cannot redirect reads.
- An actual restarted managed service with a changed PID supplies the same saved
  SID/prefix through the captured origin despite a different caller profile.
  Wrong origin/database and in-memory cold lookup remain uncertain.
- Read/probe/preview do not start a service; old tokens remain retired and a live
  or unknown logical writer still blocks the operations that require inactivity.
- An interruption after verified import-candidate persistence recovers via the
  saved context, verifies the native prefix/projection, and performs no duplicate
  native write. Preserve the existing unknown window before candidate persistence.
- Existing history, registration and launch verification passes as appropriate.

This change does not solve startup when no matching backend is running, authorize
public writes before their existing acceptance criteria pass, or complete TASK-013,
macOS native support or all cross-harness routes. Those existing requirements
remain open. After related implementation and independent acceptance, synchronize
the current specifications and archive this change under the same identifier.

## Review and approval record

The source proposal was independently assessed in the report linked above. This
bounded change document still requires reviewer verification and owner approval.


Reviewer/1 verified this bounded document against source proposal `0c0c0f4`
and the independent assessment in `probes/TASK-013/cold-origin-review/review.md`.
No material completeness, consistency or feasibility blocker was identified for
the stated already-running managed replacement and interrupted-import subset.
The retained service-file/effective-database origin, private v2/v1 compatibility,
opaque candidate/checkpoint context and prefix-bound projection reuse address
concrete existing gaps. Selected-binding precedence, writer checks, no credential
persistence and absent/malformed-context behavior remain explicit. Removing
future data/config-root and LaunchRequest fields matches the scoped review.

The listed verification remains required; source review does not establish
runtime implementation, restarted-origin equivalence or interruption recovery.
Absent-backend startup, normal saved resume and full TASK-013 acceptance remain
separate. Ready for owner decision on this scope. This record is reviewer
verification only: status remains proposed, owner approval pending, and no
implementation is authorized by the review. No product/current-spec edits or
native campaign were performed.

Owner approved this reviewed scope on 2026-11-28 with “подтверждаю” in
manager/1's thread, in reply to the explicit CHANGE-006 approval request.
This approval authorizes the bounded implementation above within TASK-013.
The preceding proposed/pending statements record the earlier review state.
Implementation verification and independent acceptance remain required before
current-specification synchronization and archival.

## Completion record

Manager synchronized the approved implemented scope into current FEATURE-003,
FEATURE-005 and FEATURE-009 after reviewer/1 accepted TASK-013 at f2a070c
(submission8e5f8e0). The verified adapter scope is Linux OpenCode2.0.23; macOS,
TASK-015 cross-harness routes and TASK-018 hosted/release gates remain separate.
All preceding proposal/approval/review records retain their historical meaning.
CHANGE-007 subsequently permits bounded temporary official CLI history operations
for actual commands while preserving strict preview and probe/send boundaries.
