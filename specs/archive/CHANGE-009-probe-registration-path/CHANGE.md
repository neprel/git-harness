# CHANGE-009: Pass the selected registration file to activity probes

Status: completed; accepted implementation synchronized into current specifications.
Manager: manager/1. Reviewer: reviewer/1. Related implementation: TASK-014.
Date: 2026-11-29.

## Historical proposed refinement R1 — withdrawn after owner clarification

Owner clarified on2026-11-29 that each target folder has ONE registration using
the configured GIT_HARNESS_DIR/GIT_HARNESS_FILE. The multiple-files-in-one-folder
scenario used to justify R1 is outside the supported model. Manager withdraws
this additional approval request. The proposed WriteHistoryRequest field is NOT
authorized or implemented; preserve the proposal and its review as history.
Reassess the existing Probe-only route in the corrected single-registration
model before proposing any further change. Do not hardcode example names.

The approved ProbeRequest field remains authorized. Implementation tests found
that two registration files with one parent share history/index.json. Matching a
shared checkpoint does not retain the filename that created the import, and
cannot locate a later live writer under that other filename. No existing durable
creation-origin route was found. The original probe-only approval does not
implicitly authorize the additional field below.

Append one optional field after dry_run in WriteHistoryRequest:

```python
registration_path: Path | None = None
```

Core supplies its already selected canonical file at the single materialization
call site. Pi captures this creation origin in its EXISTING opaque
history_context/import receipt before publication. Existing common pending and
checkpoint records already preserve that context; no new file/store or generic
checkpoint schema is introduced. Other adapters may ignore the new field.
Existing sixth positional dry_run keeps its meaning. Check equality/asdict and
strict Pi context validation. Old missing-origin context remains readable where
otherwise valid; absence alone cannot prove inactivity, and cannot be filled
from the current caller or environment.

ProbeRequest.registration_path selects the CURRENT operation. Captured creation
origin A identifies which existing records must be checked for a session created
through A. A probe selected through C cannot substitute C's empty/ended proof for
A's required writer references. It must validate C's association and inspect the
required captured-origin references, or return unknown. No directory scan,
caller-granted authority or process census is allowed.

Creation-A alone also cannot track a later managed adoption under C. For this
limited revision, if that adoption would lose the required origin/writer route,
it must be unknown/refused BEFORE starting the native child; do not silently
retarget or claim arbitrary cross-file adoption support. Reuse under the same
validated origin remains supported. Different supplied path spellings of the
same canonical file are aliases, not retargeting. Wider retargeting is not needed
for the current Pi requirement and is not proposed.

This refinement would supersede the original base statement below that no
WriteHistoryRequest field is added, only after independent review and explicit
owner approval. Public CLI/defaults/native protocols and writer/owner policies
remain unchanged. Verify A/C shared-source and live-B-under-A refusal, recovery
preserving exact origin, alias equivalence, absent legacy origin, and retarget
refusal before launch in addition to the approved base checks.

Status of R1: independently reviewed; additional owner approval pending. No implementation authorization yet. Preserve the
original owner approval and historical review below.

## Problem

Pi's SDK writer has no verified native session lock or native PID publication.
Core already checks known retained writers for the selected target, but an
ownerless fresh-import probe receives no exact target selector. The directory and filename are configured values, and an explicit target or
captured launch context must retain the actual selected canonical file rather
than guess a fixed default from cwd. There is one configured registration per
target folder under the owner clarification. Missing selection must remain
unknown rather than being treated as inactivity.

Source question: probes/TASK-014/writer-interface-question.md. Independent source
assessment recommends the optional probe selector rather than a write-interface
change, another store, a global process census or duplicated default lookup.

## Exact interface delta

Append this field after expected_input in the existing ProbeRequest dataclass:

```python
registration_path: Path | None = None
```

Existing positional and keyword constructors retain their meaning. Dataclass
equality/asdict include the new optional field; verify affected consumers. No
Harness method signature, public CLI option, environment alias, public descriptor
field, native protocol or WriteHistoryRequest field is added.

Core forwards its already selected canonical Target.path to probes where it has
that context, including launch/history/delivery/worker/session paths. This is
generic context forwarding, with no Pi-name branches. Do not complete the suffix
again, infer it from cwd/environment or create files during probe. Internal calls
without a known target keep None; existing adapters may ignore the field.

An owning adapter may use the path only to select records. It must independently
reread and validate association of the requested SID/native file/origin with that
target's pending import, checkpoint or owner proof, and check required known
retained/replacement references. An unrelated empty target proves no inactivity.
Caller-supplied facts cannot enroll/repair an owner or authorize cleanup. Live
evidence is active; missing, foreign, changing or unresolved required evidence is
unknown. A Pi ownerless probe with no exact selector stays unknown. Existing
managed owner context must agree with any supplied selector.

## Specification scope

