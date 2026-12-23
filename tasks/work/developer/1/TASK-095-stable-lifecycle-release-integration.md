---
id: TASK-095
title: Integrate stable lifecycle fixes and prepare patch release readiness
priority: 1
points: 5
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
- [ ] Integrate only accepted TASK-091–094 work and accurate concise docs; select next available 1.0.x patch after checking availability, preserve published 1.0.7 and unchanged dependencies unless separately authorized.
- [ ] Qualify changed real Native properties through existing isolated mock jobs/cases: Pi managed first-run/resume, OpenCode pending-work quit with another session preserved, stable ID/private generation/worker lifecycle across representative switches; retain existing all-five/cycle/MCP/automation coverage without new matrix/jobs/all-pairs.
- [ ] Full portable checks/required branch coverage, fresh docs-inclusive offline wheel/sdist verification, packaged runtime/resources/licenses/SDK/entrypoint and source parity pass on exact candidate; no owner-profile tests or paid inference.
- [ ] Bounded privacy delta covers changed source/docs/probes and final distributions/public CI evidence, classifies owner-home/toolchain/profile path metadata and states residual access/format limits; no raw owner data or blanket absence claim.
- [ ] All seven protected checks match policy; obtain three complete successful seven-job runs on one final main SHA, then exact-source build-only Release and independent final readiness/artifact/privacy acceptance. Unexecuted capacity-cancelled jobs are not passes.
- [ ] Accepted readiness hands off explicit manager post-closure obligations: apply/archive CHANGE-021 with base checks, authorized tag/Trusted Publishing, verify actual published bytes/provenance, then safe branch/PR cleanup preserving history/owner changes. Do not mark future delivery actions already complete.

## Progress
ACTIVE coherent candidate `e00ff36eea812ef0e200785b75b43a20a9ae75cc` atop accepted7e9 (13 changed paths). Selected1.0.8 after PyPI latest1.0.7/candidate404 and absent remote tag; lock dependency entries unchanged. Availability is not a reservation and must be rechecked before publication. Existing Pi first/resume case now uses the supported private managed-wrapper tree and native SDK no-content edit; OpenCode first managed-launch case holds two SIDs before quit; existing timer switch checks stable label/fresh generation/stale cleanup. These are authored, not Native qualified. No Native client executed.

Initial portable stopped on known failures:512P/3F/32deselected, no coverage claim. Two TEST handoff setups now deliberately `git add -f` ignored selected config. PRODUCT retained-source ambiguity has a causal owned-process RED and minimal read-only fix: all bindings retained (including Claude ABA refusal evidence); exact former-source locators coalesce only after all present owners positively end, returning no runtime owner. Live/unknown/distinct source contexts still refuse; absent/foreign-boot owner gives no inactivity authority. [Material finding/control](../../../../probes/TASK-095-stable-lifecycle-release-integration/FINDINGS.md) links source tests. Local-state45P; Core codec-cycle+managed-run122P; Claude ending/targeted/start90P; final fixture/local-state/ending75P; full lint/format379 files PASS. Direct R1 boundary discussion supports this restricted direction, not formal acceptance.

Full portable/branch coverage is running again with fail-fast on exact current source. Fresh docs-inclusive1.0.8 wheel/sdist built; standard locked-cache preparation/offline distribution checks in progress. Old untracked top-level1.0.6 pair removed only; historical build directories preserved. Next: finish portable/packages/source parity/privacy, then hand coherent exact source to manager for existing seven-job changed-Native route. No manager CI/stability/build-only/privacy-final/spec/tag gates completed or waived.

Mind: recalled NORM-001/TASK-090/source-retention/runtime-identity lessons. Captured the read-selection vs ABA-refusal distinction in the linked material finding; no owner incident cause inferred.

## Estimation
Developer/1 proposes **5 points**, initial manager **5** preserved. Integrate accepted TASK-091–094 and their changed-property cases into existing isolated jobs, produce a current docs-inclusive patch candidate with fresh offline packages/privacy delta, and prepare the existing exact-source seven-job/readiness route. Component algorithms, their owning negatives and authoring are not counted again; no new matrix/CI policy/SDK work. Main uncertainty is coherence of real lifecycle compositions and final source/artifact/privacy identity. Comparables: completed TASK-081 (5, integrated automation/MCP packages/privacy/three-green readiness) and TASK-071 (5, previous full release integration). Keep manager publication/spec application/cleanup explicit future obligations rather than claiming completed delivery.

Original developer proposal belongs to one TASK-091–095 batch; reviewer agreement is recorded below. This is not product acceptance or implementation activation. Mind: reused NORM-001, approved packet/research and completed comparison outcomes; capture none, planning application only.

Reviewer/1 agrees, 2026-12-23: **5 points**. 5 matches081/071 integration using accepted components and existing jobs/packages/privacy/readiness, without recounting component algorithms or adding a matrix/framework. Proposal4b81a4e2 and approved021 scope reviewed in one response; initial manager points retained. No counter, added obligation or implementation approval. Manager verifies the full committed batch before continuation.

## Review request
Normal initial submission to review/.unassigned after applicable component checks; corrections return directly to reviewer/1. TASK-095 holds integrated/final release gates; component acceptance must state any explicitly integrated verification limits.

## Review
Pending deliverable.

## Decisions
Owner approved CHANGE-021 on 2026-12-23; no product changes preceded approval. Research TASK-090 is separate from the implementation estimate. Existing seven-job policy/three-final-source-green/build-only/privacy/review gates remain.
