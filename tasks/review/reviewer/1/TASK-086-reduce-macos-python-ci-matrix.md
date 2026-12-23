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
- [x] Workflow collects exactly4portablecells and7requiredjobs; noMac3.11/3.13 allocations, all3Linuxversions remain. Existing85%branchgate andDarwin-only tests remain inMac3.12; packagechecks eachOS3.12/offlinecache preserved.
- [x] verify_release REQUIRED_CI_JOBS matches exact7 workflow names; missing/failed/cancelled/skipped/wrongSHA/wrongworkflow/latestfailedrun remain rejected. No oldgreen fallback ortemporary protectiondisable.
- [x] Both nativejobs/allfiveMCP/historycycle, actions/versions/watchdogs/isolation/cleanup remain; no productruntime ordependency change. Affected CI/release/matrix/negativechecks andworkflowlint/requirements pass, independentreview accepts exactsource.
- [ ] Coherent seven-job qualification and exact7-check branchprotection migration are completed bymanager beforefinalrelease; actualENV failures remain explicit, no waivedretainedjob.081consumes this result andfinaldocs-inclusive gates remain.

## Progress
Latest AC4 candidate is normal CI51313079679/exact1ad16284 (works=closed087 c6a93db3, seven-job workflow remains086cda). Attempt2 TERMINALFAILURE6carriedP/1selectedMacportableENV-C/0failedjobs; onlyunexecutedMacportable was retried, bothNative cohorts were not replayed. Actual seven-job green NOTestablished, exactprotectionmigration/readback stillpending; AC4unchecked/taskheldinreview. Solewatch5023 retired, selectedavailabilityrouteSTOP afterrepeatunacquired outcome; manager owns nextdisposition, no reviewerretry/cancel/Native. Closed087 remainsuntouched.

Actual7-jobCI51283198883/exact5a-cda ended5P/2unacquiredMacC/0failedjobs, ENVIRONMENT; no Macsteps ran. AC4 remains blocked, no final acceptance/protectionmigration. Soleobserver86107 retired; manager owns availability disposition, no selfretry/cancel/Native.

Reviewer/1 source-readiness PASS at exactcda59559:AC1–3 verified; AC4 external coherent7-jobqualification/exactprotectionmigration remains pending. Task stays in assigned review, no final ACCEPT/move or gatewaiver.

Ready for initial independent review on exact `cda59559d44ad24dd019d16727a35c775e65082f`, four task-owned paths atop accepted080 `2a770f2e`: portable matrix, exact release required-name set, and two owning test modules. Four explicit portable cells are Linux3.11/3.12/3.13 and macOS ARM3.12; the three existing lint/Native names yield seven retained jobs. No source branch, PR, push, protection mutation or Native execution was created.

Checks PASS: full unmodified `test_ci_release.py` + `test_release_ci_result.py`, **198 passed in7.23s** (`--no-cov`); Ruff lint/format on three Python paths; checksum-pinned actionlint via `scripts/lint_workflows.py`; `report_ci.py --requirements`; isolated-index diff check. Two updated matrix tests first failed against the original six-cell matrix, then passed. Negative controls include missing, duplicate, failed, skipped, cancelled, pending, wrong SHA/run/workflow/latest-failed and retired Mac3.11 job substitution; carried successful attempts remain usable only under existing latest-result rules.

Parsed workflow comparison proves all content outside the portable matrix unchanged from2a, including both Native job steps/actions/Python3.12, version checks, latest-client/all-five MCP/history-cycle selection, isolation/cleanup/upload and watchdogs. Release workflow, package metadata/lockfile, runtime and coverage/Darwin selection are unchanged. Existing distribution steps still run only on Python3.12, now once per retained OS.

**External gates pending:** manager must qualify the coherent seven-job source and migrate branch protection to the exact retained names/app identity. No prior eight/nine-job cohort certifies this candidate. Current old checks were not disabled; no release waiver.081 still requires final docs-inclusive exact-main three complete seven-job greens, fresh packages/build-only Release/privacy delta/independent readiness/tag.083 remains queued with its committed `d3920c6e` docs checkpoint preserved for matrix reconciliation after086.

