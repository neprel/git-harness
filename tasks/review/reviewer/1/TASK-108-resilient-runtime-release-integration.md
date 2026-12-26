---
id: TASK-108
title: Integrate simple history and Claude Inbox release
priority: 1
points: 8
estimate_status: agreed
worker: developer/1
reviewer: reviewer/1
change: CHANGE-023
specs: ["git-harness", "git-harness/FEATURE-005", "git-harness/FEATURE-008", "git-harness/FEATURE-011"]
depends_on: ["TASK-103", "TASK-107", "TASK-109", "TASK-110"]
---
# Objective
Qualify and deliver the coherent simple-history/Claude-Inbox candidate after TASK-110.

## Scope
Use the fully revised [CHANGE-023](../../../../specs/changes/CHANGE-023-resilient-runtime-and-native-inbox/CHANGE.md), including the code inclusion/discard table. Consume110's no-checkpoint chronological collector/runtime-family elimination, accepted103/109 Inbox content and107 short outputs. Preserve ordinary non-Claude behavior; no new daemon/shared-mode/thread bootstrap or repair work for discarded architecture.

Own integrated meaningful portable/coverage, actual Native receiving/history/normal-exit, bothOS/package/privacy/performance and exact-source readiness.110 owns storage/orchestration/source reconciliation algorithms and their causal tests. Reuse unchanged evidence at its real scope. No new dependencies/workflows/matrix, owner profiles, credentials or paid inference. Manager owns external CI and publication; reviewer owns technical verdict.

## Acceptance criteria
- [x]110 is accepted and the integrated candidate meets revised023: no generated agent-runtime/index-runtime or replacement ownership/read-progress store; native/common history and ordinary other-client behavior preserved.
- [x]Claude Inbox fresh/resume/clear/imported/busy submission, actual receiving/reply and complete saved USER history qualify; native consent, user settings/general MCP remain intact.
- [x]Actual unchanged/small-change/large-history measurements demonstrate inexpensive unchanged polling, serial bounded collection and responsive native I/O; restart/cold catch-up, chronological union/dedup/import/legacy recovery pass.
- [ ]Existing portable four cells/85% branch,20 codec routes, five-client native cycle/bothOS regressions, fresh offline29 distributions, source/resources/licenses parity and bounded privacy pass without extra matrix/version gates.
- [ ]Existing seven-job/three-final-SHA greens/build-only/independent-readiness requirements pass on the actual final candidate; no old/source-mismatched credit.
- [ ]Manager-only spec application/archive, tag/publication/PyPI provenance and exact owned cleanup are checked only after actual delivery.

## Progress
Returned by R1 for a concrete hosted portable blocker; the TEST-only correction below is ready for affected review. Earlier local qualification remains scoped evidence; hosted delivery gates remain open. Current product/TEST source is **c5e9c9d8**. It includes accepted110 storage/runtime removal, Inbox/USER support and earlier157 corrections, plus the minimum Inbox closed-read presentation correction. No additional architecture or Native matrix was introduced. Detailed material findings and failed-run limits are in the [probe](../../../../probes/TASK-108-runtime-boundaries/FINDINGS.md); prior progress remains in Git, including `856f01d19b2db267c2dd38f68cf410de71d7c7e8`.

### Hosted correction: optional callback versus Native signal lifetime
CI52024026192 Linux Python3.12 failed the signal test with child1 before SIGTERM: the inline synthetic callback register raised owner_changed. The forced existing-child/parent interleaving reproduces two REDs: helper register captures its old descriptor, existing release/capture gate pauses it, the real parent wait_registration publishes and positively captures that actual child, then helper CAS refuses. One variant replaces selection before release; the foreign bytes must remain exact. No signal mapping defect was demonstrated.

Minimum **TEST** correction catches ONLY owner_changed from the optional synthetic callback, explicitly records refusal, makes no retry/reselect/publication claim and continues the simulated Native lifetime. Actual child os.kill(SIGTERM), Popen returncode -SIGTERM and Core143 are asserted. Other malformed-registration errors still propagate as child1 before signal/capture. Product register/CAS, signal mapping and Native clients are unchanged. The existing child-init mutation-lease and short-life oracles remain and pass.

