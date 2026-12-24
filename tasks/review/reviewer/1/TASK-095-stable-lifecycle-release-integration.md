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
- [ ] Integrate only accepted TASK-091–094 work and accurate concise docs; select next available 1.0.x patch after checking availability, preserve published 1.0.7 and unchanged dependencies unless separately authorized.
- [ ] Qualify changed real Native properties through existing isolated mock jobs/cases: Pi managed first-run/resume, OpenCode pending-work quit with another session preserved, stable ID/private generation/worker lifecycle across representative switches; retain existing all-five/cycle/MCP/automation coverage without new matrix/jobs/all-pairs.
- [ ] Full portable checks/required branch coverage, fresh docs-inclusive offline wheel/sdist verification, packaged runtime/resources/licenses/SDK/entrypoint and source parity pass on exact candidate; no owner-profile tests or paid inference.
- [ ] Bounded privacy delta covers changed source/docs/probes and final distributions/public CI evidence, classifies owner-home/toolchain/profile path metadata and states residual access/format limits; no raw owner data or blanket absence claim.
- [ ] All seven protected checks match policy; obtain three complete successful seven-job runs on one final main SHA, then exact-source build-only Release and independent final readiness/artifact/privacy acceptance. Unexecuted capacity-cancelled jobs are not passes.
- [ ] Accepted readiness hands off explicit manager post-closure obligations: apply/archive CHANGE-021 with base checks, authorized tag/Trusted Publishing, verify actual published bytes/provenance, then safe branch/PR cleanup preserving history/owner changes. Do not mark future delivery actions already complete.

## Progress
Initial technical readiness is submitted for independent review on exact **0b22fb707515f769b3c4f7117c021aa4f286fb2c**, public/main and live product source. No source changes or extra Native/tests were made for submission. Accepted TASK-090–094 dependencies are closed; approved CHANGE-021/e7c64ae3 remains the requirement source pending manager application. Initial manager/prior agreed5 and revised agreed8 are preserved below.

