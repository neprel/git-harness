# TASK-020 independent review

Reviewer: reviewer/1. Date: 2026-11-27. Result: accepted.
Migration revision: `cb96d8c`; submission: `6afff13`.
Baseline commit: `22292a45aaae3779ecb452d18818dbd62d9e604a`.
Reviewed the paused shared checkout; no product commands or worker writers ran.

## Verification

- Read current root instructions, task, findings, baseline and audit source.
- Ran `python3 probes/TASK-020/verify.py` from the repository root before adding
  this review. It passed: 19 original tasks plus TASK-020, unchanged original
  locations/full metadata/normalized contents, 43 dependency edges, acyclic graph
  and matching implementation diagram, 607 task references and 30 local Markdown
  links. All task/feature/change identifiers resolve and are unique in their scope.
- Independently recomputed expected hashes from the baseline Git blobs using only
  the authorized identifier substitution (or no substitution for protected files).
  All 186 unchanged baseline Git files match the baseline's expected hashes.
  Eleven preexisting modified files and five untracked files are separately
  represented by the recorded pause snapshot. The supplied audit independently
  compared their current bytes with those expected snapshot hashes successfully.
- Inspected the complete migration diff and the four documented editorial
  exceptions. Root instructions define TASK/FEATURE/CHANGE/probe naming, uniqueness,
  immutable identifiers, history preservation and the minor-clarification workflow.
  Coordination adds the pause/acceptance gate. The corrected interface-document
  link resolves. The fictional message example is plain text. These edits do not
  change product requirements.
- Original tasks retain numbers, executors, reviewers, dependency metadata,
  acceptance history and approval text except identifier/path substitution.
  Existing CHANGE directories are unchanged; original history commits remain
  ancestors. Probe directories moved with their task numbers.
- Fourteen protected files match original hashes, including root/product licenses,
  upstream manifest/provenance, original fixture corpus and session-migrate notice.
  Where protected files are committed, their before hashes also match the actual
  baseline Git blobs. Owner LICENSE remains the unchanged paused snapshot.
- Paused tracked/untracked TASK-005 work matches the snapshot and is excluded
  from migration commits. Source changes committed by migration are documentation
  identifiers/comments only; the distribution verifier changes only its temporary
  directory prefix. No dependency, runtime behavior or Git history rewrite.

No blocking defect found. All TASK-020 criteria pass. The audit is a one-time
paused-snapshot check; later legitimate task implementations may change those
bytes. Its baseline intentionally contains old identifiers as historical proof.
Original command paths inside historical evidence are not live repository links.
No product tests were necessary for this administrative rename, and no unverified
TASK-005 behavior is accepted by this review.

Move TASK-020 to `tasks/done/manager/`. Manager can resume coordinated work after
this acceptance. TASK-005 and TASK-018 remain open; native acceptance/release gates
are unchanged. Root LICENSE and developer work were not modified during review.

## Supplemental lifecycle-path assessment

Manager identified plain-text review/work paths in old handoff entries,
TASK-002 findings and chronological coordination entries. These describe the
task location at that recorded submission or pause; subsequent acceptance entries
and current task locations supersede them. Their identifiers were migrated and
resolve uniquely. They are historical lifecycle evidence, not maintained current
navigation links. Raw coverage/command output paths are also execution evidence.
No broken live Markdown link or unresolved task ID was found. Preserving those
historical locations is consistent with the owner's history requirement;
rewriting them to a later lifecycle location would misstate the event. Acceptance
is unchanged. A historical label may improve a handoff but is not a migration
blocker; any future live navigation path must resolve when published.
