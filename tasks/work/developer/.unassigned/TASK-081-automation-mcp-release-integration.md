---
id: TASK-081
title: Integrated automation/MCP release
priority: 1
estimate_status: agreed
points: 5
worker: developer/1
reviewer: reviewer/2
change: CHANGE-018
specs: ["git-harness/FEATURE-011#R2", "git-harness/FEATURE-011#R3", "git-harness/FEATURE-011#R10", "git-harness/FEATURE-011#R8", "git-harness/FEATURE-011#R9"]
depends_on: ["TASK-074", "TASK-075", "TASK-076", "TASK-077", "TASK-078", "TASK-079", "TASK-080", "TASK-082", "TASK-083", "TASK-084", "TASK-085", "TASK-086"]
---
# Objective
Integrate the approved feature set and independently accepted TASK-083 documentation into fresh distributions, exact-source CI and accepted release readiness.

## Scope
Documentation authoring now belongs to owner-requested TASK-083 after implementation CI success; consume its accepted result without duplicating that work. Select next actually available1.0.x version and build fresh wheel/sdist/locked dependencies. Use approved020 seven-job Linux/macOSARM flow, four qualified portable coverage cells >=85%, latest Native/mock-provider acceptance/history cycle and proportional new MCP/automation proofs. Manager owns main integration, three full exact-final-main greens, build-only Release, final independent verdict, authorized tag/Trusted Publishing and postrelease cleanup; no newPR/extra branch qualification by default.

## Acceptance criteria
- [ ] TASK-083 is closed and the release source/packages include its accepted current README/docs; no publication before documentation completion.
- [ ] Fresh wheel/sdist clean offline installations, resources/licenses/SDK dependencies/entrypoints and full affected requirements/branch coverage pass; no stale artifact claims.
- [ ] All required implementation tasks successfully closed; bothOS Native integration/common history cycle and new representative MCP/automation behaviors verified with isolated latest clients and mocks, no owner profiles/paid inference.
- [ ] Final exact main source has three complete seven-job CI greens and successful build-only Release; independent reviewer accepts publication readiness and scope. Manager executes remote steps without a fresh generic publication request.
- [ ] After accepted gates, approved current-spec application/archive and authorized publication/cleanup are executed by manager with original evidence/history/unrelated edits preserved.

## Progress
Queued; begin only after dependencies close and manager/worker activation under the existing assignment rules.
Mind(manager): NORM001 and existing native-oracle/binding/lifecycle research notes reused; capture none (approved scope allocation).

## Review request
Initial submission to review/.unassigned with exact task-owned revision, affected checks and minimal evidence; manager routes reviewer2. Corrections return directly to original reviewer2. Final integrated gates remain in081, not repeated component-wide inventories.

## Review
Pending.

## Decisions
Owner approved exact independent-PASS CHANGE018 packet ddf6436f4e5755f1ea7c51f94f5cb44974529618 on2026-12-22, including SDK/dependency and36-point plan. This assignment grants routine implementation, relevant isolated tests/local task-owned commits and corrections without intermediate approvals. Do not stage peer work, mutate owner profiles, use real inference, install an additional dependency/framework, push/tag/publish or create PRs. Escalate material scope/risk/effort changes under PLANNING; stop after sufficient acceptance. Manager owns remote integration/release. Preserve confirmed source/uncertainty/history/cleanup boundaries.

Owner-approved CHANGE019 adds TASK-082 (3 points) as required integration scope: corrected artifact ignores/history default and explicit Git inclusion docs. Apply approved018 before019 at closure to preserve composed FEATURE006. Total initiative estimate49 points (prior46+0823); existing081 estimate/gates unchanged.