Checks: two deterministic REDs become3 focused passes;89 owning lifecycle/launch/diagnostics/handoff passes plus6 MCP stdio caller passes;3 focused Python3.12 macOS passes and3 actual isolated Linux Python3.12 passes using existing fresh network-none/current-wheel recipe. Source115/scripts7/TEST357/helper parity passed; exact controlled Linux success26a6dc9610f7 was removed/absence verified. No Native client executed or replayed. Global Ruff/403 format checks pass. Logs `/tmp/task108-hosted-publication-{red,green,affected,312,mcp}.txt` and existing report-root `portable-callback-312.host.log`.

Earlier full7811P/85.2106% and fresh distributions apply to unchanged product c5; current TEST delta has affected checks above, not a relabeled new full run or hosted green. R1's prior READY is historical; hosted gate remains blocked until manager-owned corrected-SHA execution. No active owned handle remains.

### Current checks and package
- Frozen c5 default: **7,811 passed, 32 Native deselected**, 228.59s. Actual branch coverage **5,583/6,552 = 85.2106%**; combined90.3577%. Logs `/tmp/task108-c5e-final-default.txt` and `/tmp/task108-c5e-final-coverage.json`.
- Global Ruff/403 format checks and existing Native requirement map pass. Owning presentation correction:139 affected/27 Python3.12 pass. R1 affected source assessment found no remaining issue; this is not formal108/readiness acceptance.
- Fresh1.0.10 wheel AND sdist pass offline29 checks EACH under Python3.13 AND3.12. Current115 wheel source/resources and133 included sdist source/docs/metadata entries are byte-equal; existing build excludes TEST/scripts. Logs `/tmp/task108-c5e-{build,dist313,dist312}.txt`. Wheel SHA256: `daaf70f6d57e4617a9f920c1a8be9399b21a922433b2ef001b5ec93a877572ba`.
- Earlier full/source-specific results are reused only within scope. Current TEST file parity counts357 tracked files, excluding generated caches; earlier365 counts included caches. Product115, scripts7 and active helper paths were checked before each latest Native execution.

### Actual Native results, separate scoped executions
| Existing scope | Qualified result and limitation |
| --- | --- |
| Five version prerequisites |Each passed against prepared official clients; observed versions are evidence, not product admission gates |
| Claude ordinary/direct-busy/imported/general MCP |Four actual passes across66/62: receiving/reply, complete USER history, clear/resume/imported and busy Inbox submission, repeat, normal0/resources. No replay |
| Antigravity |Existing3 passes/exit0/no private archive; exact successful container removed |
| Codex managed composition |39/8fcbc actual controller AND capsule passed with five expected exits0/0/intentional5/0/0, forced0/remaining0. Original outer pytest FAILED on stale new_owner; d410/4e092 pure offline retained projection revalidated new_frontend. **Not relabeled node/CI pass**; final CI must execute corrected consumer |
| Codex ordinary/MCP |Two actual passes/exit0: receiving/history/empty continuation/views0,0; tool+nested MCP/native0/mock2/no rejection/preview no writes |
| Pi managed/MCP |c30 managed pass: normal-parent4 events BEFORE explicit sync, actual SDK/reload/worker, saved choice/importB/prior+NEW/provider3/history/loss catch-up/repeat/A+B0/no forced. Separate MCP pass/native+audited0/tool+nested discovery |
| OC root/config |254 root and556 launch/config passed, four launches with parent common history BEFORE quit, target/profile/cancellation/Other preservation/normal0 |
| OC SEND/MCP |0f3 SEND passed completed idle/busy/transition0, retired-route zero queue, exact external fixture cleanup, three USER receiving/TUI+backend0/no forced. Separate2b MCP passed/tool+nested/native+audited0/preview no writes |
| OC cold |fe passed first/resumed parent history BEFORE sync, exact bound DB/read-only preview/repeat, candidate/alias recovery once/holds, sameSID old+NEW/provenance, normal0/resources.861 scope cleanup restores the temporary wrapper after attested reads; no freshness replay |
| Five-client cycle |22 passed all six turns/normal exits, parent history BEFORE sync, exact prior event identities/chronology, raw Native prefix, import/loss basis/provider/repeat. Public observations empty; no private pass reconstructed |
| Native MCP/tmux switch |Current c5 actual1 pass/exit0 after fresh current wheel/115/7/357/helper parity. Public closed observation confirms real tool results for Claude/Codex, managed switch, startup defaults, exits[0,0], stable logical ID, changed Native association, saved timer restoration/removal and stale-worker cleanup refusal. Source assertions also qualify strict USER/tool history before phase0 exact external cleanup, and phase1 actual Core parent/different worker UUID/parent cleanup. `consent_menu_coverage=false` remains explicit |

