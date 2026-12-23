---
id: TASK-083
title: Refresh README and user documentation after implementation CI
priority: 1
estimate_status: agreed
points: 3
worker: developer/1
reviewer: reviewer/1
change: CHANGE-018
specs: ["git-harness/FEATURE-011#R2", "git-harness/FEATURE-001", "git-harness/FEATURE-004", "git-harness/FEATURE-006", "git-harness/FEATURE-013"]
depends_on: ["TASK-080", "TASK-082", "TASK-087"]
---
# Objective
Explain the latest independently accepted implementation and verified setup in README and user docs before release. The owner-authorized documentation-start exception permits work while the remaining macOS acquisition/CI gate is pending.

## Scope
Extract existing081 documentation scope, not a new feature. Update root/product README as applicable, feature/value/use-case overview and affected CLI/configuration/watcher/timer/history/MCP/manual-testing guides. Explain recipient versus command path bases, one-shot inactivity/rearm, --save/--remove/stop/restore, local five-client MCP setup/new tmux window, startup/refusal limits, and default history ignores with explicit Git inclusion. Preserve verified portability and truthful supported modes; no native-version pins, unproven historical fix claims, product changes or process documentation expansion. Approved019 governs history-ignore details;018 governs automation/MCP. No duplication of081 packaging/CI/release work.

## Acceptance criteria
- [ ] Implementation dependencies080/082/087 are closed; owner-authorized sequencing exception permits documentation while currentCI51313079679 exact1ad has6PASS and onlyMac3.12ENVunexecuted. Reconcile approved020 implemented seven-job matrix/source-ready086 without claiming its external qualification/protection closure. Record actual source/run/coverage limits; finalsame-source CI/release gates remain mandatory.
- [ ] README and affected user docs describe latest verified features, practical setup/use cases and internally consistent examples matching installed/current CLI and actual native MCP setup; obsolete claims/links are corrected.
- [ ] Saved lifecycle, local configuration/normal trust, operational limits and explicit history Git inclusion are accurate; no secrets/owner-profile changes or unverified behavior claims.
- [ ] Proportional documentation/link/help/example checks and independent reviewer acceptance pass on exact source.083 closes before081 final release qualification; final CI/package checks include the documentation revision.

## Progress
**Resumed by agreed safe resequencing; documentation reconciliation active.** Preserved source `d3920c6e5db4a4d6a7e02ae2607be70b2bc87f6d` has13 doc paths; developer confirmed all live docs byte-identical/no pending edits before activation. Initial/agreed3 unchanged. Closed080/082/087 satisfy implementation dependencies. Approved020/source-readiness086 establishes implemented seven-job/four-cell matrix;086 external coherent7green/protection obligation remains OPEN and is retained by081, not counted as completed.

Current accepted product public1ad/works=c6: actual bothOS17adapter+2cycle includes representative default-MCP Claude→Codex/private-real-tmux switch, strict receiving Unicode/multiline context, visibleTUI/backend identity/pane successor guards and postexit history/worker cleanup. Disclose exact disposable-project trust/tool approvals and consent-menu UI false; no allpairs/long-lived owner-profile or historical-cause claim. Correct docs from nine jobs to seven: Linux3.11/3.12/3.13, MacARM3.12; bothNative jobs remain. Existing preserved feature/saved-trigger/inactivity/history-ignore/MCP docs remain valid; distinguish forthcoming release from published1.0.6.

Original owner sequencing exception and safe pause are preserved in Decisions/Git. CurrentCI51313079679 exact1ad has6PASS and sole Macportable unacquired twice (empty runner/steps, ARMcapacity); selected route STOP. Documentation-start exception applies only to sequencing; no full7green/protection/finalCI/build/privacy/readiness/tag waiver. No new CIwatch or Native replay for docs. Recheck affected matrix/coverage/help/links/examples only, reuse adequate unchanged checks; independent review before081 consumes accepted docs.

Mind(manager): reused scope/fixture/availability boundaries and owner sequencing decision; capture none (safe dependency resequencing, no new product behavior). No owner/profile/framework/product change authorized.

## Review request
Initial submission review/.unassigned, intended reviewer1. Exact documentation revision, implemented source/CI reference, affected docs checks; corrections directly original reviewer. No repeated full Native tests for doc-only edits;081 final gates remain mandatory.

## Review
Pending.

