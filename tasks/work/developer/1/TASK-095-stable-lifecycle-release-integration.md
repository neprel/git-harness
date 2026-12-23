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
ACTIVE integration checkpoint `43d89e058c2c448a86945af8059c2f97599a13c7` atop accepted7e9 (nine version/Native-fixture paths, no Native executed). PyPI public metadata lists1.0.7, candidate1.0.8 API returns404 and remote v1.0.8 tag is absent (2026-12-24); selected1.0.8 without changing dependency lock entries. Recheck availability before publication; this is not a reservation. Existing Pi first/resume case now routes through a private supported managed-wrapper installation and native SDK no-content context edit; OpenCode first managed-launch case gains two-SID pending-work quit; existing timer-switch composition gains stable-label/fresh-generation/stale-cleanup assertions. These are authored, not actual qualification.

Initial portable run was stopped after known failures to inspect them:512 PASS/3 failed/32 deselected, no coverage-pass claim. Two TEST failures are deliberate Git-handoff setup missing `git add -f` under approved094 directory-ignore policy. One PRODUCT candidate: repeated real Core/codec cycle reaches `former native history context is ambiguous` after repeated same-source registration generations. Existing retained selection includes the owner in its ambiguity tuple, while publication retains multiple generations even for byte-identical origin/runtime locators. Investigate minimum exact-source refresh/deduplication; preserve distinct-profile ambiguity and original receipt/worker authority. No guard weakening, Native retry or historical owner-cause claim. Full lint and format378 files PASS before these controls; full portable/fresh package/privacy/bothOS/CI remain open.

Mind: NORM-001, approved021 scope, TASK-090 source limits and shared runtime/config-identity lesson recalled. Capture the retained-source finding only after causal controls establish the correct boundary; no redundant routine artifacts.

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