After approval, add this narrow optional context to FEATURE-003 R1 and existing
interface documentation. Its exception to the common-service restriction is only
generic forwarding of the selected target. Existing owner/writer/input/history
guards and the harness package boundary remain unchanged. The LaunchRequest
selector is a design precedent, not prior approval of this new interface delta.

No new registry, callback store, adapter startup operation, native probe process,
writer census, dependency or universal activation requirement is proposed.

## Verification and lifecycle

Verify constructor compatibility and changed serialization/equality consumers;
all common call sites with known targets; configured directory/filename overrides;
canonical aliases; absent/foreign/mismatched selectors; pending recovery/reuse; and unchanged
Codex/Claude/OpenCode behavior. Run portable/package checks and independent review
before a separately scoped Pi native case. This change grants no native support.

Manager synchronizes current specifications and archives the same identifier
after the related implementation is independently accepted. Preserve review and
owner approval history here. Until approval, continue independent Pi source work
and the separately assigned Claude bug correction; no common interface edits.

## Review and owner decision

Owner approved the independently reviewed proposal in manager/1's thread on
2026-11-29, replying “подтверждаю” after the concise explanation of the optional
ProbeRequest.registration_path field. This authorizes the exact interface delta
and generic forwarding described above for TASK-014. It does not authorize new
CLI options, storage, native support claims or changes to writer/owner policy.
Current specifications are synchronized and the change archived only after
related implementation and independent acceptance. Earlier pending statements
in the review below preserve their historical state.


### Independent source review, reviewer/1, 2026-11-29

PASS for proposal completeness, consistency and feasibility. Ready for owner
decision; this review does not authorize implementation.

The trailing defaulted field preserves the existing third positional
expected_input argument. Equality/asdict changes are identified and must be
checked. Source call sites in launch, history, delivery, workers and session
operations already have the selected Target or can retain None when it is
unavailable. Generic forwarding is the precise common-contract exception;
FEATURE-003 documentation must record it after approval. No Pi-name branch or
write-interface/persistent-context expansion is needed.

Guard-only composition cannot give a standalone ownerless probe its exact
selection. The proposed association check prevents an unrelated empty custom
file sharing the cwd from authorizing inactivity. The selector supplies no
caller authority: pending/checkpoint/owner association, native origin and each
required known writer remain independently validated. Missing selection or
unresolved association stays unknown; supplied and captured owned paths must
agree. Canonical selection must not be completed or inferred a second time.

Verification covers constructor compatibility, actual known-target call sites,
custom-file isolation/aliases, mismatches, recovery/reuse and other adapters.
The proposal preserves approved owner/writer/input/timeout protections and does
not impose a universal writer census or activation requirement. No blocking
specification conflict found. No product edits, tests or native checks were
performed for this document review. Owner decision remains pending below.


### Independent refinement R1 source review, reviewer/1, 2026-11-29

PASS for the limited proposal's necessity, completeness, compatibility and
feasibility. Ready for additional owner decision. Original Probe-only approval
remains valid; this review does not authorize the write-request/context extension.

Source confirms shared parent history does not retain the registration filename
in its generic checkpoint/pending schema. Existing target-bound owner proofs
cannot be located from C without captured A. One trailing optional write-request
field and Pi's existing opaque context are smaller than a generic checkpoint
schema expansion. Existing sixth positional dry_run is preserved; equality/asdict
and strict/legacy Pi context consumers need the specified tests. Native SID,
file/profile, projection/prefix and owner checks remain independent of selection.

The proposal correctly distinguishes operation selection C from creation origin
A, prevents C's empty proof substituting for A's known writers, and preserves
origin through pending recovery/reuse. Live B under A cannot be reported inactive
through C. Missing or unresolved association stays unknown. The explicit
before-native retarget refusal closes the creation-only anchor's limitation;
no silent origin overwrite, new writer registry or universal census is implied.
Wider cross-file native adoption is outside this refinement, not a hidden promise.

Alias equivalence means existing Core target resolution yields the same canonical
file before forwarding. The request field still carries an already selected
canonical file; adapters do not perform a second suffix completion, ambient/default
lookup or authority repair. Same-origin repeat/recovery remains required.

No blocking conflict with approved 003/005/010 scope found. Additional owner
approval must explicitly cover this narrow common write-request forwarding and
Pi durable-origin addition before implementation; generic current specifications
are synchronized after accepted implementation as recorded above. No product
edits, tests, native checks or new artifacts were added by this review.

## Completion — manager/1, 2026-11-30

TASK-014 independently accepted434aad5; related accepted TASK-013/023 history is
preserved. Current FEATURE-002/003/006/010 and implementation plan are synchronized.
The exact approved delta is complete; historical proposals, rejected findings and
review records remain below their original headings. CHANGE-009 R1 remains withdrawn
and unimplemented; no WriteHistoryRequest extension is authorized by completion.
No broader native platform, route or release acceptance follows from archiving.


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
