# TASK-020 artifact migration

Owner authorized all task prefixes to become TASK with original numeric suffixes,
matching probes, references and unchanged lifecycle state. Prior CHANGE-001–003
and FEATURE-001–011 already comply. No separate specification change is needed
for this administrative edit.

## Coordination and preserved work

Both native peer threads confirmed quiescence before mutation. Developer reported
no remaining test/build/worker writers and paused the unverified TASK-005 draft;
reviewer had no active review. All existing files, including the owner LICENSE
and uncommitted/untracked worker work, were snapshotted before migration.
The baseline records SHA-256 hashes and expected identifier-only transformations,
with original fixture/provenance bytes protected. It intentionally records old
paths to prove the mapping; it is not a live-reference document.

Only task identifiers and paths were mechanically changed. All 19 original task
numbers, lifecycle directories, dependencies, assignments, execution/review and
approval text are retained. Probe files moved with their task directories. Original
upstream fixtures, reference manifest, recorded observations, native locks, licenses
and provenance are unchanged. No original upstream source was vendored by the
first probe. No Git history was rewritten.

## Explicit editorial changes

Root AGENTS.md resolves the superseded keep-old-task-IDs instruction and documents
TASK filenames/IDs, FEATURE filenames/IDs, CHANGE directories/IDs, probes, uniqueness
and history preservation. Existing owner edits to AGENTS.md were retained.
The relative probe link in works/docs/interfaces.md now resolves from its document.
A fictional task identifier in FEATURE-003's message example became plain text,
so the example cannot be mistaken for an unresolved real task.
Coordination records state the migration pause and independent review gate.
New TASK-020 records this migration and requests reviewer/1 acceptance.

## Verification

Run `python3 probes/TASK-020/verify.py` from the repository root while implementation
is paused. This is a one-time migration snapshot audit, not a product test or a
requirement that future implementations retain the paused draft unchanged.
The audit checks original metadata/location and normalized contents, protected
bytes, task-ID uniqueness and references, dependency existence and acyclicity,
exact agreement of all 43 product graph edges with TASK.md, local Markdown links,
probe IDs, change IDs and feature filename conventions. See verification.json.
Original absolute paths and generated output paths inside old command logs remain
historical execution evidence; they are not presented as current repository links.
No real inference, native harness input, build or product test was needed for
identifier-only changes. Product draft changes are excluded from the migration
commit and remain unverified for TASK-005.

## Review and continuation

Manager submits TASK-020 to original reviewer/1. Independently verify the migration
and preservation of paused work before accepting. Resume TASK-005 only after
TASK-020 is in done/manager. TASK-018 native gates remain open.
