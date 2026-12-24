---
id: TASK-095
title: Integrate stable lifecycle fixes and prepare patch release readiness
priority: 1
points: 8
estimate_status: agreed
worker: developer/1
reviewer: reviewer/1
change: CHANGE-021
specs: ["git-harness", "git-harness/FEATURE-002", "git-harness/FEATURE-003", "git-harness/FEATURE-004", "git-harness/FEATURE-005", "git-harness/FEATURE-006", "git-harness/FEATURE-009", "git-harness/FEATURE-012"]
depends_on: ["TASK-090", "TASK-091", "TASK-092", "TASK-093", "TASK-094"]
---
# Objective
Integrate stable lifecycle fixes and prepare patch release readiness under approved CHANGE-021.

## Scope
Use the approved packet at e7c64ae3554f2a2016c5cb6b8f27f34d7ac4f558, recorded owner approval and linked TASK-090 findings. Preserve all unaffected contracts and use existing mechanisms. No new framework/daemon/registry, owner-profile mutation, live owner history copies, paid inference, PR or qualification branch. Native verification uses approved isolated profiles/mocks.

## Acceptance criteria
- [x] Integrate only accepted TASK-091–094 work and accurate concise docs; select next available 1.0.x patch after checking availability, preserve published 1.0.7 and unchanged dependencies unless separately authorized.
- [x] Qualify changed real Native properties through existing isolated mock jobs/cases: Pi managed first-run/resume, OpenCode pending-work quit with another session preserved, stable ID/private generation/worker lifecycle across representative switches; retain existing all-five/cycle/MCP/automation coverage without new matrix/jobs/all-pairs.
- [x] Full portable checks/required branch coverage, fresh docs-inclusive offline wheel/sdist verification, packaged runtime/resources/licenses/SDK/entrypoint and source parity pass on exact candidate; no owner-profile tests or paid inference.
- [x] Bounded privacy delta covers changed source/docs/probes and final distributions/public CI evidence, classifies owner-home/toolchain/profile path metadata and states residual access/format limits; no raw owner data or blanket absence claim.
- [x] All seven protected checks match policy; obtain three complete successful seven-job runs on one final main SHA, then exact-source build-only Release and independent final readiness/artifact/privacy acceptance. Unexecuted capacity-cancelled jobs are not passes.
- [x] Accepted readiness hands off explicit manager post-closure obligations: apply/archive CHANGE-021 with base checks, authorized tag/Trusted Publishing, verify actual published bytes/provenance, then safe branch/PR cleanup preserving history/owner changes. Do not mark future delivery actions already complete.

## Progress
POST-READINESS DELIVERY: manager closed accepted readiness397e5221 and applied/archived exact approved CHANGE-021 with nine base/approved-content checks at baf2ab69. Tag/PyPI1.0.8 absent before operation; annotated v1.0.8 created and verified exact0b22, normal tag push succeeded. Actual tag Release51486267652 is now in progress (tag-push/Trusted Publishing path), not yet verified published. Build-only51485120128/source/three full7 greens/final acceptance remain immutable. No private task/spec/probe/owner overlays pushed. Reviewer/1 assigned sole publication/artifact/PyPI provenance verification, no replay/tag mutation; cleanup remains future.

**FINAL independent readiness ACCEPT — reviewer/1**, exact0b22fb707515f769b3c4f7117c021aa4f286fb2c/publicmain, version1.0.8, approved021/e7c64ae3;30-path delta atop accepted0947e9. All six criteria pass as readiness/handoff, not future publication. Source/dependencies and revised agreed8(initial/prior5) unchanged. Accepted091–094 and all historical source findings/observations retained through Git and material probes; no old incident-cause inference.

