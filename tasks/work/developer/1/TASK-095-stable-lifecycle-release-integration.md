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
Current observer outcome: CI51450285310/main/push/attempt1 exact7a25beb65ecdb09e97d96a1a20f69c2a51e51d2d has five jobs PASS (lint+all four portable cells), **LinuxNative FAILURE**, macOSNative functional job still active. Solewatch2024 continues; no duplicate/retry/cancel/Native by reviewer. Full7/readiness/release remain unqualified.

Original Linux artifact17711444840/[job158989724180](https://github.com/neprel/git-harness/actions/runs/51450285310/job/158989724180): Codex3P/Claude4P/OpenCode5P/Pi1MCPP+1managedF/shared integration3P/foundation4P; Antigravity aggregate is **incomplete**, not inferred P/F counts. Pi1.11.0 now advances past earlier startup into actual controller.py636→core120 failure: public sync --json returns nonzero immediately after SDK no-content edit production/prefix assertion, before resumeB. Earlier source-flow assertions cover managed environment, first turns/reload/normalquit/timer end and cold materialization, but no complete Pi managed/resume gate PASS. Public failure facts have target/owner present, owner_alive/probe_available/probe_idle true and trusted/view_exited true; these are retained observations, not proof of the failed sync's exact subpredicate. Actual sync exit/stderr/diagnostic and final cleanup remain UNKNOWN publicly; no transfer of old missing-parent cause. AG closed watchdog record: case antigravity-delivery, phase primary-exit, result incomplete, TimeoutExpired/exit124/900s, captured_cleanup_complete:true. This establishes only watchdog outcome/last durable phase, not current stack/deadlock/product cause or functional PASS. No AG MCP/checkpoint qualification inferred from missing aggregate counts.

Current Linux original ZIP retained once at /var/folders/_c/9qkspkfn7pl3m133nn9666g40000gn/T/review095-ci51450285310-d4hee9a6/17711444840.zip. Direct developer/manager actual-failure notice follows committed checkpoint; preserve both independent boundaries/limits, no new Native/retry/timeout/source change by reviewer. Mac outcome will be assessed from the same sole watch as soon as complete.

Original portable artifacts17711279125(311),17713400687(312),17712267577(313) report Linux7310tests/0F/0E/0skip/85.3060587%branch each. Macartifact17712387685 reports7324tests/0F/0E/0skip/85.3529044%branch; all four commits exactly7a25. Original ZIPs retained once locally. Whole7/readiness/stability/release not yet qualified; previousd015 material failure remains source-scoped below.

CURRENT corrected candidate **7a25beb65ecdb09e97d96a1a20f69c2a51e51d2d** atop public/qualified-attempt d0151b1a; two TEST paths only. First Pi A now selects its existing launch directory before the configured `selected/` state directory exists. The actual extracted argv/public CLI planning control is RED exit2 before/GREEN exit0 without state creation after; full lifecycle/Pi-launch/Pi-native-owning modules144P, Ruff2P. R1 inspected/no affected flag (source discussion87d8f3d6); [causal finding](../../../../probes/TASK-095-stable-lifecycle-release-integration/pi-first-startup.md). B resume, runtime/defaults/wrapper/Node/profile/SDK/history/exit guards/workflow/package inputs unchanged. Actual wrapper-first/SDK-edit/resume qualification still required; do not infer the unretained hosted root exit code.

Prior **CI51447086884 exactd015** is terminal4jobP/1LinuxNativeF/2Mac ENV acquisition cancellations, sole watch75413 retired. [Linux original artifact17709599782](https://github.com/neprel/git-harness/actions/runs/51447086884/artifacts/17709599782):16adapterP/1Pi managedF +3integrationP +4foundationP. Pi1.11.0 first view exits before required observation; target absent, no helper/closed controller/root exit/stderr/cleanup reason, underlying actual values UNKNOWN. Pi MCP passes separately. Linux OpenCode five cases include pending-quit/other-SID/shared-server assertion; Claude→Codex case reports stable ID/fresh generation/stale cleanup refusal, tool results/prefix/timer restoration/removal/exits PASS. These positives remain source-scoped. Versions .180/.357/2.6.7/1.11/1.6.3 on Linuxaarch64; confinement receipts retain loopback/child denial. No raw private buffers uploaded.

Linux portable311/312/313+lint PASS: originals17710811673/17710113194/17711286157 each7309P/noF-E-skip/85.3060587%branch/d015;312 fresh1.0.8dist29P (46 opt-in deselections),311/313 build deliberately skipped. MacNative158978865091/Macportable158978865199 were never acquired (empty steps, original hosted-runner/ARMcapacity annotations, cancelled22:09:17Z): no Mac execution, failurecause or package/cleanup proof. R1 terminal checkpoint58a69b27 releases CI task writes; no watcher remains assigned. Next cohort must use coherent corrected source; no automatic unchanged retry or old-source Mac replay requested.

Preparation retained: next available1.0.8 selected after PyPI1.0.7/candidate404+tag absence; dependencies unchanged, recheck before publication. Candidate16paths atop accepted7e9; normal seven-job workflow/node map unchanged. Full local portable7323P/32 Native deselections (207.86s), combined90.5385%, actual branch5466/6404=85.3529044%; stale TEST fixture repaired without runtime relaxation. Runtime former-source ambiguity correction preserves every generation binding/Claude ABA refusal proof, selects only exact positively retired ownerless source locators, and leaves ordinary adapter/launch guards effective. [Material control](../../../../probes/TASK-095-stable-lifecycle-release-integration/FINDINGS.md); full read/worker/Claude owning cohorts passed. No final technical acceptance implied.

Fresh docs-inclusive offline wheel+sdist29/29P,119runtime+138sdist source/docs/resources/licenses byte-equal to d015 and unchanged under7a25; plainMCP2.4.0/entrypoint/lock/source checks PASS. Full Ruff379/lint_workflows/requirements PASS; SDK JS syntax/owning181P+readiness46P controls passed. Only stale untracked top-level1.0.6 artifacts removed; historical directories preserved. The final TEST-only correction needs no new package/freshness replay. Exact current source/install parity remains required before Native execution.

Bounded preparation privacy covered75 changed public paths+final testing guide, material findings and distribution text: no confirmed credential or new literal owner-home/toolchain exposure; dynamic invocation/profile paths are environment/provenance metadata, not automatically secrets. Fixed synthetic prompts/dummy credentials do not establish an owner transcript. No blanket historical/opaque absence claim. Final public CI/Native/build artifact privacy and later source delta remain independently checked before release.

NEXT manager's existing normal seven-job route on7a25 for actual changed properties/bothOS qualification. Initial readiness submission follows adequate actual evidence. Full7/three final same-SHA greens/build-only/independent readiness+artifact+privacy/spec/tag/publication/cleanup remain OPEN; future delivery steps are not complete. No further local Native/full replay absent a concrete finding. Mind: applied NORM-001/source-retention lessons; captured source-vs-ABA distinction and first FILE-parent precondition in linked findings, no owner incident cause inferred.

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
