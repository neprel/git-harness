---
id: TASK-020
title: Standardize task and specification artifact naming
role: manager
review_role: reviewer
executor: manager/1
worker: manager/1
reviewer: reviewer/1
priority: 1
specs: ["AGENTS.md", "git-harness/TASK"]
depends_on: []
---

# Standardize artifact naming

## Objective

Execute the owner's explicit administrative naming migration. Existing task numbers
001–019 remain unchanged; only the prefix changes. Existing CHANGE-001–003 and
FEATURE-001–011 names already satisfy the convention. No product requirement change.

## Acceptance criteria

- All existing task files and IDs use TASK-NNN at their original lifecycle locations.
- Corresponding probes use probes/TASK-NNN; dependencies, diagrams and maintained
  references use the new identifiers and resolve.
- Original task metadata, assignments, execution reports, approvals and review
  history are preserved apart from identifier/path substitutions.
- Task IDs are unique, dependencies exist and form a DAG, and the implementation
  diagram matches the unchanged 19-task product dependency graph.
- Original upstream fixtures/provenance bytes, owner LICENSE and paused developer
  work are preserved; no Git history rewrite or product behavior change.
- Root AGENTS.md defines all artifact naming rules and the minor-clarification workflow.
- Reviewer/1 independently accepts the migration before implementation resumes.

## Execution

Manager/1 and both peers coordinated a pause through native messaging. Reviewer
confirmed quiescence; developer confirmed no running test/build/worker writers and
preserved the unverified TASK-005 draft in place. No task assignment changed.
Evidence: [findings](../../../probes/TASK-020/findings.md),
[baseline](../../../probes/TASK-020/baseline.json), and
[verification](../../../probes/TASK-020/verification.json).
Reproduce from repository root: `python3 probes/TASK-020/verify.py`.
TASK-005 and TASK-018 remain open; implementation stays paused until acceptance.

### Submission, manager/1, 2026-11-27

Migration implemented at `cb96d8c`. Snapshot/reference/DAG verification passed.
Original reviewer/1 must independently accept before implementation resumes.
No paused developer product changes or owner LICENSE are included in the commit.

## Review

Independent reviewer/1 records acceptance or returns corrections to manager/1.
Accepted location: tasks/done/manager/TASK-020.md.

### Accepted, reviewer/1, 2026-11-27

Independently reviewed migration `cb96d8c` and submission `6afff13` against the
recorded paused baseline. All criteria pass: original task/probe mapping,
metadata/history/lifecycle preservation, 43 unchanged graph edges, resolving
identifiers/links, protected evidence and paused owner/developer bytes.
Audit passed; expected baseline Git hashes also independently recomputed.
Evidence: [review](../../../probes/TASK-020/review.md).
Move to tasks/done/manager/. TASK-005/TASK-018 remain open; no product behavior
or native support is accepted by this administrative review. LICENSE preserved.
