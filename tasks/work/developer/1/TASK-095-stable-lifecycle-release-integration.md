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
CURRENT QUALIFICATION: [CI51450285310](https://github.com/neprel/git-harness/actions/runs/51450285310) on exact7a25beb65ecdb09e97d96a1a20f69c2a51e51d2d/main/push, two TEST-only Pi first-target setup changes atopd015, supported owning144/CLI planning RED-GREEN and reviewer no concrete flag. No runtime/package/guard change, no claim that original hosted exit was recovered. Prior51447086884 terminal4P/1LinuxNativeF/2unacquiredMacENV remains in history/evidence; actualPi/requiredMac/full7 remain OPEN.

Normal nonforce push emitted seven-required-checks-expected admin-bypass warning; preserved/no protection change or waiver. Public ancestry/live two changed files verified before push; no private records/owner overlay published. Reviewer/1 assigned sole observer; developer source frozen, no duplicate local Native/watch or extra diagnostics gate. Await actual outcomes/standard watchdogs.

CI TERMINAL: [CI51447086884](https://github.com/neprel/git-harness/actions/runs/51447086884), push/main/attempt1 exactd0151b1a4111ee8bd63e147959bbecea055dc912, FAILURE: **4 jobs PASS / LinuxNative FAILURE / 2 macOS ENV-cancelled**. Sole watch75413 exited1 and is retired, no other observer/retry/cancel/Native from reviewer. Public candidate ancestry contains works-only changes; no private overlays pushed. Normal nonforce push's seven-required-check admin-bypass warning remains recorded; protection unchanged/no waiver. Actual full7/bothOS changed-property qualification and all readiness/stability/build/privacy/spec/tag gates remain OPEN.

LinuxNative [job158978865035](https://github.com/neprel/git-harness/actions/runs/51447086884/job/158978865035), original artifact17709599782: adapter16P/1F (Codex3P, Claude4P, OpenCode5P, Pi1MCPP/1managedF, Antigravity3P); shared integration3P and foundation4P. Actual Claude→Codex default-MCP/tmux saved-timer case reports stable_logical_id/private_generation_changed/stale_worker_cleanup_refused true, normal exits/prefix and restoration/removal. OpenCode five cases pass including exact-source pending-quit/other-SID/shared-server assertion; public observations separately expose MCP detail, not every internal predicate. Pi1.11.0 managed first a.wait(idle) fails controller.py532→270: TUI exited before required observation; target_present:false/view_exited:true. Public report has no closed controller/audited exit, helper reason or Native stderr: exact hosted cause/exit/cleanup remain UNKNOWN. Pi MCP success is separate and does not qualify managed wrapper/SDK-edit/resume. Linuxaarch64 versions: Codex0.180.0/Claude2.1.357/OpenCode2.6.7/Pi1.11.0/Antigravity1.6.3; public isolation receipts retain loopback+child-denial controls. Original ZIPs retained locally once; no private buffers uploaded.

Portable Linux3.11/3.12/3.13 and lint PASS. Original artifacts17710811673/17710113194/17711286157 each report7309tests/0F/0E/0skip/85.3060587%branch/exactd015; Linux3.12 original log records46 opt-in deselections and fresh1.0.8wheel/sdist clean-install29P. Build steps are intentionally skipped for311/313, not package evidence there. MacNative158978865091 and Macportable158978865199 concluded cancelled at2026-12-23T22:09:17Z, steps[]; both original check annotations explicitly state job not acquired by hosted runner and macOSarm64 capacity constraints. No Mac checkout/test/package/cleanup or functional failure is established, no release credit.

Supported TEST correction, source discussion only: exactd015→7a25beb65ecdb09e97d96a1a20f69c2a51e51d2d changes first Pi A target argv plus owning regression. Its selected/ parent does not yet exist; explicit FILE violates Core's existing precondition. Captured launch_directory permits normal configuredDIR completion. Actual extracted argv/public--printRED→GREEN+144 owning passes establish the fixture correction, not a retrieved hostedexit or Native wrapper success. Bresume/runtime/defaults/workflow unchanged. R1 inspected/no affected flag, [material finding](../../../../probes/TASK-095-stable-lifecycle-release-integration/pi-first-startup.md); manager owns next coherent-source qualification. Developer/manager received actual failure promptly; no whole-task verdict.

LOCAL PREPARATION READY at `d0151b1a4111ee8bd63e147959bbecea055dc912` atop accepted7e9:16 product/version/test/doc paths, all live byte parity/diff check PASS. Selected1.0.8 after PyPI latest1.0.7/candidate404 and absent remote tag; dependency declarations and locked dependency entries unchanged. Recheck before publication; availability is not reservation. Existing seven-job workflow and acceptance-node map unchanged.

Changed Native properties are authored in existing cases, NOT executed yet: Pi first/resume through supported private managed-wrapper tree, actual SDK-produced synthetic no-content error/edit with unchanged three MAIN requests; OpenCode's first existing managed-launch subcase has two active fixture SIDs and requires selected-only quit settlement/shared backend survival; existing Claude→Codex timer/MCP/real-tmux case requires stable logical label, fresh private generation and stale cleanup preserving successor worker. All old17adapter/three integration cases retained, no matrix/job/node added. Fixture tool approval/trust and known limits remain disclosed. Test-only Pi environment observation uses the existing Darwin procargs reader or Linux environ with exact PID birth, not a generic psutil fallback. SDK Node syntax check PASS; no Native/owner-profile/model calls executed.

Full portable run: **7323 PASS/32 Native opt-in deselections** (207.86s); combined coverage90.5385%, actual branch **5466/6404=85.3529044%**. Earlier known failures are preserved by Git/material finding:512P/3F stopped for classification, then6979P/one stale TEST fixture missing newly required label/generation metadata; corrected full owning cohort181P/four Native deselections and full portable now PASS. Runtime retained-source ambiguity has causal real-process RED and minimal read-only selection correction; every binding/Claude ABA refusal proof remains. Dead/live/unknown/distinct/absent/foreign-boot controls and unchanged Claude negatives PASS. [Finding and constraints](../../../../probes/TASK-095-stable-lifecycle-release-integration/FINDINGS.md); direct R1 discussion supports restricted boundary, not formal readiness acceptance.

Fresh docs-inclusive1.0.8 wheel+sdist standard offline verification **29/29 PASS**, exact candidate parity for119 runtime files and138 sdist source/docs/resources/license files; plain MCP2.4.0 and entrypoint/dependency/resource checks PASS. Final doc-only rebuild is current. Ruff lint/format379 files PASS, requirements PASS; workflow lint PASS (completed exit0). Old untracked top-level1.0.6 pair removed only; historical build directories untouched.

Bounded preparation privacy delta inspected75 changed public source/docs paths relative to published1.0.7 plus the final testing-guide change, this material finding and distribution text. No credential-shaped material or newly literal owner-home/toolchain path metadata found within that scope; new strings are fixed synthetic inputs, code/property names and public source references. Dynamic invocation/native profile provenance is environment metadata, not automatically a secret, and raw private buffers must stay local. This is no blanket historical/opaque absence claim; final public Native/CI/build artifacts and any later source delta remain independently checked before release.

READY FOR HANDOFF: manager's existing normal seven-job route on this coherent source for actual bothOS changed-property qualification. Do not claim NativePASS, seven greens, three-final-SHA stability, final artifact/privacy acceptance, build-only, spec application, tag/publication or cleanup yet. Task remains active; initial readiness review follows adequate actual component/CI evidence, with final external gates held. No further local Native/full replay absent a concrete finding.

Mind: NORM-001, TASK-090 source limits and runtime/source-identity lessons recalled. Captured material read-selection vs ABA refusal distinction in the linked finding; no owner incident cause inferred.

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