**Final-source CI credit:1/3.** [CI51468045320 attempt2](https://github.com/neprel/git-harness/actions/runs/51468045320/attempts/2) is SUCCESS with all seven effective required jobs. Only MacNative newly executed in attempt2; six passing executions carried from attempt1, independently checked by R1. The earlier unacquired Mac attempt is ENVIRONMENT history, not a functional failure. Watch45138 retired. Manager owns sequential MAIN2/MAIN3 on this frozen SHA; no duplicate watcher, source edit or developer dispatch.

| Current evidence | Exact scope/result |
| --- | --- |
| Linux Native [17718458958](https://github.com/neprel/git-harness/actions/runs/51468045320/artifacts/17718458958) |17adapter+3integration+4foundation PASS, zeroF/E/skip, all roots0. All5MCP actualtoolresult/nesteddiscovery/no-preview-write/native0/2requests/0rejects; actual loopback/child IPv4-IPv6-DNS denials. |
| Mac Native [17720564323](https://github.com/neprel/git-harness/actions/runs/51468045320/artifacts/17720564323) |17adapter+3integration PASS, zeroF/E/skip, all roots0. Actual corrected Pi/OC/MCP/default-tool/tmux/stable-generation/saved-worker properties qualify; DarwinARM64. |
| Portable/source |Local7373P/32 Native deselections; branch5528/6470=85.4404946%, combined90.5883%. CI Linux311/312/313 each7359P/85.3941267%branch; Mac3127373P/85.4404946%; all exact0b22/noF/E/skip. |
| Packages |Fresh docs-inclusive1.0.8wheel+sdist offline29/29P locally and BOTH CI312 logs.119 runtime/resources+138 sdist inputs byte-equal;476 live works blobs match source. PlainMCP2.4.0/entrypoint/lock/resources/licenses pass, dependencies unchanged. |
| Owning controls |182 worker/GC/definition/race +295 broader hook/channel/handoff/launch/timer/watcher checks; original lock-cycle GREEN through five outer routes (10 controls). Ruff lint+format12 affected Python paths PASS. Reuse these scope-specific checks; no freshness replay. |

The full TASK-095 source delta is30 product/test/docs paths atop accepted TASK-094 source7e9eaa0d84047075468ae45ff1833acd6a554d7c. Published1.0.7/tag/packages are unchanged. Version1.0.8 was selected after actual candidate404/tag absence; this is not a reservation and manager rechecks before publication.

Material integrated corrections: retain every private-generation binding as ABA refusal evidence and select only exact positively retired former-source locators ([finding](../../../../probes/TASK-095-stable-lifecycle-release-integration/FINDINGS.md)); correct the fresh Pi directory precondition ([control](../../../../probes/TASK-095-stable-lifecycle-release-integration/pi-first-startup.md)) and SDK edit/checkpoint placement after original owner exit ([control](../../../../probes/TASK-095-stable-lifecycle-release-integration/pi-context-edit-ordering.md)); preserve closed worker records until actual exit ([causal control](../../../../probes/TASK-095-stable-lifecycle-release-integration/closed-worker-exit.md)), wait outside target locks and revalidate exact generation/full proof/definition/new-worker scope under final admission/removal locks ([lock-cycle/races](../../../../probes/TASK-095-stable-lifecycle-release-integration/worker-lock-order.md)). Original budgets/finish/checkpoint/identity/receipt/successor guards remain; no registry, daemon, observer, API policy or new public field. Latest unrelated configuration is preserved, changed scope refuses without adoption/retry.

Actual changed Native scope: Pi's supported private managed wrapper selects its verified Node/profile/install root for first launch and resume; actual SDK appends a synthetic empty-error/null edit after A normal exit/positive owner-ended proof, then Core checkpoints its explicit loss/prefix before restore and B resume. This is NOT natural provider-error coverage or TUI resume of the edited A file. OC pending selected-session quit preserves otherSID/shared backend. Representative Claude→Codex real-private-tmux composition verifies actual default general-MCP tools, receiving canonical prefix, visible pane versus backend, stable logical ID/new generation, stale cleanup refusal and saved timer restore/remove with normal exits0. Existing17adapter/3integration/all5MCP coverage remains.

Fixture/access limits: bothOS Node22.19.0/Codex0.180.0/Claude2.1.357/OC2.6.7/Pi1.11.0/AG1.6.3 in approved isolated mocked profiles, no paid inference/owner profiles. Named private-project trust/toolapproval is disclosed; no consent-menu UI coverage or universal/all-pairs promise. Existing MacCodex psutil status/birth fixture is not system-ps equivalence. Separate local standard Linux AGdelivery1P and corrected Pimanaged1P preceded hosted qualification; their containers were removed. No more Native snapshots/replays are needed. Earlier hosted timeout/MCP/instant-worker-check causes remain UNKNOWN; deterministic source defects and new passing cohorts do not retrodiagnose those incidents.

Bounded privacy preparation checks84 changed public paths, safe material probes and distribution text: no confirmed credential-shaped or new literal owner-home exposure. Dynamic home/toolchain/profile/invocation paths are identifying environment/provenance metadata, not automatically secrets. Controlled prompts/dummy credentials are synthetic; no raw owner history or private failure buffers copied/uploaded. No blanket historical/opaque absence claim. Final build artifacts/public logs and any later source delta still require independent final privacy acceptance.

**Held gates:** remaining two complete seven-job greens on the SAME final SHA; exact-source build-only Release, final distribution/provenance/privacy and independent final verdict. Initial review does not authorize a source change, tag or publication. Future manager delivery obligations after accepted readiness remain explicit and unchecked: apply/archive CHANGE-021 with base checks; authorized tag/Trusted Publishing; actual published bytes/provenance verification; safe branch/PR cleanup preserving history/index/owner files. Developer makes no future-completion claim or self-acceptance.

Mind: applied NORM-001 and existing generation/retained-proof lessons. Linked material controls capture the new publication-versus-process-exit and target-lock-order boundary without duplicating transcripts/inventories. History remains in Git/original CI; preserve all raw private data locally.

## Estimation
Developer/1 proposes **5 points**, initial manager **5** preserved. Integrate accepted TASK-091–094 and their changed-property cases into existing isolated jobs, produce a current docs-inclusive patch candidate with fresh offline packages/privacy delta, and prepare the existing exact-source seven-job/readiness route. Component algorithms, their owning negatives and authoring are not counted again; no new matrix/CI policy/SDK work. Main uncertainty is coherence of real lifecycle compositions and final source/artifact/privacy identity. Comparables: completed TASK-081 (5, integrated automation/MCP packages/privacy/three-green readiness) and TASK-071 (5, previous full release integration). Keep manager publication/spec application/cleanup explicit future obligations rather than claiming completed delivery.

Original developer proposal belongs to one TASK-091–095 batch; reviewer agreement is recorded below. This is not product acceptance or implementation activation. Mind: reused NORM-001, approved packet/research and completed comparison outcomes; capture none, planning application only.

Reviewer/1 agrees, 2026-12-23: **5 points**. 5 matches081/071 integration using accepted components and existing jobs/packages/privacy/readiness, without recounting component algorithms or adding a matrix/framework. Proposal4b81a4e2 and approved021 scope reviewed in one response; initial manager points retained. No counter, added obligation or implementation approval. Manager verifies the full committed batch before continuation.

### Affected estimate revision — developer proposal

Developer/1 proposes **8 points** for the materially changed TASK-095; preserve initial manager/prior agreed **5** and the original batch above. The new requirement is the proven cross-process stop/final-checkpoint lock boundary (known-RED6f55, [source/order map](../../../../probes/TASK-095-stable-lifecycle-release-integration/worker-lock-order.md)), not elapsed time or a re-estimate of completed TASK-091–094.

Manager's bounded design uses existing capture/validate/signal under the target lock, wait outside it under the original deadline, then exact generation/full-record/definition revalidation before removal or a commit rebuilt from latest state. The coupling includes stop, GC, predecessor retirement in register, saved-definition removal and the Claude hook's outer publication lock. Uncertainty is the atomic handoff across those outer callers: preserving concurrent configuration/endpoint publication and successor refusal while allowing the original worker's real final checkpoint. No registry, framework, new observer or checkpoint/default/budget relaxation is counted or authorized.

Verification needs the existing deterministic two-process RED/GREEN, changed owner/record/definition and deadline negatives, ordinary parent reaping and exact captured cleanup, plus the already required coherent portable/packages/privacy/affected Native/seven-job readiness route. Reuse adequate unchanged component and isolated observations; do not recount accepted algorithms, completed wrappers/codecs/configuration, prior investigation or documentation work. Existing AG/Claude observation limits stay separate and require bounded outcomes, not a new matrix.

Completed comparables: **TASK-093 (8)** coupled original-generation exit preparation, checkpoint reservation, concurrent publication/status and refusal controls across Core/adapter boundaries; **TASK-081 (5)** integrated already accepted components with packages/privacy/Native/final release gates. TASK-095 now includes a bounded concurrency correction in addition to that integration, with existing mechanisms and established controls, so 8 is proportionate without summing prior completed work. Manager retains final external dispatch/publication authority and verifies the settled affected estimate before product resumption. Mind: apply NORM-001 and the captured generation-versus-label lesson; no new capture or implementation in this estimation step.

Reviewer/1 agrees with the affected proposal: **8 points**, 2026-12-24; proposal71458ae066f2534a1865de6e151f410093121f59. Initial manager/prior agreed5 and original batch remain historical above. The confirmed6f55 cross-process checkpoint/stop cycle materially changes the original integration assumption: atomic capture/wait/revalidate now spans stop/GC, registration retirement, saved-definition commit and Claude outer publication. TASK093(8) is a useful coupled-concurrency comparison; TASK081(5) represents the narrower integration-only baseline. Eight is proportionate for this one coherent lifetime invariant with established mechanisms, not an elapsed-time adjustment or sum of accepted091–094 work. No counter/new requirement, matrix, registry or gate. Unchanged adequate evidence remains reusable; AG/Claude causes and actual corrected qualification stay separate. Manager verifies this committed agreement before lifting the existing product/Native/CI hold; estimate agreement is not patch/readiness acceptance. Mind: reused original-generation and lock-order findings already captured in the linked note; no duplicate capture.

## Review request
Please independently review initial technical readiness on exact0b22, the30-path TASK-095 delta atop accepted7e9, using the approved CHANGE-021 packet and current evidence above. Reuse unchanged accepted091–094/component checks; inspect the added former-source read and phased worker/caller revalidation boundaries and their meaningful negative controls. Current source/packages are unchanged after qualification.

This is the NORMAL initial submission through review/.unassigned, reviewer/1 intended. Technical scope is AC1–4 preparation/qualification and the explicit future-delivery handoff; all acceptance checkboxes are left for the reviewer. AC5/final verdict remains held for MAIN2/MAIN3, exact build-only artifacts/finalprivacy/readiness. Manager post-closure delivery actions are FUTURE, not performed. Corrections return directly to original reviewer/1. No new Native/test/freshness gate is requested absent a concrete finding.

## Review
Pending independent initial technical readiness review; no developer acceptance or closure.

## Decisions
Owner approved CHANGE-021 on 2026-12-23; no product changes preceded approval. Research TASK-090 is separate from the implementation estimate. Existing seven-job policy/three-final-source-green/build-only/privacy/review gates remain.