## Estimation
Developer/1 proposes **3 points**; manager initial **3** preserved. Named reviewer reviewer/2. This is documentation-only after080closure and manager-identified successful implementation CI: reconcile README/use cases and affected guides/examples with accepted saved-trigger, MCP and history-ignore behavior; verify links/help and scope without product edits or new Native qualification. Comparable TASK-071 (5) included docs plus version/packages/CI/release, so this extracted prose/example slice is smaller; TASK-044 (13) also included latest-client contract/Native investigation, which083 explicitly excludes. Main uncertainty is editorial consistency across affected guides, not platform support.
Mind(developer estimation): reused NORM001, task-split scope and MCP boundary/scoped-fixture notes; capture none (sizing known scope).
Reviewer/2 agrees **3 points** (manager initial 3 preserved). Extracted prose/example reconciliation across root/product README and affected user guides (saved triggers, five-client local MCP/tmux setup, watcher/inactivity semantics, history-ignore default + explicit Git inclusion) with link/help/example checks is smaller than `TASK-071` (5, docs + packaging/CI/release) and excludes product/Native risk; matches `TASK-082` (3) in bounded effort. Mind(reviewer/2): reused `NORM-001` and `mcp-cli-boundary-review`; capture none.

## Decisions
Owner explicitly requested a dedicated task on2026-12-22 after directing post-implementation/post-successful-CI README/docs update before release. Scope extracted from081;081 now depends083. Task-estimate must settle before implementation; no product/spec expansion, new PRs/push/publication or owner-profile mutation. Manager owns CI scheduling and final release authority.

Manager pre-doc qualification checkpoint (2026-12-23):080closed exact2a770f2e, source differsfrompublic523 inONLYCodexTOMLencoder+owningUnicode test. NormalCI on this correctedcandidate is required before083activation; no retry on superseded523.083scope/agreed3 unchanged, reviewer1 available, priorR2estimatehistory preserved. Final081source includes accepted083docs and requires all existing gates/privacydelta.

Actual pre-doc implementationCI:51272043179 push/main d3b21cc7a8070b92a7c48080dd97e1401c9d36e1 QUEUED, works tree identical to accepted0802a770f2e. Normalnonforce/noadmin push integrated only2works paths (CodexUTF8encoder+owningtest), workflow/outsideworks unchanged and privateprobes/ownerfiles excluded. Server againreported9expected-checkbypasswarning; no gatewaiver/protection-success orreleasecredit. R1 soleobserver; recordactualCI facts here withoutstarting documentation. Activate083onlyafterall9successful actualoutcomes; existingCI failures/capacitylimits preserved in080history. Original https://github.com/neprel/git-harness/actions/runs/51272043179 .

Manager availability disposition: correctedCI51272043179d3 attempt1 has8P/1unacquiredMac3.12C/0failedjobs, bothOSnative/all5MCPactualP. Request ONE job-specific Mac3.12retry on unchangedacceptedsource, preserveeightcompletedresults/notrerun. If runnernotacquiredagainstoproutefornewdisposition, no automaticloop.083documentation staysqueueduntilactualall9success; originalcapacityannotations/attempthistory preserved, no waiver/sourcefix inferred.

Manager disposition after actual attempt2: soleMac3.12 reacquisition againcancelled beforesteps; STOPauthorizedroute/no thirdautomaticretry. Actual8P includingbothOSnative remain; full9CI unresolved solelyunexecutedENVcell. Existing owner sequence "after implementation and successful CI ... update docs" keeps083blocked. Seek only a narrow owner sequencing decision: permit alreadyestimated083docs now whileMac3.12availabilitypending, OR retainstrictsequence/wait. This would not waive any finalsame-sourceCI/build/privacy/review/publication requirement; no docsimplementation beforeanswer. Proposed work remains acceptedfeature README/guide reconciliation perexistingAC, no newtask/estimate.

Owner sequencing decision (2026-12-23): owner explicitly answered "yes" to starting083 before the lastunacquiredMac3.12cell succeeds. This overrides only earlier post-fullCI documentation-start condition; preserves all release verification/approval/privacy gates. Initial/agreed3 and actualscope unchanged, no re-estimate/newtask. Examples must match acceptedimplementedrelease behavior, state operational/trust/lifecycle limits honestly and avoid claiming forthcoming features are already available from published1.0.6. Manager activates existingdeveloper1 assignment; final independentreviewR1 before081 consumesdocs.

Manager agreed safe pause/resequence (2026-12-23): preserve completed13-doc checkpointd3920c6e and developer1f1b12ee switchagreement; queue083 temporarily while active086implements approved020. Add086dependency so finaldocumentationmatrix reconciles to actualseven-job workflow/qualifiedLinux3versions+Mac3.12 before initialdocsreview. Scope/agreed3 and ownerdocs-start exception unchanged, no productchanges/redo completedwriting. Resume083after086closed, checkonlyaffectedmatrix/help/link changes asneeded.

Manager agreed resume (2026-12-23): developer/1 confirmed safe agreement and byte-preserved13-doc checkpoint after087closure. Remove scheduling-only086 dependency; replace with CLOSED087 so docs reflect accepted realistic-coverage result. This does not complete086 or alter its AC4;081 still depends086 and retains exact-seven protection/CI. Existing owner docs-before-lastENVcell authority applies; scope/agreed3 unchanged, no new estimate/owner hop. Atomically reactivate developer/1 and commit before handoff. Final doc claims must distinguish implemented policy, actual scoped qualification and pending release.