## Estimation
Developer/1 proposes **5 points**; initial planning **5 points** preserved. Named reviewer: reviewer/2. This is a current remaining-release prerequisite, not product acceptance or retrospective agreement.
Reuse reviewed nine-job CI, provisioning, offline distribution checks and manager-owned exact-main/publication route. Work is coherent docs/version/package integration plus representative new automation/MCP proof and honest source/mode/OS mapping; component defects remain direct owning corrections, not new infrastructure here. Comparables: TASK-071 (5, same documentation/package/release boundary) and TASK-070 (5, proportional shared native/cycle integration). Assumes those established mechanisms remain applicable; material new platform/protocol gaps require scope disposition, not silent expansion.
Mind(developer estimation): recalled NORM001, saved-config-runtime-identity, worker-termination-cleanup and native-oracle-contract using focused rg/semtools retrieval; capture none (sizing approved scope, no new reusable technical finding).
Reviewer/2 agrees **5 points** (initial 5 preserved). Reuses `TASK-073` nine-job ARM CI and offline verifier while `TASK-080` absorbs five-client MCP discovery risk; remaining human docs, version/wheel/sdist/SDK-lock packaging, representative automation/MCP proofs, and exact-main release gates directly match comparable `TASK-071` (5) and `TASK-070` (5). Mind(reviewer/2): reused NORM-001, `portable-native-fixture-preconditions`; capture none.

Verification placement (manager2026-12-22): TASK079 actual tmux integration node test_explicit_run_owns_new_windows_and_continues_after_mcp_eof may use existing native opt-in selection because portable cells lack that optional tool. TASK081 MUST explicitly execute it in both existing prepared Linux/macOS native jobs, retaining real new-window/EOF/normal-exit controls. All generic MCP protocol/process/ten-tool checks remain portable; missing-tmux operation-specific refusal stays portable. No new job or acceptance waiver; inspect/update existing selection/completeness controls as affected.079 must still pass the real owned tmux control on bothOS using approved isolated tooling before component acceptance.

Owner delivery sequence (2026-12-22): after implementation and a successful CI run, update README and affected user documentation with the latest verified features and current setup/usage before release. Reconcile examples with implemented CLI/MCP behavior, saved trigger lifecycle and history-ignore default; remove obsolete claims without claiming unverified behavior. This is existing081 documentation scope, agreed5 unchanged. Final exact-source main CI/build/review/tag gates apply to the resulting documentation-inclusive release source; earlier implementation CI is not substituted for final source qualification. No publication before documentation completion.

Owner task split (2026-12-22): documentation moved to dedicated TASK-083, after implementation CI success and before release.081 now depends083; earlier combined-docs wording/unchanged-estimate statements are historical and superseded by this split. Initial/agreed5 preserved; reopen ONLY081 estimate (pending) with new083 pending in one bounded developer/R2 batch.080 continues unaffected. Final exact-source CI/build/review/tag gates unchanged; do not double-count documentation effort.

## Estimation revision after documentation split
Developer/1 proposes **5 points** for revised integration; initial/agreed **5** preserved as history. Named reviewer reviewer/2. TASK-083 owns ALL post-CI README/docs authoring;081 consumes accepted docs and does not count that work. Remaining scope still spans fresh version/SDK distributions, exact-source portable/branch gates, proportional saved-trigger/MCP plus bothOS Native/cycle selection (including079 owned tmux node), and manager-owned exact-main3greens/build-only/final readiness/publication handoff. Reuse established nine-job/offline mechanisms; comparables TASK-070 (5, shared Native integration) and TASK-071 (5, release boundary) support5 despite the removed docs because packaging/selection/qualification remains a coherent integration task. Component defects stay direct owning corrections; no new CI framework assumed.
Mind(developer estimation): reused NORM001, portable/native fixture and MCP CLI lifetime notes; capture none (no new technical finding).
Reviewer/2 agrees **5 points** for revised integration (initial/prior agreed 5 preserved as history; zero double-counting of `TASK-083` docs authoring). Even consuming accepted `TASK-083` docs read-only, remaining scope covers fresh `1.0.x`/SDK-lock wheel/sdist offline checks, explicit both-OS native CI wiring for `TASK-079`'s real owned-tmux node plus representative saved-trigger/MCP/history-cycle proofs, 6-cell portable >=85% branch gates, composed `CHANGE-018`/`CHANGE-019` archival, and exact-main 3x9-job CI/build-only Release readiness — aligning with `TASK-070` (5, no docs) and `TASK-071` (5) rather than a 3-point slice. Mind(reviewer/2): reused `NORM-001` and `mcp-cli-boundary-review`; capture none.

Owner pre-release cleanup requirement (2026-12-22): dedicatedTASK084 must close before publication.081 consumes its accepted result; cleanup work/estimate is separate,081 implementation scope and agreed5 unchanged. No history rewrite or automatic deletion quota is authorized.