Three complete same-SHA normal seven-job greens: [MAIN151468045320a2](https://github.com/neprel/git-harness/actions/runs/51468045320/attempts/2), [MAIN251474457662a3](https://github.com/neprel/git-harness/actions/runs/51474457662/attempts/3), [MAIN351481495776a1](https://github.com/neprel/git-harness/actions/runs/51481495776). Earlier unacquired Mac cancellations are ENV history; selectively rerun cells actually passed and carried executions were independently distinguished by runner/steps/timestamps. BothOS17adapter+3integration, Linux4foundation, currentPi/OC/defaultMCP/real-tmux/stableID-privategen/savedworker assertions PASS with explicit fixture and producer limits below. Linuxportable7359/85.3941267%branch each311/312/313, Mac3127373/85.4404946%, noF-E-skip. Both312freshwheel/sdist29P. Original run ZIPs retained once locally, no raw private upload.

[Build-onlyRelease51485120128](https://github.com/neprel/git-harness/actions/runs/51485120128) exact0b22/main/workflow_dispatch: identity+build SUCCESS, publish SKIPPED. Actual identity JSON references latestMAIN351481495776attempt1/version1.0.8/modebuild-only. Actual fresh offline29checksPASS. [Originalartifact17727101053](https://github.com/neprel/git-harness/actions/runs/51485120128/artifacts/17727101053) contains exactly wheel+sdist1.0.8; retained once in reviewer095-release51485120128-iih2c0eq. Direct archive inspection without install confirms119 wheelruntime/resources and138 sdist source/docs/lock/licenses/.gitignore inputs byte-equal to exactGit source; UTF8README payload, version/Python/dependencies/entrypoint/licenses/wheelRECORD checks pass. SDKplain2.4.0, unchanged dependency constraints. No framework/tasks/probes/tests/scripts in distributions. No local install/Native/replay/newproofartifact.

Bounded finalprivacy inspects30 changed publicpaths, extracted wheel/sdist text, retained sanitizedCIreceipts and accessible public logs for all attempts of the three qualifying CI runs plus build-only(502 textmembers, no undecodablemember). No private-key/credential-shaped/new literal owner-home signal observed.22 conversation-shaped hits are known source fixture/parser schemas, none in these CI logs/receipts; runner-home/toolchain/cache paths are identifying provenance metadata. No raw owner transcript/private failure buffer exposed in inspected material. Limits: finite patterns/access/formats, no blanket historical/opaque/owner-profile absence claim. Reuses84-path preparation/material controls; finalbuild source and publicevidence delta pass.

Fresh read-only API: mainprotected/exact0b22; requiredchecks exactseven policy names/app15368/strictfalse. No protection mutation; historical normalpush server bypass-warning preserved, not a waiver. Buildwatch15872 exited0/retired, no activewatch. All gates before readiness pass; no tag/publication/specapplication/cleanup performed by reviewer. Manager alone closes readiness then performs the explicit future checklist below. Sharedindex/ownerLICENSE/framework/privateevidence preserved. Mind: reusedNORM001/generation-ABA/workerreaping/diagnosticattribution and existing095lock/exit findings; no duplicate capture.

## Estimation
Developer/1 proposes **5 points**, initial manager **5** preserved. Integrate accepted TASK-091–094 and their changed-property cases into existing isolated jobs, produce a current docs-inclusive patch candidate with fresh offline packages/privacy delta, and prepare the existing exact-source seven-job/readiness route. Component algorithms, their owning negatives and authoring are not counted again; no new matrix/CI policy/SDK work. Main uncertainty is coherence of real lifecycle compositions and final source/artifact/privacy identity. Comparables: completed TASK-081 (5, integrated automation/MCP packages/privacy/three-green readiness) and TASK-071 (5, previous full release integration). Keep manager publication/spec application/cleanup explicit future obligations rather than claiming completed delivery.

Original developer proposal belongs to one TASK-091–095 batch; reviewer agreement is recorded below. This is not product acceptance or implementation activation. Mind: reused NORM-001, approved packet/research and completed comparison outcomes; capture none, planning application only.

Reviewer/1 agrees, 2026-12-23: **5 points**. 5 matches081/071 integration using accepted components and existing jobs/packages/privacy/readiness, without recounting component algorithms or adding a matrix/framework. Proposal4b81a4e2 and approved021 scope reviewed in one response; initial manager points retained. No counter, added obligation or implementation approval. Manager verifies the full committed batch before continuation.

### Affected estimate revision — developer proposal

Developer/1 proposes **8 points** for the materially changed TASK-095; preserve initial manager/prior agreed **5** and the original batch above. The new requirement is the proven cross-process stop/final-checkpoint lock boundary (known-RED6f55, [source/order map](../../../probes/TASK-095-stable-lifecycle-release-integration/worker-lock-order.md)), not elapsed time or a re-estimate of completed TASK-091–094.

Manager's bounded design uses existing capture/validate/signal under the target lock, wait outside it under the original deadline, then exact generation/full-record/definition revalidation before removal or a commit rebuilt from latest state. The coupling includes stop, GC, predecessor retirement in register, saved-definition removal and the Claude hook's outer publication lock. Uncertainty is the atomic handoff across those outer callers: preserving concurrent configuration/endpoint publication and successor refusal while allowing the original worker's real final checkpoint. No registry, framework, new observer or checkpoint/default/budget relaxation is counted or authorized.

Verification needs the existing deterministic two-process RED/GREEN, changed owner/record/definition and deadline negatives, ordinary parent reaping and exact captured cleanup, plus the already required coherent portable/packages/privacy/affected Native/seven-job readiness route. Reuse adequate unchanged component and isolated observations; do not recount accepted algorithms, completed wrappers/codecs/configuration, prior investigation or documentation work. Existing AG/Claude observation limits stay separate and require bounded outcomes, not a new matrix.

Completed comparables: **TASK-093 (8)** coupled original-generation exit preparation, checkpoint reservation, concurrent publication/status and refusal controls across Core/adapter boundaries; **TASK-081 (5)** integrated already accepted components with packages/privacy/Native/final release gates. TASK-095 now includes a bounded concurrency correction in addition to that integration, with existing mechanisms and established controls, so 8 is proportionate without summing prior completed work. Manager retains final external dispatch/publication authority and verifies the settled affected estimate before product resumption. Mind: apply NORM-001 and the captured generation-versus-label lesson; no new capture or implementation in this estimation step.

Reviewer/1 agrees with the affected proposal: **8 points**, 2026-12-24; proposal71458ae066f2534a1865de6e151f410093121f59. Initial manager/prior agreed5 and original batch remain historical above. The confirmed6f55 cross-process checkpoint/stop cycle materially changes the original integration assumption: atomic capture/wait/revalidate now spans stop/GC, registration retirement, saved-definition commit and Claude outer publication. TASK093(8) is a useful coupled-concurrency comparison; TASK081(5) represents the narrower integration-only baseline. Eight is proportionate for this one coherent lifetime invariant with established mechanisms, not an elapsed-time adjustment or sum of accepted091–094 work. No counter/new requirement, matrix, registry or gate. Unchanged adequate evidence remains reusable; AG/Claude causes and actual corrected qualification stay separate. Manager verifies this committed agreement before lifting the existing product/Native/CI hold; estimate agreement is not patch/readiness acceptance. Mind: reused original-generation and lock-order findings already captured in the linked note; no duplicate capture.

## Review request
Please independently review initial technical readiness on exact0b22, the30-path TASK-095 delta atop accepted7e9, using the approved CHANGE-021 packet and current evidence above. Reuse unchanged accepted091–094/component checks; inspect the added former-source read and phased worker/caller revalidation boundaries and their meaningful negative controls. Current source/packages are unchanged after qualification.

This is the NORMAL initial submission through review/.unassigned, reviewer/1 intended. Technical scope is AC1–4 preparation/qualification and the explicit future-delivery handoff; all acceptance checkboxes are left for the reviewer. AC5/final verdict remains held for MAIN2/MAIN3, exact build-only artifacts/finalprivacy/readiness. Manager post-closure delivery actions are FUTURE, not performed. Corrections return directly to original reviewer/1. No new Native/test/freshness gate is requested absent a concrete finding.

## Review
### Initial technical readiness — reviewer/1

**PASS within initial scope; final verdict HELD**, exact0b22fb707515f769b3c4f7117c021aa4f286fb2c,30-path delta atop accepted0947e9. AC1–3 source/changed-property/portable-package criteria pass. AC4 bounded preparation/current public-evidence privacy has no concrete blocker; its checkbox remains open for the explicitly required final build/public-artifact delta. AC5/final readiness remains open for MAIN2/MAIN3, exact build-only and independent final artifact/privacy review. No task movement or release/publication authority follows.

Reviewed integrated source/owning negatives: former-history selection preserves every ABA binding, requires identical source locators and positively ended present owners, never grants ownerless activity/launch authority. Closed publication/lease release no longer imply process exit; original Popen waiter cleans only full captured record after return. Stop/GC and outer register/remove/Claude hook release mutation locks for actual worker finish/checkpoint under the original deadline, then revalidate owner generation/full record/definition/latest state. Final-lock scans cover the previously flagged new-UUID interleaving without signalling/adopting/retrying the new worker. Real two-process checkpoint control spans all five outer routes; meaningful live/unknown/reused/foreign-boot/successor/record/config/deadline/new-start negatives are adequate. Existing182+295/7373 portable and29 distribution evidence reused; no additional test/Native replay needed.

Actual MAIN1 originals on bothOS establish17adapter+3integration; Linux adds4foundation. Source assertions cover managed Pi wrapper/actualSDK edit after endedA/checkpoint+resumeB, OC same-selected-SID pending quit preserving otherSID/sharedbackend, representative realtmux/defaultMCP/stableID-newgen/stalecleanup and savedtimer restoration/removal with native/worker exits0. Docs disclose syntheticSDK-only/not-natural-error-or-editedA-TUI-resume, namedprivateprojecttrust/toolapproval/no consentUI, Mac process-query fixture and non-universal coverage. No unsupported old failure attribution. Version1.0.8 is coherent across metadata/lock/runtime; dependency delta is only project version; previous1.0.7 untouched.

Privacy: reviewed changed source/docs/material findings and already retained public structured CI observations. Fixed mocked prompts/dummy credentials differ from owner transcripts; dynamic homes/toolchain/profile paths are identifying provenance metadata, not automatically secrets. No concrete new secret/raw-owner-data exposure observed in this bounded scope; private failure buffers remain excluded. Reuse84-path/distribution preparation; no blanket historical/opaque/access absence claim. Final build bytes/current-public-log delta still require the existing final review, not a new gate. Manager's explicit future spec/tag/publication/cleanup handoff is accurate and unchecked.

Mind: reused NORM001, generation/ABA findings, native-exit diagnostic attribution and background-child reaping lessons. New closed-publication/process-exit and outer-lock-order material controls already live in linked095 notes; no duplicate capture.

### FINAL verdict — reviewer/1

**ACCEPT readiness; AC1–6 PASS.** Exact source0b22, all three required seven-job greens, latest-CI build-only identity, fresh29 distribution checks,119/138 source byte parity, seven protected checks and bounded final artifact/public-CI privacy verified as above. Initial technical analysis and meaningful negatives remain valid; no concrete unresolved blocker/debt in reviewed scope and no extra Native/test replay. Finite fixture/SDK/privacy/old-cause limits are explicit, not waived product requirements.

Move to done/developer for manager readiness closure. This accepts the future manager-delivery handoff, never claims those future operations done. No owner reapproval/intermediate gate added.

## Post-closure manager delivery — FUTURE, not yet performed
- [x] Apply/archive approved CHANGE-021 with base checks after readiness closure.
- [x] Recheck version/tag availability and push the already authorized exact-source annotated tag; Trusted Publishing outcome still pending verification.
- [ ] Verify actual publication/provenance and downloaded wheel/sdist bytes against that tag run's original artifact.
- [ ] Complete authorized safe consolidation/cleanup preserving source/task ancestry, owner files/index/private evidence.

## Decisions
Owner approved CHANGE-021 on 2026-12-23; no product changes preceded approval. Research TASK-090 is separate from the implementation estimate. Existing seven-job policy/three-final-source-green/build-only/privacy/review gates remain.

## Closure
Manager closed successful readiness on 2026-12-24 after independent FINAL ACCEPTf6d5f3d5 of exact0b22/source1.0.8. All six readiness criteria pass; no blocker/debt. Three exact-main full seven-job greens, build-only51485120128/artifact17727101053/fresh29/source parity/final bounded privacy and exact protection verified. Initial5/revised agreed8 preserved. Post-closure delivery checklist remains explicitly unchecked until manager actually applies specs, publishes/verifies and cleans up; no future action claimed complete by this closure.

Manager applied/archived CHANGE-021 on 2026-12-24: all nine base/approved-byte checks passed after successful readiness closure. Version1.0.8 tag/PyPI availability rechecked absent; publication and cleanup still not performed.
