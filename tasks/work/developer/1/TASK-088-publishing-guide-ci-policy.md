---
id: TASK-088
title: Remove stale CI matrix duplication from publishing guide
priority: 2
points: 1
estimate_status: agreed
worker: developer/1
reviewer: reviewer/1
change: CHANGE-020
specs: ["git-harness/FEATURE-011#R2"]
depends_on: ["TASK-081"]
---
# Objective
Make publishing instructions consistent with the approved current seven-job CI policy.

## Scope
Retained engineering debt from reviewer/1 TASK-081 D1: works/PUBLISHING.md:23 still says thirteen jobs and line73 retains the previous macOS matrix. Replace duplicate count/matrix prose with the maintained testing guide reference, or exact current policy where necessary. Inspect the corresponding current-spec publishing procedure for the same stale wording. Owner now authorizes this documentation-only correction. No runtime, workflow, protection, dependency, Native, history rewrite, package-version/tag/PyPI change or new release is authorized.

## Acceptance criteria
- [ ] Publishing instructions consistently reference Linux3.11/3.12/3.13 and Mac3.12 with seven required checks; no stale thirteen/nine-job assertion.
- [ ] Links and affected prose checks pass; independent review confirms no publication safeguard is weakened.

## Progress
Owner explicitly activates this retained documentation correction on2026-12-23 and confirms no new package release is needed. Existing1.0.7 publication/081closure dependency verified; current requiredchecks/workflow/testguide alreadyuse7jobs/Linux3versions+Mac3.12. Both publishingguides inspected; concrete stale count/matrix is inworks/PUBLISHING.md, current-specguide has no matchingstale assertion. Preserve all publication safeguards and liveversion1.0.7/tag/artifacts.

Assignment initially settles the existingpending1point estimate in ONE developer/reviewer exchange, then routine authorized docimplementation/review proceeds aftermanager verifiesrecord. No new questionnaire/ownerapproval/task/CIselector/Native matrix or releasequalification. Affected prose/link/source consistency checks only; ordinary source integration may trigger existing CI automatically but is not a new release. Sharedindex/owner edits preserved.
Mind(manager): reused D1/current publishing/testguide and task estimate/activation rules; capture none (bounded existing docs debt).

## Estimation
Initial manager provisional **1 point** preserved. Developer/1 proposes **1 point**, reviewer/1. This is a narrow documentation correction: replace obsolete duplicated count/matrix text with the maintained test-guide policy reference, inspect the current-spec mirror and keep all existing publication safeguards intact. Scope and authoritative seven-job policy are known; verification is affected prose, relative links/anchor and agreement with the implemented workflow/verifier, with no runtime/CI execution or release.

Comparables: closed TASK-083 (3 points) covered thirteen user guides and actual coverage/setup distinctions; this is its much smaller publishing-policy prose slice. Closed TASK-086 (3 points) changed executable matrix/verifier behavior and required hosted qualification/protection migration; those implementation risks are absent here. No elapsed-time or line-count conversion. Implementation waits for committed agreement and manager verification under the existing assignment.
Mind(developer estimation): reused NORM-001, task-estimate and accepted seven-job/source-scoped verification lessons; capture none (known documentation scope).

Reviewer/1 agrees **1 point**; initial manager/developer1 preserved. The owner-authorized correction has one known outcome and an established authoritative policy: remove stale publishing-guide duplication while preserving existing release safeguards. TASK-083 (3) covered thirteen guides and wider setup/coverage reconciliation; TASK-086 (3) changed executable policy plus hosted/protection qualification. Neither risk is present in this bounded prose/reference change. Proportional link/anchor and workflow/verifier consistency checks suffice; no Native/package/release work or new obligations. Agreement settles estimation only, not deliverable acceptance; manager verifies this committed record before routine continuation.
Mind(reviewer estimation): reused NORM-001, task-estimate and the original D1/seven-check review context; capture none (known bounded documentation scope).

## Review request
On activation use ordinary initial review routing and proportionate affected documentation checks, not a Native freshness matrix.

## Review
Pending documentation review after estimate settlement.

## Decisions
Source: TASK081 reviewer/1 publication-readiness ACCEPT/D1 at3467a14f. Reason: unchanged publishing procedure duplicates superseded counts/matrix while actual verifier/protection and current testguide are accurate. Benefit: avoid misleading future publishers without unnecessary repeated CI work. Activation condition: after1.0.7 publication, at the next approved documentation maintenance opportunity; manager revalidates scope/current policy and settles estimate before assignment. No new release gate or promise of immediate implementation.

Owner activation authority: "lets do this, it does not require new release, right" (2026-12-23). Manager confirms Git-only publishingguide maintenance, no version/tag/package rebuild/publication. Settled estimate beforeimplementation per retainedtaskcondition; independentreview afterproportionatedocschecks, directcorrectionsoriginalR1/no extraapprovalhop. Historicaldebtorigin preserved; futureactivation wording above superseded bythisactualactivation.