Current successful cycle77e207fcbf69 and MCPd0fdcaf989dc containers were removed and absence verified. MCP report `/private/tmp/gh108-reports-7xpdztn3/native-mcp-switch-c5e.json` contains ONE closed public observation/no private archive; initial notice incorrectly said zero and was immediately corrected. Passing scopes are not replayed for freshness. No active Native/build handle remains.

### Material failures and correction limits
- MCP be60 retained common0 versus exact closed Native49 records/6 events/exact USER+reply/two tool pairs. Its actual supervisor receipt/finalizer branch remains unknown. A separate actual same-child socket-only callback control reproduced removal of presentation metadata, false Superseded/cleanTrue/no read. c5 removes ONLY receipt-tmux authority for Inbox closed READ; endpoint-less legacy checks, current descriptor CAS, ended PID/birth, socket inode/peer, home/context/path/source and clear-compatible SID guards remain. Current changed Native MCP passed; no retroactive cause/pass is assigned to be60/d7e/969p/995/c259.
- Original cycle98 failed a common physical-prefix assertion; its final afterDTO was not retained.22 verifies exact prior IDs/full payload/provenance plus two new receiving IDs and chronological union, retaining raw Native prefix. Actual98 reorder versus loss cause remains unknown.
- Prior Codex3109, Pi338/905 and OCd1/5188/157 failures retain their exact unobserved status/timing/cause limits in the probe. Later controls/corrections do not reconstruct those missing facts. Prior Codex outer consumer failure remains an original pytest failure as above.
- Closed DTO/source evidence is bounded/private and retained before cleanup; raw profiles/requests/transcripts never enter Git/public projections. Existing primary preservation, one-second TERM cleanup and hardkill limits remain. Exact external fixture cleanup is distinct from actual parent-created worker cleanup.

Known reports/private archives remain under `/private/tmp/gh108-reports-7xpdztn3` (pointer `/tmp/task108-current-reports.txt`). Preserve exact failed stopped containers and selected archives, including4e0a3a183f34/c259d0542d07/1d8919039e30/9ccf3ff44fd1/d75a6ea13515/c50570f80ff9 and earlier recorded failures. No global census/GC or owner profile access.

