# CHANGE-007: Reuse scoped native CLI for cold history

Status: completed; independently accepted and synchronized into current specifications.
Manager: manager/1. Reviewer: reviewer/1. Related work: TASK-013.
Date: 2026-11-28.

## Problem and corrected source assessment

FEATURE-002 R4 and FEATURE-005 R5 require saved-session run and history continuity
when the former backend has ended. Our first proposal introduced START_BACKEND
before history checks. Owner requested reuse of session-migrate before deciding.
Independent reinspection found an existing route: pinned/current session-migrate
fefb719 uses official session export/import --standalone with a temporary scoped
backend. A new common startup operation is not established as necessary.

Adapt applicable code, ideas and verified approaches from conversion.py
load_opencode_session, install_opencode_artifact and their export/import helpers
into Git Harness's own adapter, preserving required MIT notices. Do not depend on,
import or invoke session-migrate at runtime; do not require its installation.
The adapted implementation invokes the native OpenCode CLI. The reference
helpers export to a regular
private file, import the public transfer bundle and verify with official export.
For OpenCode the reference reads SQLite session metadata only; it does not read
message tables or write the shared database directly. Existing adapted codecs
and already-accepted history work remain; do not implement duplicate converters.

Evidence and independent concrete assessment:
- probes/TASK-013/backend-startup-review/upstream-reassessment.md
- probes/TASK-013/backend-startup-review/reuse-first-candidate.md
- probes/TASK-013/backend-startup/source-findings.md (earlier conclusions qualified
  by the upstream reassessment and candidate above).

## Proposed bounded behavior

1. Keep existing adapter operations. Do not add START_BACKEND, start_backend or
   its request/result types. Ordinary foreground OpenCode retains its native
   service lifecycle; Core does not add a managed-service startup phase.
2. For each required known native reference, the owning adapter checks its exact
   captured view/backend identities and the saved origin's native service
   registration. Preserve existing view eligibility and local-owner refusals;
   positive view revocation alone does not prove writer inactivity. Positively
   ended known backend processes together with positively absent or ended matching
   registered replacement can establish backend inactivity for that reference.
   A live verified replacement uses existing fresh activity checks. An unknown
   or rejected discovery result alone is not positive absence. Unverified relevant
   identities, malformed/unreadable native state and missing origin remain
   uncertain. A temporary helper's empty activity map alone
   never proves another writer inactive. No arbitrary all-client census is added.
3. Actual history operations may use the reference's official --standalone
   export/import path after required activity checks. Bind the command to the
   exact selected native origin/effective database and requested receiving profile;
   never substitute a different caller profile or invent missing saved roots.
   Retain bounded process cleanup, version/SID/cwd/prefix and post-read origin
   checks. Export stdout goes to a private regular file, as in the reference.
4. Preserve CHANGE-006 context, imported-prefix receipt, candidate recovery and
   no-duplicate-write behavior. A saved imported checkpoint must support verified
   scoped CLI readback when its former backend is gone. Reuse existing public
   bundle/API codecs and loss accounting. In-memory history remains limited to
   the exact original live instance. Generic CLI failure is not MissingHistory;
   absence must retain an independently supported exact native attestation.
5. Native standalone initialization can create directories, WAL state or run
   migrations. Preserve strict non-mutating preview: add dry_run: bool = False
   to existing ReadHistoryRequest and propagate existing SyncRequest dry-run
   state through every relevant read/recovery path. If required cold reading
   would initialize native state, preview reports uncertainty before invoking it.
   Existing verified live-backend read-only previews may continue. Preview never
   imports. Do not treat the flag as ownership authority or hide it in opaque
   context/environment. No new LaunchRequest or persisted profile fields.

This explicitly revises CHANGE-006's blanket no-start-read boundary only for
bounded temporary official CLI history operations in actual authorized commands.
Probe/send do not launch native services, and preview does not initialize them.
No persistent managed service, daemon or registry is introduced by a history read.

## Preserved requirements and limits

Exact selected binding/proof validation, per-target locking, all distinct known
   retained-writer checks, history pins and final launch comparisons still apply.
The normal run must verify saved SID/history before opening the receiving TUI;
no silent fresh-session fallback or retry of an unknown native write. An offline
result for one known reference does not waive the other required writer checks.
Do not upgrade old unknown-origin records or relax unrelated native guards.

Conflicting or unverifiable caller/native configuration and missing context stay
explicit incomplete support. Do not claim arbitrary profile reconstruction.
macOS and different-harness routes remain required separate work; this change
alone does not complete TASK-013. No paid inference or new dependency is needed.

## Verification and lifecycle

After owner approval, verify exact upstream/native process cleanup and origin
routing, known-process/replacement combinations, malformed state and preview-flag
propagation. Test imported receipt/prefix recovery without a live former backend,
all retained-writer busy/unknown refusals and no duplicate import. Use one bounded
pinned native proof for stopped managed backend -> scoped cold read/import as
needed -> ordinary Core run -> saved/restored context and new turn. Verify no
helper survives its command and strict preview has no native initialization.
Do not repeat completed campaigns without a concrete changed concern.

After related implementation and independent acceptance, synchronize current
specifications and archive with the same CHANGE-007 identifier. Approval of this
revised proposal, not the superseded START_BACKEND design, is required first.

## Review and approval record

