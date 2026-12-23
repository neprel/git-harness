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
- [x] Publishing instructions consistently reference Linux3.11/3.12/3.13 and Mac3.12 with seven required checks; no stale thirteen/nine-job assertion.
- [x] Links and affected prose checks pass; independent review confirms no publication safeguard is weakened.

## Progress
Independent reviewer/1 ACCEPT exact918abd3d; both ACs pass, no remaining findings. Await manager closure/Git-only integration; no new release or runtime qualification.

Documentation correction complete at `918abd3dcfc597c07e67368d5523ea3eca34f3e9`, one file atop published `a5e3190d`. Both stale count/matrix fragments in [works/PUBLISHING.md](../../../works/PUBLISHING.md) now reference the maintained [CI policy](../../../works/docs/testing.md#hosted-execution-selection); future matrix changes need no repeated publishing-guide list. All other guide bytes/publication safeguards are unchanged.

Checks PASS: exact two authorized prose replacements, Git diff/whitespace, all3 local link targets/anchors, no obsolete thirteen/nine-job or shared old matrix assertion. Read-only workflow/verifier consistency confirms Linux3.11/3.12/3.13 +macOS ARM3.12/four cells/seven required jobs. [Current-spec publishing mirror](../../../specs/current/git-harness/PUBLISHING.md) inspected, no matching stale assertion, unchanged. No runtime/workflow/version/dependency/package/tag/PyPI/Native changes or new release/PR/branch/CI request. Released1.0.7 artifacts remain untouched.

Estimate1 agreed in4dcf71b7 and verified bymanager before implementation; initial1 preserved. Shared index and unrelated owner/history edits preserved. Initial submission to normal review inbox, reviewer/1 intended; stop task work pending concrete review findings.
Mind(developer): recalled NORM-001, task-estimate/task-solve and maintained-policy/source-scope lessons; capture none (routine documentation correction, no new reusable finding).

## Estimation
Initial manager provisional **1 point** preserved. Developer/1 proposes **1 point**, reviewer/1. This is a narrow documentation correction: replace obsolete duplicated count/matrix text with the maintained test-guide policy reference, inspect the current-spec mirror and keep all existing publication safeguards intact. Scope and authoritative seven-job policy are known; verification is affected prose, relative links/anchor and agreement with the implemented workflow/verifier, with no runtime/CI execution or release.

Comparables: closed TASK-083 (3 points) covered thirteen user guides and actual coverage/setup distinctions; this is its much smaller publishing-policy prose slice. Closed TASK-086 (3 points) changed executable matrix/verifier behavior and required hosted qualification/protection migration; those implementation risks are absent here. No elapsed-time or line-count conversion. Implementation waits for committed agreement and manager verification under the existing assignment.
Mind(developer estimation): reused NORM-001, task-estimate and accepted seven-job/source-scoped verification lessons; capture none (known documentation scope).

Reviewer/1 agrees **1 point**; initial manager/developer1 preserved. The owner-authorized correction has one known outcome and an established authoritative policy: remove stale publishing-guide duplication while preserving existing release safeguards. TASK-083 (3) covered thirteen guides and wider setup/coverage reconciliation; TASK-086 (3) changed executable policy plus hosted/protection qualification. Neither risk is present in this bounded prose/reference change. Proportional link/anchor and workflow/verifier consistency checks suffice; no Native/package/release work or new obligations. Agreement settles estimation only, not deliverable acceptance; manager verifies this committed record before routine continuation.
Mind(reviewer estimation): reused NORM-001, task-estimate and the original D1/seven-check review context; capture none (known bounded documentation scope).

## Review request
Independent review of exact `918abd3d` versus publisheda5: only works/PUBLISHING.md changes. Confirm the two policy references resolve to accurate seven-job/four-cell guidance and that latest exact-SHA/current-attempt/all-success, no-old-green fallback, three stable runs, build-only separation, tag identity, owner authorization, Trusted Publishing and exact tested-artifact safeguards remain unchanged. Reuse the scoped prose/link/policy checks; no Native, package build or new release qualification. Corrections return directly to original reviewer/1.

## Review
ACCEPT, reviewer/1, exact `918abd3dcfc597c07e67368d5523ea3eca34f3e9` atop published `a5e3190d`. Both ACs PASS, zero BLOCKER/DEBT/SUGGESTION. Independent literal source comparison confirms exactly the two authorized obsolete count/matrix substitutions and all other guide bytes/publication safeguards unchanged. Onlyworks/PUBLISHING.md changed; live bytes equal submitted revision, diff/whitespace check PASS.

Three local link targets/anchors independently verified, including both new hosted-execution-selection references. Maintained guide states seven jobs/four portable cells/Linux3.11/3.12/3.13+Mac3.12 and matches accepted086/current workflow/verifier policy. Corresponding current-spec publishing mirror has no obsolete count assertion and needs no edit. Latest exact-SHA/current-attempt/all-required-success/no-old-green fallback, three stable runs, manual build-only separation, tag/version/owner checks, Trusted Publishing and exact tested-artifact restrictions remain byte-preserved. No runtime/workflow/version/package/tag/PyPI/protection change or new release/Native/CI replay justified.

Original TASK081 D1 is addressed by this documentation-only deliverable; manager owns closure and normal Git-only source integration under owner authority. Released1.0.7/tag/artifacts unchanged; no new release claim. Verdict/move committed before handoff; shared index/owner changes preserved.
Mind: reused NORM-001/QUALITY/task-verify and original D1/approved seven-check policy context; capture none (routine DRY documentation reference, no new reusable finding).

## Decisions
Source: TASK081 reviewer/1 publication-readiness ACCEPT/D1 at3467a14f. Reason: unchanged publishing procedure duplicates superseded counts/matrix while actual verifier/protection and current testguide are accurate. Benefit: avoid misleading future publishers without unnecessary repeated CI work. Activation condition: after1.0.7 publication, at the next approved documentation maintenance opportunity; manager revalidates scope/current policy and settles estimate before assignment. No new release gate or promise of immediate implementation.

Owner activation authority: "lets do this, it does not require new release, right" (2026-12-23). Manager confirms Git-only publishingguide maintenance, no version/tag/package rebuild/publication. Settled estimate beforeimplementation per retainedtaskcondition; independentreview afterproportionatedocschecks, directcorrectionsoriginalR1/no extraapprovalhop. Historicaldebtorigin preserved; futureactivation wording above superseded bythisactualactivation.

Manager initialreviewrouting: exact918abd3d doc-onlysource onpublisheda5, intendedreviewer/1, agreed1pt preserved. Inspecttwo affected fragments andbyte-preserved publishingguards; adequate3localanchorlinks/diff/current7-name4-cell consistency checks proportionate. No Native/build/version/tag/package/releasegate requested. Standardreadonlyindependentreview/directcorrectionloop; managerpublicsourceintegration afterACCEPT.

## Closure
Manager CLOSED after independent reviewer/1 ACCEPT exact918abd3dcfc597c07e67368d5523ea3eca34f3e9; bothACs checked/zero findings, initial/agreed1 preserved. Exacttwo stale publishingcount/matrix fragments nowreference maintainedhostedCIpolicy; allother publication safeguards byte-preserved,3localanchorlinks/current7-name4-cell consistency PASS. Current-specmirror inspected/unchanged. Publicmain normalfastforwardpushnow918abd3d; ONLYworks/PUBLISHING.md differsfromreleaseda5. No product/workflow/version/dependency/packagebuild/tag/PyPI/publication/Native change or newrelease. Existingv1.0.7continues topointa5 and published1.0.7distributions unchanged. Normalpushserver7expectedcheckswarningpreserved; ordinaryCI maytriggerautomatically, but no releasequalification/matrixrerun was imposed fordocs-onlytask.

Localmain source/historyconsolidation includes reviewed publicdoccommit asparent plus currenttaskhistory; no branch/PR created orowner/LICENSE/sharedindex change. TASK081 D1 resolvedpostrelease bythis task, withoutretroactive1.0.7source/artifact changes. No debt/future finding remainsfrom088, no furtherimplementation/review or package release needed. Mind: reused D1/currentpolicy and proportionatedocsverification; capture none (known duplication corrected).