Mind(developer): reused NORM001, approved020 and existing latest-CI/retention boundaries (`notes/native-result-retention.md`); capture none (bounded policy/name adaptation using established mechanisms).

## CI observation
Latest [CI51313079679 attempt2](https://github.com/neprel/git-harness/actions/runs/51313079679/attempts/2), exact1ad1628455054e7815a8119192476dec7cb83977/main, TERMINALFAILURE:6carried successful jobs/1selected acquisitioncancellation/0failedjobs. API verified only [Macportable158530094042](https://github.com/neprel/git-harness/actions/runs/51313079679/job/158530094042) queued/reran;6passed results carried, notexecuted again. Selectedjob cancelled2026-12-23T11:22:12Z: runner_name empty/steps[], originalcheck says hostedrunner notacquired aftermultipleattempts plusmacOSARM64capacity. ENVIRONMENT/unexecuted: no Macportable checkout/tests/coverage/wheel-sdist checks. No sourcefailure or cancelled-as-pass claim.
Current source bothOS Native17adapter+2cycle(originalring/new087composition)P/exit0/noF-E-skip is scoped evidence already independently assessed in [closed087](../../../../tasks/close/developer/TASK-087-realistic-mcp-and-native-tmux-switching.md), originals [Linux17654202480](https://github.com/neprel/git-harness/actions/runs/51313079679/artifacts/17654202480)/[Mac17653604544](https://github.com/neprel/git-harness/actions/runs/51313079679/artifacts/17653604544). Lint/all3Linuxportable P; Ubuntu3.12 original7129P/90.38%branch/freshdistribution29P. Currentworkflow hash equals reviewed086cda, exact7names retained, accepted087 adds component coverage without a newjob. None substitutes for the missing retained Macportable gate or protectionmigration. Same solewatch5023 exited1/retired; no newwatch/retry/cancel/Native/privateupload. Manager selectedroute stops here perdisposition; no furtherattempt initiated. Mind: reused existing scoped-result/availability/retention lessons, no newcapture/proofartifact.

[NormalCI51283198883](https://github.com/neprel/git-harness/actions/runs/51283198883), push/main5a832f80f89a19e4ccfa0a0ba2d750093324dea4/attempt1, works+ci.yml equal reviewedcda59559. API independently confirms exactly7names/fourportablecells: Linux3.11/3.12/3.13,Mac3.12,lint,bothNative; noMac3.11/3.13jobs. TERMINAL FAILURE5P/2acquisitionC/0failedjobs: allLinuxportable,lint,LinuxNative passed; bothMac jobs cancelled before acquisition. No successful fullqualification or productfailure inferred. Solewatch86107 retired; AC4 qualification/protection remains pending.
[LinuxNative158415649456](https://github.com/neprel/git-harness/actions/runs/51283198883/job/158415649456) PASS4m38, [original17642251301](https://github.com/neprel/git-harness/actions/runs/51283198883/artifacts/17642251301)10JSON inspected in memory:17adapterP(Codex3/Claude4/OC5/Pi2/AG3)+cycle1P+versions4P, exit0/noF-E-skip, Linuxaarch64/kernel7.0.0-1020-azure. All5MCP actualnested configpreview/native+audited0/2mockrequests/0reject/no writes; consent_menu_coverage:false. Versions0.180.0/2.1.357/2.6.7/1.11.0/1.6.3. [Ubuntu3.12 job158415650216](https://github.com/neprel/git-harness/actions/runs/51283198883/job/158415650216) original7067P/41deselected/90.38% (85%required), freshwheel/sdist clean-install29P. Existing lifecycle/history/exit/cleanup assertions retained; no missingMac results inferred. No reviewerretry/cancel/Native/source/protection edits; original pushwarning remains/no waiver. Mind: existing oracle/retention/availability lessons reused, no new capture or proofartifact.

Terminal original Mac [portable158415649893](https://github.com/neprel/git-harness/actions/runs/51283198883/job/158415649893) and [Native158415650018](https://github.com/neprel/git-harness/actions/runs/51283198883/job/158415650018) each CANCELLED2026-12-23T08:23:53Z with runner_name empty/steps[]. Both original check annotations explicitly report hostedrunner notacquired aftermultipleattempts and macOSARM64capacity constraints. Classification ENVIRONMENT/unexecuted: neither checkout, portable tests/coverage/distributions nor MacNative cases ran; no cause transfer from older cohorts. Preserve5actualP, exactseven-name expansion verified; coherent seven-job success NOTestablished, no protection update or task/release waiver claimed. Originalsource5a832f80/attempt1 unchanged. SAMEwatch86107 exited1/retired; no retry/cancel/Native/newwatch byreviewer. Manager availability/protection route remains next; source-readinessAC1–3 remains separate from unmetAC4. Mind: reused existing acquisition/retention distinctions, no new capture/proofartifact.

## Review request
Initial submission to review/.unassigned, intended reviewer/1. Review exact `cda59559` and four changed paths with the affected controls above; return concrete corrections directly. Manager qualification/protection results remain pending and explicit, not worker-claimed acceptance. No repeated Native matrix, package rebuild or proof artifact is needed for unchanged runtime/build logic; final081 owns the integrated release gates.

## Review
SOURCE REVIEW PASS, reviewer/1, exact cda59559d44ad24dd019d16727a35c775e65082f; final task verdict pending AC4. All four task-owned paths inspected against accepted0802a770f2e and approved020. Workflow uses only four explicit include cells (Linux3.11/3.12/3.13,MacARM3.12); direct independent parsed comparison confirms every other workflow field unchanged. Seven generated job names exactly equal REQUIRED_CI_JOBS. Both native3.12 jobs, allfive MCP/history selection, actions/uv/platform/isolation/cleanup/watchdogs, per-cell85% coverage/Darwin tests and eachOS3.12 offline wheel/sdist steps remain. All four live files match submitted source; no runtime/dependency or release workflow delta.

The release validator changes only its required-name set; existing exact workflow/SHA/latest-run/attempt/completeness/duplicate/non-success rejection logic remains. The two owning modules preserve prior failure controls and add explicit cancelled and retiredMacname substitution refusal; matrix collection tests now assert exactly four cells/seven names. Adequate submitted198P/Ruff/actionlint/requirements evidence reused in scope; independent static Python check of full parsed workflow/name set/live parity PASS. No new Native, full suite/package replay or proof artifact justified.

AC1–3 pass. AC4 is a real pending manager-owned obligation: qualify this coherent seven-job candidate and then migrate protection by removing only obsolete Mac3.11/3.13 required names, preserving remaining names/app15368/enforcement and strictfalse. Current nine-name protection is manager-reported existing state, not claimed as migrated. Final acceptance will inspect actual original CI/protection results; unit/static checks do not establish it. Final docs-inclusive sameSHA3x7greens/build-only/privacy/independent readiness/tag obligations remain in081. No source/protection edits or new approval gate introduced by reviewer.

Mind: reused NORM001, QUALITY, approved020 static review and existing latest-CI/availability/retention lessons; no new reusable finding or duplicate capture. Continue only the assigned pending evidence assessment when available; no watcher or Native launch from this source review.


## Estimation
Agreed **3 points**, initial manager3 preserved; affected081 agreed5 settled in179ccbfa. The proposal and reviewer rationale remain below; no estimate reopening.

## Decisions
Owner explicit2026-12-23 matrixchoice: Mac3.12only, allthreeLinuxversions. Draft020coordinates overlap with018Feature011; no implementationuntilapproval+estimation. No newPR/push/Native/profilemutation byworker; managercontrolsremote/protection. No closing/skipping otherreleaseobligations.083edits mustbe preserved on any agreedsafe switch.

## Estimation proposal after owner matrix change (2026-12-23)
Developer/1 proposes **3 points**; manager initial **3** preserved. Named estimation reviewer: reviewer/1. Narrow established CI-matrix and exact required-name adaptation: retain all Linux versions, one macOS portable cell, both Native jobs, offline packages/85% branch/negative release gates, and verify collection/completeness without runtime changes. Main uncertainty is coupling between workflow names and release-verifier negative controls; manager owns external availability/protection migration, not a new worker framework. Comparable TASK-073 (8) introduced watchdog/offline/ARM architecture plus consolidation, substantially broader; TASK-082 (3) matches bounded configuration generation plus preservation/negative checks. Assumes approved CHANGE-020; estimation does not authorize draft implementation.
Mind(developer estimation): reused NORM001 and existing CI/protection/availability boundaries; capture none (known mechanism sizing).

Manager policy approval record (2026-12-23): CHANGE020approved under ownerexplicitmatrix instruction and independentR1PASS; exact0324286cFeature011 retained.083safecheckpoint d3920c6e/1f1b12ee and switchagreement received.086remainsqueued until proposed086/081estimatebatch settles and manageractivates; no product/source/protection edit yet.

Reviewer/1 agrees **3 points** for this batch (initial manager/developer3 retained). The deliverable adapts an established matrix and exact release/protection-name coupling with preserved negative controls; it introduces no platform/provisioner/oracle/framework. TASK073 (8) included watchdog/offline cache/ARM migration and is materially broader; TASK082 (3) is a useful bounded configuration/preservation analogue. Existing seven-job qualification/protection migration remains manager-owned; availability is an external gate, not speculative new worker infrastructure. Agreement assumes exact owner-approved020 and does not grant implementation or accept the deliverable.
Mind(reviewer/1 estimation): reused NORM001, PLANNING/task-estimate and existing CI availability/identity boundaries; capture none (bounded known-scope sizing).

Manager activation (2026-12-23): estimateprerequisite VERIFIED179ccbf0863/0815agreed;020approved and083safe switch agreed. Assignmentauthorizes routine scopedimplementation/isolatedowningchecks/localcommits/corrections, no intermediategrants. Initialreview normalinbox/R1; preserveall existing docs/source/owner/indexchanges, no newPR/push/protection/platform/paidresources withoutmanagerroute. Do not wait for another genericownerapproval.

Manager AC4 route: source-readinessPASS28539afb permits normal mainCI qualification of cda59559-equivalent candidate, exactly4authorized workflow/validator/testpaths versuspublicd3; no docs/probes/owner changes. Keep existingprotection9/app15368/strictfalse until actualseven-jobgreen. Then update onlyrequiredcheckset to7retainednames, preservingapp/strict/admin/otherprotection, independentlyreadbackbeforefinal086acceptance. No temporarydisable/force/adminbypassflag or extraPR/branch. Accepted083docscheckpoint remainslocal/queued.

Actual AC4qualification: CI51283198883 push/main5a832f80f89a19e4ccfa0a0ba2d750093324dea4 QUEUED; works+ci.yml exactcda59559, only4authorizedpaths integrated, no privateprobes/docs/owner overlays. Normalnonforce/noadminpushagainserverwarned9expectedchecks becausephysicalprotectionremains9pendingmigration; preservewarning/no gatewaiver. R1soleobserver verifiesactual7jobexpansion/results; protectedcheckupdate onlyaftercoherent7green, finaltaskverdictheld. Original https://github.com/neprel/git-harness/actions/runs/51283198883 .

Manager source scheduling after owner087approval: current51283198883only5Linux/lintP+2MacunacquiredC, sourceAC1–3PASS/AC4held unchanged. Do not spend anotherunchanged old-source fullNative retry while087newcases are being scoped/estimated. Qualify the coherent integrated source once087ready through existingsevenjobworkflow; actual7green+exact7check migration stillneeded for086finalverdict. PreservecurrentCI/source evidence, no target/guardwaiver.
