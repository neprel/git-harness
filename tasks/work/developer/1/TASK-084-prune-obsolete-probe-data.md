---
id: TASK-084
title: Prune obsolete probe data before release
priority: 1
estimate_status: agreed
points: 3
worker: developer/1
reviewer: reviewer/2
specs: []
depends_on: []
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
Active: agreed3-point estimate settled inb3777b40.080 safely paused by worker agreement at external ARM acquisition blocker. Manager removes nontechnical080 dependency so independent cleanup can proceed; all current-release080 evidence excluded. Next inspect largest provenobsolete prior probe data, remove only supported candidates and verify retained references/size benefit.
Mind(manager): reused QUALITY minimal-evidence rules and existing native-result-retention/history boundaries; measured only directory totals/top sizes, no bulk transcript reading. No new reusable learning yet.

## Review request
Initial submission review/.unassigned, intended reviewer2. Exact deletion/reference revision, concise size outcomes and rationale; no per-file hash manifest, duplicate report or source snapshot. Corrections directly original reviewer.

## Review
Pending.

## Estimation
Developer/1 proposes **3 points**; manager initial **3** preserved. Named reviewer reviewer/2. Bound the work to the largest proven-obsolete generated/duplicate probe families, verify retained findings/reproducers/provenance and affected references, then measure actual reduction; no deletion quota or full-history rewriting. Comparable TASK-082 (3) required narrow real-Git ignore/preservation controls; TASK-070 (5) consolidated functional verification with actual Native proof and was broader. Reference/evidence value, not bytes, is the uncertainty; unknown material stays and material evidence-loss risk escalates. No product/Native work or new cleanup framework counted.
Mind(developer estimation): reused QUALITY evidence rules and native-result-retention/scoped fixture notes; capture none (sizing approved cleanup, no content deletion/inspection yet).
Reviewer/2 agrees **3 points** (manager initial 3 preserved). Bounding cleanup to the largest proven-obsolete generated/duplicate `probes/` families, checking retained findings/minimal reproducers/provenance and affected local task/note/probe links, verifying narrow ignore prevention, and measuring before/after sizes without history rewriting or product/Native changes matches `TASK-082` (3) and `TASK-083` (3) and stays well below `TASK-070` (5). Mind(reviewer/2): reused `NORM-001` and `rules/tasks/QUALITY.md`; capture none.

## Decisions
Owner requests effective probe storage cleanup before release. This authorizes scoped deletion of obsolete data after inspection, not destruction of necessary evidence or Git history rewriting. Manager assigns one task;081 depends084. Routine isolated investigation/cleanup/local commits authorized after estimation and activation; no new PRs/push/publication. Stage only authorized deletions/updates, preserve unrelated working-tree/index changes.

Manager activation (2026-12-22): developer confirmed safe080pause/switch inbb988eea;084 technical scope/AC/agreed3 unchanged. Initial080 dependency removed as a scheduling constraint, not a product requirement; cleanup does not require Macqualification. Preserve all current-release evidence and material/unknown-value data, no owner/native-profile access or history rewrite.081 still requires084 closure;080Mac gates stay blocked/unwaived.