Owner clarified that reuse means adapting code, ideas and verified approaches,
not using session-migrate as an internal runtime component. Owner then explicitly
approved the revised reuse-first CHANGE-007 with “подтверждаю” in manager/1's
thread on 2026-11-28. This authorizes the revised scope above, including the
bounded temporary CLI history operation and strict preview handling; it does
not authorize the superseded START_BACKEND interface. Implementation and
independent acceptance remain required. Earlier pending/review statements below
record their historical state and do not override this approval.

The reuse-first candidate has independent source assessment linked above. This
revised document awaits reviewer verification and owner approval. The owner's
request to inspect/reuse session-migrate did not approve the earlier proposal.

### Current reuse-first review, reviewer/1

Verified revised document through `a234fa2` against the pinned upstream/native
source assessment, existing ReadHistoryRequest/SyncRequest call path, approved
CHANGE-006 and FEATURE-002 R4/R5, FEATURE-005 R4/R5 and FEATURE-009 R1/R3.
No material completeness, consistency or feasibility blocker remains for this
bounded proposal. It is ready for owner decision; approval is still pending.
The superseded START_BACKEND review below does not apply to this design.

Clause 2 preserves the existing verified live-backend/activity path and existing
view eligibility, including positively revoked activation semantics. Its new
cold branch requires positive known-backend end plus positive absent/dead matching
registered replacement, separately for every required reference. Revocation,
discover(undefined), connection failure and the helper's activity map cannot
substitute for those checks. This adds no all-client census or requirement that
every old view OS process end when existing view rules already permit it.

Clauses 3/4 retain the same selected origin, receiving routing and verified
prefix/projection receipt. A scoped CLI receipt must describe actual persistent
storage; it cannot fabricate a captured managed backend/PID. Reuse the existing
private shape where sufficient and revise it only for demonstrated storage-read
needs, preserving prior valid contexts. A subsequent native init supplies its own
real binding. Existing live-source checkpoints remain supported; this proposal
does not restrict all reads to cold stores. Generic CLI failure remains uncertain.

Clause 5 chooses strict preview over upstream's initialization-allowed dry-run.
The defaulted read flag and propagation through recovery are the only proposed
common request addition; no new launch operation/profile fields are justified.
The scoped CHANGE-006 exception permits actual bounded native CLI history IO,
while probe/send and preview keep their stated non-starting behavior. Verification
must exercise that distinction and the changed cold route, not repeat unrelated
completed campaigns. Source review establishes feasibility, not runtime proof.

Documentation/source-only review: no product edits, native execution, test run,
current-spec synchronization, task acceptance or implementation authorization.
Existing task findings/evidence and owner LICENSE/AGENTS changes are preserved.

## Historical review of superseded START_BACKEND proposal

The following earlier source-review records are preserved for history. They do
not verify or approve the revised proposal above.


Owner requested reinspection and reuse of session-migrate's ready migration,
import/export and storage mechanisms before deciding this proposal. Manager,
developer and reviewer are comparing its official standalone CLI orchestration
with the proposed shared startup operation. Earlier source verification below
is preserved; it does not establish that this operation is the simplest solution.
No owner approval has been given for CHANGE-007.

The source-level candidate has independent assessment linked above. This concrete
change requires reviewer verification and owner approval before implementation.


Reviewer/1 verified this concrete document against source assessment `f4fd60b`
and current pure launch/history/ownership ordering. No material completeness,
consistency or feasibility blocker was identified for the stated bounded selected
profile operation. Reusing LaunchRequest/NativeSession plus timeout/result ack
keeps native interpretation inside its adapter; pre-start effective profile match,
post-call pins/all ordinary proofs, non-mutating preview/read/probe/sync and
unrelated retained-writer refusal are explicit. No future profile fields or
framework are needed for this subset. Different-profile/v1 gaps remain unfinished
requirements, not waived requirements or full TASK-013 completion.

Implementation must preserve the existing local live/unknown-owner and unknown
launch-intent refusals before mutation. Native service.start uses Service.ensure,
whose recovery behavior is not itself proof of a create-only operation; verify
that the adapter does not invoke recovery/replacement for a known live or unknown
incumbent, and do not infer safe startup from CLI exit alone. Existing native
configuration's env overlay must be included before start, with actual resulting
origin rechecked afterward. These are verification obligations of the written
preservation/profile contract, not new public requirements or native acceptance.

Ready for owner decision on this bounded scope. This record is reviewer
verification only; status remains proposed, owner approval pending. No product
implementation, native experiment, spec synchronization or approval was performed
by this review. Preserve all previous component evidence and owner changes.

Reviewer/1 checked the latest retry/mode clarifications against developer source
assessment `2a6e9be` and pinned ServerConnection/ServiceConfig/Service.ensure.
They resolve wording without changing the reviewed bounded scope: Core does not
repeat an uncertain official startup invocation; native bounded internal ensure
behavior is not redefined. Requested standalone mode (including disabled managed
configuration) cannot silently receive a managed service. Existing incumbent,
profile/origin and post-call proof obligations remain. No material blocker added;
ready for owner decision, still proposed with approval pending. No implementation
or native acceptance follows from this source clarification review.

## Completion record

Manager synchronized the approved implemented scope into current FEATURE-003,
FEATURE-005 and FEATURE-009 after reviewer/1 accepted TASK-013 at f2a070c
(submission8e5f8e0). The verified adapter scope is Linux OpenCode2.0.23; macOS,
TASK-015 cross-harness routes and TASK-018 hosted/release gates remain separate.
All preceding proposal/approval/review records retain their historical meaning.
