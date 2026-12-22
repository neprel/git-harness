---
id: TASK-084
title: Prune obsolete probe data before release
priority: 1
estimate_status: pending
points: 3
worker: developer/1
reviewer: reviewer/2
specs: []
depends_on: ["TASK-080"]
---
# Objective
Reduce probes/ storage to useful, necessary evidence before release, removing outdated generated and duplicate data without losing material findings.

## Scope
Owner explicitly authorized pre-release probe cleanup on2026-12-22. Inspect largest directories and distinguish tracked content, untracked/ignored data and Git object storage. Remove proven obsolete caches, disposable builds/downloads/tool copies, repeated source snapshots and duplicate routine outputs where original evidence or a concise retained finding remains sufficient. Preserve necessary minimal reproducers, material failure evidence/decisions, license/provenance requirements and current-release evidence. Review existing task/note/probe links before deleting targets; retain necessary referenced originals or reconcile references to an equivalent preserved source. A reference is not a reason to retain every duplicate, but no silent broken historical claim. Do not delete active/private owner data on an age/size heuristic.

Only probes/ and directly affected evidence references/ignore prevention belong here; do not alter product behavior, owner profiles, unrelated framework overlays or public release artifacts. No Git history rewrite, force push, broad git clean, symlink-following deletion or blanket task-directory purge. Do not replace one large dump with another manifest/archive. Use existing task record and Git deletion diff for review; unknown-value evidence stays until resolved.

## Acceptance criteria
- [ ] Concise before/after probes and .git sizes, main space drivers, tracked/untracked distinction and removal reasons identify the actual benefit; baseline manager observation1310812KiB probes/~1.25GiB,109688KiB .git,22594 tracked probe files is informational, not a removal quota.
- [ ] Obsolete generated/duplicate data is removed while retained material findings, minimal reproducers and current-release/historical evidence remain usable; affected local links/provenance are checked, no secrets are exposed in summaries.
- [ ] Inspect existing ignore rules and add only narrowly justified exclusions for recurring disposable probe outputs; no blanket hiding of useful probes or new cleanup framework/daemon.
- [ ] Independent reviewer verifies the deletion scope, retained evidence/reference integrity and measured reduction. No product/Native test replay is required for evidence-only cleanup.081 cannot publish before084 closes.

## Progress
Queued after080; initial manager3points is provisional and task-estimate must settle before implementation.080 continues unchanged. Next developer/reviewer perform one bounded estimate exchange; no deletion before estimate/activation.
Mind(manager): reused QUALITY minimal-evidence rules and existing native-result-retention/history boundaries; measured only directory totals/top sizes, no bulk transcript reading. No new reusable learning yet.

## Review request
Initial submission review/.unassigned, intended reviewer2. Exact deletion/reference revision, concise size outcomes and rationale; no per-file hash manifest, duplicate report or source snapshot. Corrections directly original reviewer.

## Review
Pending.

## Estimation
Pending developer/reviewer exchange; initial manager3. Judge actual evidence/reference uncertainty and cleanup effort, not a bytes-per-point rate. Escalate material evidence-loss risk instead of guessing or deleting unknowns.

## Decisions
Owner requests effective probe storage cleanup before release. This authorizes scoped deletion of obsolete data after inspection, not destruction of necessary evidence or Git history rewriting. Manager assigns one task;081 depends084. Routine isolated investigation/cleanup/local commits authorized after estimation and activation; no new PRs/push/publication. Stage only authorized deletions/updates, preserve unrelated working-tree/index changes.
