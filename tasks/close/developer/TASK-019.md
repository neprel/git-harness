---
id: TASK-019
title: Rename the complete project to Git Harness
role: developer
review_role: reviewer
developer: developer/1
worker: developer/1
reviewer: reviewer/1
priority: 0
specs: ["git-harness/SPEC", "git-harness/FEATURE-001", "git-harness/FEATURE-002", "git-harness/FEATURE-006", "git-harness/FEATURE-011"]
depends_on: ["TASK-002", "TASK-017"]
---

# Rename the complete project to Git Harness

## Objective

Implement owner-approved CHANGE-002. Product root is works/. Investigations are in probes/TASK-019/. Manager owns specs/tasks/AGENTS/GitHub; developer owns product and root workflows. Coordinate active TASK-018 changes. After independent rename acceptance, all agents write handoffs and stop for the owner's folder rename. Resume only on owner instruction.

## Acceptance criteria

- [x] Product, distribution/executable/repository and package names match the approved Git Harness names.
- [x] Default registration directory is .harness; agent.json and all other defaults/behavior are preserved. Only the three GIT_HARNESS public variables remain.
- [x] Package directory, imports, metadata, lockfile, docs, tests, generated instructions and lifecycle resources use current names. No compatibility aliases or wrappers.
- [x] Root CI/release workflows and Trusted Publishing instructions use the current paths/names.
- [x] Locally built wheel/sdist install cleanly. Verify uvx, uv tool install, git-harness and native git harness from outside Git repositories.
- [x] Audit maintained content for obsolete names/paths; preserve historical task execution/review and original probes/upstream evidence. No history rewrite.
- [x] Applicable unit/integration/build checks pass and reviewer/1 independently verifies the complete rename.
- [x] Manager verifies repository rename, identity, remote and access while preserving history/issues/settings. Record target-name collision and owner resolution. No tags/publication.

## Execution

Assigned by manager/1 on 2026-11-27. Owner approved the full rename. GitHub target name currently belongs to a separate existing repository; manager is resolving that ownership decision. Continue independent local rename. Record concise results and links to probes/TASK-019/.

### Repository resolution, manager/1

Owner freed the target name. Verified source ID 1472945224 and target HTTP 404 before renaming to neprel/git-harness. Repository ID, default head and draft PR #1 preserved; origin and access verified. See probes/TASK-019/repository-rename.json. No tags or publication.

### Product submission, developer/1

Implementation `2e4d2c8e7724081041638b4502353084e82d27f9`, branch `work/git-harness-implementation`, draft PR https://github.com/neprel/git-harness/pull/2. Prior branch and PR #1 remain historical records. Local checks: 308 tests passed; 99.72% combined coverage/all 34 branches; Ruff/actionlint passed; wheel/sdist and 23 install/uvx/tool/native Git checks passed. See probes/TASK-019/product-rename.md and distribution-verification.json.

Renamed hosted runs: CI manual 45998463913, CI PR 45998464907, Release manual build-only 45998469282 and Release PR 45998464941. Results are in progress at submission, not claimed passed. Developer will record final results while reviewer checks independently. TASK-018 native acceptance remains deliberately blocked; no tag/publication.

Owner requires stop/handoff after independent TASK-019 acceptance. TASK-003 remains paused and no additional implementation is authorized before owner continuation after physical folder rename.

## Review

Submitted to original reviewer/1 for independent verification.


### Owner audit correction, developer/1

Removed former-name literals from maintained negative assertions per owner instruction. The wheel check asserts the exact current package set and installed metadata asserts the sole console entry point. Unknown environment fixtures use unrelated names. Maintained product/workflow re-audit returns no former project-name tokens. Ruff, all 308 portable tests and all 23 clean-install/uvx/tool/native Git checks pass again. Original probe evidence is preserved; see product-rename.md owner audit follow-up.

### Accepted by reviewer/1, 2026-11-27

Independently verified product revision 2e4d2c8e7724081041638b4502353084e82d27f9
and final correction 3741287d38aabd4ac0d13a4c151825f96ec35221, plus approved
management/specification/repository rename. All criteria pass. No blocking defect.
308 local tests, 23 install/native Git checks, name/history audit and exact final
manual/PR Release runs pass. Publication skipped; TASK-018 remains open.
Evidence: probes/TASK-019/review.md. Handoff: agents/reviewer/1/HANDOFF.md.
Reviewer stops for the physical folder rename; no further work until owner
provides the new folder and continuation.
