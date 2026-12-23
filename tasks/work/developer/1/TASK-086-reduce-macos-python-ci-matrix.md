---
id: TASK-086
title: Consolidate CI to Linux three-version and macOS Python 3.12 matrix
priority: 1
estimate_status: agreed
points: 3
worker: developer/1
reviewer: reviewer/1
change: CHANGE-020
specs: ["git-harness/FEATURE-011#R6", "git-harness/FEATURE-011#R8", "git-harness/FEATURE-011#R10"]
depends_on: ["TASK-080"]
---
# Objective
Reduce required CI from9 to7jobs andMacrunnerallocations from4 to2 while preserving the owner-selected coverage and release safeguards.

## Scope
Use approved020 only after its verification/approval. PortableLinux3.11/3.12/3.13 +portableMacARM3.12, lintonce, existingLinuxnative andMacnative separatelyon3.12. Update exact releaseCI requirednames andowningvalidation tests; keep platform/package/coverage/native/oracle/isolation/watchdog behavior unchanged. No paid/selfhostedfallback/runtimeversionban/newprovisioner/retryframework.083owns userdocs; managerowns external same-sourcequalification and exact7-name protectionmigration beforefinalpublication.

## Acceptance criteria
- [ ] Workflow collects exactly4portablecells and7requiredjobs; noMac3.11/3.13 allocations, all3Linuxversions remain. Existing85%branchgate andDarwin-only tests remain inMac3.12; packagechecks eachOS3.12/offlinecache preserved.
- [ ] verify_release REQUIRED_CI_JOBS matches exact7 workflow names; missing/failed/cancelled/skipped/wrongSHA/wrongworkflow/latestfailedrun remain rejected. No oldgreen fallback ortemporary protectiondisable.
- [ ] Both nativejobs/allfiveMCP/historycycle, actions/versions/watchdogs/isolation/cleanup remain; no productruntime ordependency change. Affected CI/release/matrix/negativechecks andworkflowlint/requirements pass, independentreview accepts exactsource.
- [ ] Coherent seven-job qualification and exact7-check branchprotection migration are completed bymanager beforefinalrelease; actualENV failures remain explicit, no waivedretainedjob.081consumes this result andfinaldocs-inclusive gates remain.

## Progress
Active: approved020(ownerexactmatrixdirective+R1staticPASS0324286), settled0863/0815 batch179ccbfaverified committed/liveparity.083safecheckpointd3920c6e and worker switchagreement1f1b preserved;083queueduntil086closure. Implement minimalfour-cell/seven-job workflow+exactreleasegates/owningnegativechecks, no Native/provisioner/product/dependency/oracle changes. Managerowns actualqualification/protectionmigration; no remote mutation byworker.
Mind(manager): reused approved020/sourceCIguard and releasehistory; no new reusablelearning atactivation.

## Review request
Initialsubmission normalreviewinbox/reviewer1, correctionsdirectsame reviewer. Exactsource/affected checks; manager externalqualification/protection results remain explicit, no duplicateNative matrix/proofartifacts.

## Review
Pending.

## Estimation
Pending developer/reviewer batch086+affected081. Initialmanager3; prior0815 preserved. Scope is narrow establishedworkflow/gate adaptation, not a newCIenvironment; judge actualverification/protection risk with analogies.

## Decisions
Owner explicit2026-12-23 matrixchoice: Mac3.12only, allthreeLinuxversions. Draft020coordinates overlap with018Feature011; no implementationuntilapproval+estimation. No newPR/push/Native/profilemutation byworker; managercontrolsremote/protection. No closing/skipping otherreleaseobligations.083edits mustbe preserved on any agreedsafe switch.

## Estimation proposal after owner matrix change (2026-12-23)
Developer/1 proposes **3 points**; manager initial **3** preserved. Named estimation reviewer: reviewer/1. Narrow established CI-matrix and exact required-name adaptation: retain all Linux versions, one macOS portable cell, both Native jobs, offline packages/85% branch/negative release gates, and verify collection/completeness without runtime changes. Main uncertainty is coupling between workflow names and release-verifier negative controls; manager owns external availability/protection migration, not a new worker framework. Comparable TASK-073 (8) introduced watchdog/offline/ARM architecture plus consolidation, substantially broader; TASK-082 (3) matches bounded configuration generation plus preservation/negative checks. Assumes approved CHANGE-020; estimation does not authorize draft implementation.
Mind(developer estimation): reused NORM001 and existing CI/protection/availability boundaries; capture none (known mechanism sizing).

Manager policy approval record (2026-12-23): CHANGE020approved under ownerexplicitmatrix instruction and independentR1PASS; exact0324286cFeature011 retained.083safecheckpoint d3920c6e/1f1b12ee and switchagreement received.086remainsqueued until proposed086/081estimatebatch settles and manageractivates; no product/source/protection edit yet.

Reviewer/1 agrees **3 points** for this batch (initial manager/developer3 retained). The deliverable adapts an established matrix and exact release/protection-name coupling with preserved negative controls; it introduces no platform/provisioner/oracle/framework. TASK073 (8) included watchdog/offline cache/ARM migration and is materially broader; TASK082 (3) is a useful bounded configuration/preservation analogue. Existing seven-job qualification/protection migration remains manager-owned; availability is an external gate, not speculative new worker infrastructure. Agreement assumes exact owner-approved020 and does not grant implementation or accept the deliverable.
Mind(reviewer/1 estimation): reused NORM001, PLANNING/task-estimate and existing CI availability/identity boundaries; capture none (bounded known-scope sizing).

Manager activation (2026-12-23): estimateprerequisite VERIFIED179ccbf0863/0815agreed;020approved and083safe switch agreed. Assignmentauthorizes routine scopedimplementation/isolatedowningchecks/localcommits/corrections, no intermediategrants. Initialreview normalinbox/R1; preserveall existing docs/source/owner/indexchanges, no newPR/push/protection/platform/paidresources withoutmanagerroute. Do not wait for another genericownerapproval.