### Hosted integration — manager
Independent readiness at0c062707 reports no local blocker, not formal108 acceptance. Manager pushed that exact reviewed commit by fast-forward from published5d080849; existing [CI52024026192](https://github.com/neprel/git-harness/actions/runs/52024026192) is running on0c06270787c40eade664f5598b65674249e26f15. Workflow lint is green; four portable cells and both Native jobs have started. This is initial hosted qualification, not three-final-source stability or publication. Default branch retains the exact seven required status checks and automatic restricted-tag PyPI environment; no protection or workflow change. Manager owns subsequent evidence/failure classification, final source freeze, build-only/readiness and delivery. Product/tests/docs/workflows stay frozen unless a concrete finding requires correction; developer/reviewer remain available for direct findings, no unchanged Native replay.

### Performance and remaining delivery
Generated JSONL/Core and real SQLite/WAL100/10k-source probes cover initial/change/unchanged CPU-I/O, zero unchanged backup/common body bytes and serial collection. Changed large reads remain full scans1.1796/1.7244s; cold/uninitialized SHM sensitivity did not justify weakening guards. Actual Pi c30 supplies managed4 BEFORE sync/currentSDK/reload/receiving/quit0/no forced. Manager d462/R1 accepts this composition; Python echo proves process isolation only. No10k live-Native UI latency, provider-context, speed quota or bothOS claim.

Latest observed prepared clients: Codex0.180.0, Claude2.1.358, OC2.6.7, Pi1.12.0, AG1.6.4. Fresh owned network-none/capability-restricted containers used unchanged900s/finite mocks/turn quotas. Prepared all-image `sha256:784ddd31fbcd5b13eb13d2106ed9207f755cce10ffbc505c9cd33d4b00186d23` plus fresh verified wheels follows7b; no executed-profile reuse/shared-image mutation. Build28724 was canceled130 at AG download; slow versus stalled remains unknown.

**Next action belongs to manager delivery:** external bothOS Native/four hosted portable cells/seven required jobs/three exact-final-SHA greens/build-only/independent readiness, then manager-only spec application/archive/tag/publication/PyPI provenance. Current local results do not waive them. No self-push/dispatch/watch/publish authority;108 remains incomplete pending those gates.111's global1.91% reduction/no speedup did not satisfy broad aggressive reduction; bdd selected stop, no new task/gate/audit.

Mind: recalled root native-result-retention and [owning discovery/input lesson](../../../../agents/developer/.notes/native-checkpoint-discovery-inputs.md). Captures063ed57d/6e121e99 and the48695537 callback-lifetime lesson preserve causal and actual-Native limits. Existing Git/probe pins carry details; no new archive/inventory/transcript store.


## Review request
Correction to original reviewer/1 after RETURN8d17311e. The hosted failure is classified **TEST** by deterministic real-child/parent CAS reproduction: optional inline hook failure killed the synthetic Native before its intended signal. Current correction preserves actual signal/143, real parent capture, foreign selection, registration CAS and unrelated error propagation; it changes only two TEST files. No product, workflow, docs, package or actual Native source change.

Review the affected correction and existing evidence above. Product remains c5 and packages remain byte-equal. Current TEST/source pin is4869553709371ae335f918b8b41350e389cb695f; no hosted green/full-run claim is made for it. Manager owns ongoing CI and any integration push. No duplicate watch, Native replay, new matrix/dependency/protocol or signal timeout/grace change. Exact failed hosted log stays local; no raw credentials/profile data were copied into Git. Worker returns directly to original R1 and stops after this committed handoff absent another finding. Product/tests/workflows/docs are frozen; no active handle remains.


## Estimation
Initial8 and all prior agreements are preserved. Original103–107 batch:8 agreed; affected109/108 batch3757a820/a1609707:8 agreed, excludes109 algorithm. Narrowed c38 proposal/34553d16 agreement:8, INVALID current basis because it restored excluded RuntimeOwner records;844c89af set pending. The earlier8 responses do not settle the newer no-checkpoint/time-merge scope.

Current manager provisional8 covers remaining integration after110, compared with completed100/095 integration8; it excludes110 algorithm work, accepted components and elapsed diagnostics/CI. Developer proposes110/108 in ONE affected batch, reviewer agrees/counters once, manager resolves/verifies before implementation. No new numerical result is claimed here.

Developer/1 proposes **8 points** for remaining108 in the ONE corrected110/108 batch, preserving initial8 and all superseded agreement history. Consume110's accepted algorithms and retain integrated actual receiving/history/restart/worker regressions, bothOS/four-cell85% coverage, performance/terminal responsiveness, fresh29/source-resource parity, privacy and exact-final-source readiness. Completed TASK-100 and TASK-095 (8 each) are the integration comparables. Exclude110 algorithm implementation, accepted103–109 work and elapsed diagnostics/CI; the old345 agreement is not reused as current authority. Scope basis is the revised84b08cdf packet plus f06121ff's verification wording correction. One reviewer response agrees/counters this13/8 batch before manager prerequisite verification and activation.


Reviewer/1 agrees **8 points** for remaining108 in the ONE corrected110/108 response, 2026-12-26. Completed100/095 (8 each) remain proportional for integrated native/history/worker regressions, existing bothOS/four-cell coverage, actual responsiveness evidence, packages/privacy and exact-source readiness. TASK-110 owns the new algorithms and conversion; accepted components and elapsed diagnostics/CI are excluded. Initial8 and superseded decisions remain history, not the scope basis. The full revised packet passes static review at797ac1c3; all implementation and final qualification gates remain. Manager verifies this committed prerequisite and activates the eligible assignment under the existing owner instruction; no extra generic approval loop or new gate is introduced.

Developer/1 proposes **8 points unchanged** for remaining108 in the ONE TASK111/remaining108 batch. Preserve initial8 and every prior scoped agreement above.110 is now submitted at product b54379de/tests62664dde with7816P/32 Native deselected,204.40s and85.00153045607591% actual branch coverage; independent component ACCEPT53d33ab1 reports all six criteria pass with no remaining finding, pending normal manager closure. Remaining108 still owns integrated Native receiving/history/restart/responsiveness, bothOS/four portable cells, packages/privacy and exact-source readiness under the current contract. Completed TASK-100/TASK-095 (8 each) remain the comparables.111 owns only the bounded test reduction; neither accepted110 implementation nor prior diagnostics/elapsed work is counted again. No new integration scope, dependency, gate or revival of previous Native retry authority is proposed. One response settles this8/8 batch; existing qualification obligations remain.

Reviewer/1 agrees **8 points unchanged** for remaining108 in the ONE TASK111/remaining108 response, 2026-12-26. The scope remains actual integrated receiving/history/restart/responsiveness, bothOS/four-cell coverage, offline packages/privacy and exact-source readiness, comparable with completed100/095 (8 each). Exclude accepted110 implementation and earlier diagnostics or elapsed execution;111 owns only its bounded test reduction and adds no108 dependency/gate by this estimate. No product or qualification obligation is removed, and old Native retry routes are not reactivated. This is the single response to befabe3b, not a second vote on completed work or deliverable acceptance. Manager verifies the settled prerequisites before activation.

## Review
2026-12-27, reviewer/1 — **READY for manager-owned hosted integration; no concrete blocker in the submitted local readiness scope. This is NOT formal TASK-108 acceptance or final release readiness.** AC4–6 remain open.

Reviewed frozen product/TEST **c5e9c9d82abf380c3f28308c6b99762e2d96d5b1** against revised023 and the accepted110 boundary. Reused the owning source/causal assessments and actual client/cycle results at their recorded scopes. The four product files changed since110 remain bounded corrections: actual fresh Codex frontend discovery, qualified prospective-source absence, pending managed capture/terminal diagnostics, and Inbox closed-read independence from presentation hints. The UUID finding is resolved by d7e0e986; strict restored-parent versus external-fixture cleanup and history-before-cleanup oracles remain distinct. No remaining source, contract, privacy or unjustified-complexity blocker was found in this review.

Independently confirmed the current source, tests, docs, scripts and workflow trees equal the qualified revision; all115 wheel source/resource entries match current source and the recorded wheel SHA. Corresponding sdist files match, with no fleet/task/probe/test/private entries in either distribution. The coverage JSON confirms **5,583/6,552 branches =85.2106%**, consistent with the recorded7,811 portable passes. Reused adequate lint/format/map, fresh offline29 under3.12/3.13, generated performance and actual Native proofs; no freshness replay or new Native execution. The current MCP public report has1 test,0 failures/errors/skips, exit0 and one closed observation; private comparison/history payloads are excluded. Failure-retention and signal controls establish their stated boundaries, not universal hardkill or historical-cause recovery.

Evidence limits remain mandatory: Codex's actual controller/capsule pass plus offline corrected projection does not turn the original outer pytest failure into a corrected-node/CI pass. Earlier missing DTOs, liveness and timing are not reconstructed. Generated large-history/SQLite measurements plus actual Pi parent publication/UI progress are the approved composition, not10k live-Native latency or bothOS qualification. Current local results do not satisfy hosted four-cell/bothOS Native, seven-job/three-exact-final-SHA greens, build-only Release, final independent readiness or delivery. Manager may proceed with those existing gates; no waiver, publication or spec application/archive approval follows from this verdict. Keep the task in review until manager dispositions this readiness handoff; no done/close move is warranted.

Mind: recalled [native result/retention separation](../../../../notes/native-result-retention.md) and reused the applicable owning discovery/presentation lesson and prior affected findings. No new concept capture: existing shared lessons already cover these results. Historical component verdicts retain their exact revision/scope.


### Hosted correction — 2026-12-27
**RETURN to developer/1. BLOCKER: hosted Linux Python3.12 signal oracle fails before the signal.** Preserve the preceding c5 local-readiness verdict as historical; AC4 remains unfulfilled. CI52024026192/job160854736735 reports1 failure/7,797 passes: `test_native_signal_exit_status_is_returned` expected143 but got1. The captured child traceback is `tests/support/run_program.py:33` → `session.register` → publication conflict at `session.py:661`; the program never reaches its later SIGTERM action. This does not establish a signal-status mapping product defect. Exact hosted publisher ordering remains UNKNOWN.

Source shows two possible publishers: `RunHarness.discover` can qualify the actual child's argv/process before that child completes its own registration; Core may publish while the child's outside-lock preparation still holds the previous descriptor. Minimum correction work: reproduce that actual parent/child registration interleaving deterministically, classify TEST versus PRODUCT using the resulting evidence, then correct only the owning cause. Preserve expected143, strict publication CAS/foreign-recipient refusals, actual signal execution, child-init/mutation-lock and short-lived capture oracles. No ignored SID-only conflict, blind retry, sleep-based ordering, guard weakening or unchanged CI rerun substitutes for that proof. Return the correction directly to reviewer/1 with its pin and affected checks; manager continues the other existing CI jobs and owns any subsequent push/watch. No additional Native execution is requested by this finding.

Mind: reused native-result/retention separation; child startup failure and later intended signal are separate observations. No novel lesson is established before the controlled interleaving.


### Affected hosted correction review — 2026-12-27
**Finding resolved at4869553709371ae335f918b8b41350e389cb695f. READY for manager-owned corrected-source CI; no remaining blocker in this affected correction. This is not formal108 acceptance or a hosted green.**

Independent source/log review confirms a **TEST modeling defect**: the inline optional synthetic registration callback could abort the simulated Native before its intended signal. The deterministic existing file/flock control pauses child registration after its old-descriptor read, proves the original parent wait_registration actually captured that child, then releases the child into strict CAS refusal. Both unchanged/foreign-successor variants reproduce RED before the correction. The helper now catches ONLY owner_changed, records refusal without retry/reselection/publication success, and proceeds to actual SIGTERM. Tests assert Popen returncode -SIGTERM/Core143, unchanged foreign bytes and propagation of unrelated malformed-registration errors as child1. Product CAS and signal handling are unchanged. This establishes the fixture boundary; exact ordering of the original hosted run remains unobserved.

Inspected the two TEST-file delta and supplied logs:3 focused passes,89 affected lifecycle/launch/diagnostic/handoff passes,6 MCP caller passes,3 Python3.12 macOS passes and3 isolated Linux Python3.12 passes. Confirmed product/docs/workflow/package-configuration trees equal c5. Earlier full coverage/distribution/Native evidence remains scoped to unchanged product; these checks are not a new full-suite or hosted-CI result. Preserve the original CI failure. Manager may push and qualify the corrected final SHA through the existing gates; no unchanged retry, Native replay or gate waiver is requested. Task stays in review pending manager disposition and final readiness.

Mind: recalled the shared optional-callback/Native-lifetime lesson captured from this actual control in [owning discovery inputs](../../../../agents/developer/.notes/native-checkpoint-discovery-inputs.md); no duplicate capture.

## Decisions and history
Owner's operative goals include runtime-family removal, Claude socket and five-second timestamp-oriented collection WITHOUT persistent source checkpoints. Preserve behavior/data rather than restoring the removed owner ledger. Chronological common merge does not alter native files or guarantee native shared-view synchronization.

Prior approvals/formal reviews/estimate history/Native outcomes and uncommitted-evidence pointers are recoverable verbatim at `aece3085a043087599c3c22c489ae90c81fb60f4:tasks/work/developer/1/TASK-108-resilient-runtime-release-integration.md` (44,058 bytes/221 lines). This record is compacted and substantively reconciled under the newer owner request, not a waiver of prior failures. No new archive/proof file is created.

TASK105's broader shared-daemon/detach requirement is excluded from delivery, so its closed record is not a current dependency; no historical verdict is revoked.104/106 are historical implementation inputs;110 replaces their incomplete/runtime/checkpoint portions.103/107/109 dependencies preserve selected Inbox/presentation content;109's cursor-transition machinery is retired when110 replaces persisted progress.
