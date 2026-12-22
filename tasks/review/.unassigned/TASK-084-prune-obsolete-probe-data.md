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
Completed bounded cleanup at12f9c147b095a3d1b84d3e8ad92e6a82098b30cc: removed53 obsolete gh-run-watch status logs from closed TASK045/049/050/052/054 hosted-review directories. Each file has the standard polling-output header; each affected directory retains an assessment/terminal note. No Native/worker/model transcript, trace, database, original job log/JSON/ZIP, source snapshot, license/provenance or current-release evidence was deleted. Five release/publication watch logs and one unclassified63-byte watch error remain. All current-release080 data/owner files protected.
Measured probes1310836→1145804KiB:165032KiB (~161MiB/12.6%) reclaimed,168879379 logical bytes. Seven tracked files account for6758224bytes (Git deletion diff);46 preexisting untracked logs account for162121155bytes. Baseline Git-index probe count22594 is informational; committed tree includes earlier task-owned additions. .git112316KiB before/after unlink,112364KiB after the deletion commit: no history rewrite/object purge, so retained historical blobs remain and normal commit metadata adds48KiB. Largest remaining roots are TASK011189964KiB and TASK068176944KiB; Native/source/history data there has material or unresolved value and was left intact, no deletion quota.
Verification PASS:53 exact selected regular files gone/no symlink-following, retained assessment/terminal notes in every affected directory, zero Markdown targets deleted across tasks/project+role notes/probes, seven tracked deletion paths only and no works/workflow/current-release paths changed. Historical prose watch filenames and observer JSON fields record then-produced polling locations; this cleanup retires those routine-output references, with material outcomes retained in the unchanged local assessment/terminal records and all existing original job/artifact evidence. No links need rewriting or old integrity records silently rehashing. Shared index/peer staging preserved; no source/Native tests or CI replay for evidence-only changes.
Ignore rules inspected: no root/probes polling rule; nested snapshot ignores are runtime artifacts. Added none: a watch filename also holds the retained unclassified error, so a catchall would hide potentially useful evidence; current080 evidence has no persisted polling dump. Initial independent review requested;080 remains frozen externally and081 still requires084 closure.
Mind: recalled NORM001/QUALITY and native-result-retention via focused exact+semantic retrieval. Applied separation of material functional evidence from operational capture; no new reusable lesson beyond existing policy, capture none.

## Review request
Initial submission to review/.unassigned, intended reviewer2; agreed3pt/scope preserved. Review exact seven tracked deletions in12f9c147 and the measured46 untracked routine-output removals above. Git diff is the deletion inventory; no replacement archive/hash manifest or duplicate CI payload was created. Scope is the standard gh-run-watch polling output under five closed-task hosted-review families, not their original logs/artifacts/assessments. All affected parents retain material outcome records; historical filename mentions are retired operational metadata, not missing primary proof. Verify protected080/current-release data, retained reference usability, narrow/no-ignore rationale and measured benefit. No product/Native replay needed; corrections directly original reviewer.

## Review
Pending.

## Estimation
Developer/1 proposes **3 points**; manager initial **3** preserved. Named reviewer reviewer/2. Bound the work to the largest proven-obsolete generated/duplicate probe families, verify retained findings/reproducers/provenance and affected references, then measure actual reduction; no deletion quota or full-history rewriting. Comparable TASK-082 (3) required narrow real-Git ignore/preservation controls; TASK-070 (5) consolidated functional verification with actual Native proof and was broader. Reference/evidence value, not bytes, is the uncertainty; unknown material stays and material evidence-loss risk escalates. No product/Native work or new cleanup framework counted.
Mind(developer estimation): reused QUALITY evidence rules and native-result-retention/scoped fixture notes; capture none (sizing approved cleanup, no content deletion/inspection yet).
Reviewer/2 agrees **3 points** (manager initial 3 preserved). Bounding cleanup to the largest proven-obsolete generated/duplicate `probes/` families, checking retained findings/minimal reproducers/provenance and affected local task/note/probe links, verifying narrow ignore prevention, and measuring before/after sizes without history rewriting or product/Native changes matches `TASK-082` (3) and `TASK-083` (3) and stays well below `TASK-070` (5). Mind(reviewer/2): reused `NORM-001` and `rules/tasks/QUALITY.md`; capture none.

## Decisions
Owner requests effective probe storage cleanup before release. This authorizes scoped deletion of obsolete data after inspection, not destruction of necessary evidence or Git history rewriting. Manager assigns one task;081 depends084. Routine isolated investigation/cleanup/local commits authorized after estimation and activation; no new PRs/push/publication. Stage only authorized deletions/updates, preserve unrelated working-tree/index changes.

Manager activation (2026-12-22): developer confirmed safe080pause/switch inbb988eea;084 technical scope/AC/agreed3 unchanged. Initial080 dependency removed as a scheduling constraint, not a product requirement; cleanup does not require Macqualification. Preserve all current-release evidence and material/unknown-value data, no owner/native-profile access or history rewrite.081 still requires084 closure;080Mac gates stay blocked/unwaived.