Owner pre-release privacy requirement (2026-12-22): TASK085 must close before publication, checking history-testing data across public source/history and relevant public artifacts without exposing candidate values. Confirmed unresolved leaks block release; no automatic public history rewrite.085 execution/estimate is separate;081 agreed5 consumes its accepted result.

TASK085 post-closure classification follow-up (reviewer/2,2026-12-22): nonblocking DEBT is dispositioned into this existing081 final privacy-delta obligation, not a new audit/release gate or085reopening. Explicitly classify owner-home toolchain/cache/executable paths and the small set of profile-directory references outside the repo (safe sources: TASK053PROPOSAL/owner-profile-import-metadata/closedrecord and TASK052browser-live-observability-limitation). R2 reports1128publicfiles with home-prefix references; profile metadata has hashes/counts/booleans only, not transcript content, and username matches the public author handle. These are identifying environment/provenance metadata, not established credentials/transcript leaks; assess disclosure/minimization honestly in final source/docs/artifacts without copying raw values. Use generic placeholders for new user-facing examples where appropriate, preserve necessary provenance and generated absolute-invocation contract. No blanket historical redaction/historyrewrite or productbehavior change is authorized.081 agreed5/scope remains unchanged; source findingID TASK085 supplement is retained here as the concrete action/disposition. Mind(manager): reused accepted privacy boundaries and supplemental classification evidence; no new general knowledge beyond existing scoped audit lesson.

Owner newCIpolicy scope (2026-12-23): requestedCHANGE020 reducesmatrix/requiredchecks9→7 withMac3.12only/Linux3versions.086addedrequireddependency; finalrequiredcount references become7 ONLYafter020approval/implementation/qualification, all otherreleasegates unchanged. Reopenonly081affectedestimate with086batch, preserveinitial/prioragreed5; no reestimate083/closedwork. No silent waiver undercurrent9-job policy while020draft.

## Estimation proposal after owner matrix change (2026-12-23)
Developer/1 proposes **5 points** for affected final integration; initial/prior agreed **5** preserved. Named estimation reviewer: reviewer/1. TASK-086 owns all matrix/verifier adaptation and manager owns exact-name protection migration; TASK-083 owns documentation authoring, with no double counting here. Consume their accepted outputs, rebuild/version clean wheel+sdist, retain SDK/resources/entrypoints and >=85% coverage, wire existing bothOS owned-tmux and proportional saved automation/MCP/history proofs, perform final privacy delta, and hand off exact-source three full CI greens/build-only/readiness to manager. Approved CHANGE-020 would change required count to seven, not remove any retained-job or release safeguard. TASK-071 (5, same packaging/release boundary) and TASK-070 (5, integrated Native/history checks) remain appropriate analogies. Fewer Mac allocations do not remove packaging/privacy/integration uncertainty; no elapsed-effort re-estimate.
Mind(developer estimation): reused NORM001, accepted MCP lifetime and bounded privacy-audit limits; capture none (known scope allocation).

Reviewer/1 agrees **5 points** for the affected final-integration estimate (initial/prior agreed5 retained). Excludes all086 matrix/verifier changes and083 documentation authoring; consumes their accepted results. Remaining fresh SDK/version/packages/resource/entrypoint work, bothOS owned-tmux and representative automation/MCP/history selection, privacy delta and exact docs-inclusive stability/build/readiness handoff remain a coherent integration slice comparable to TASK071 (5) and TASK070 (5). Removing two portable Mac allocations changes the gate set, not these integration uncertainties. No double counting, elapsed-effort adjustment, new proof gate or second estimation round. Required count becomes seven only under approved/implemented020; all retained gates remain. Estimation is not product/release acceptance or implementation authority while scope prerequisites are pending.
Mind(reviewer/1 estimation): reused NORM001, task-estimate and established MCP/privacy/release boundaries; capture none (known scope allocation).

Current operativeCIpolicy: approved020 targetsevenexactrequiredchecks/fourportablecells, twoMacallocations, allretainedgatesrequired.086implementation/qualification/protectionmigration precedes final releasecredit; earliernine/six statements remain historical decisions superseded by ownerpolicy. Agreed0815 reconfirmed179ccbf, no docs/086implementationdoublecount; finalsameSHAthree fullseven-jobgreens/build-only/privacydelta/readiness/tag remainmandatory.
