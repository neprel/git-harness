---
id: TASK-088
title: Remove stale CI matrix duplication from publishing guide
priority: 3
points: 1
estimate_status: pending
worker: developer/1
reviewer: reviewer/1
change: CHANGE-020
specs: ["git-harness/FEATURE-011#R2"]
depends_on: ["TASK-081"]
---
# Objective
Make publishing instructions consistent with the approved current seven-job CI policy.

## Scope
Retained engineering debt from reviewer/1 TASK-081 D1: works/PUBLISHING.md:23 still says thirteen jobs and line73 retains the previous macOS matrix. Replace duplicate count/matrix prose with the maintained testing guide reference, or exact current policy where necessary. Inspect the corresponding current-spec publishing procedure for the same stale wording. No runtime, workflow, protection, dependency, Native, history rewrite or release-source change is authorized by this parked record.

## Acceptance criteria
- [ ] Publishing instructions consistently reference Linux3.11/3.12/3.13 and Mac3.12 with seven required checks; no stale thirteen/nine-job assertion.
- [ ] Links and affected prose checks pass; independent review confirms no publication safeguard is weakened.

## Progress
Parked nonblocking debt, not part of the completed1.0.7 release scope and not an implementation assignment. Current release behavior/gates/README/testguide are correct; no source change or CI replay is required for this debt disposition.
Mind: reused TASK081 independent D1 and simplicity guidance; no new lesson.

## Estimation
Initial manager1 provisional, pending. Narrow documentation-only replacement comparable to the smaller prose slice of TASK083(3); settle task-estimate before any implementation activation. No hours conversion or retrospective release point change.

## Review request
On activation use ordinary initial review routing and proportionate affected documentation checks, not a Native freshness matrix.

## Review
Pending future activation.

## Decisions
Source: TASK081 reviewer/1 publication-readiness ACCEPT/D1 at3467a14f. Reason: unchanged publishing procedure duplicates superseded counts/matrix while actual verifier/protection and current testguide are accurate. Benefit: avoid misleading future publishers without unnecessary repeated CI work. Activation condition: after1.0.7 publication, at the next approved documentation maintenance opportunity; manager revalidates scope/current policy and settles estimate before assignment. No new release gate or promise of immediate implementation.
