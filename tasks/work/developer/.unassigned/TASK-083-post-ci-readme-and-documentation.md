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
depends_on: ["TASK-080", "TASK-082", "TASK-086"]
---
# Objective
After implementation and successful CI, explain the latest verified features and setup in README and user docs before release.

## Scope
Extract existing081 documentation scope, not a new feature. Update root/product README as applicable, feature/value/use-case overview and affected CLI/configuration/watcher/timer/history/MCP/manual-testing guides. Explain recipient versus command path bases, one-shot inactivity/rearm, --save/--remove/stop/restore, local five-client MCP setup/new tmux window, startup/refusal limits, and default history ignores with explicit Git inclusion. Preserve verified portability and truthful supported modes; no native-version pins, unproven historical fix claims, product changes or process documentation expansion. Approved019 governs history-ignore details;018 governs automation/MCP. No duplication of081 packaging/CI/release work.

## Acceptance criteria
- [ ] Implementation dependencies are closed; owner-authorized sequencing exception permits documentation now on accepted080source2a/publicd3 with CI51272043179 actual8P and onlyMac3.12ENVunexecuted. Record originalsource/run and exact limits; finalsame-source CI/release gates remain mandatory.
- [ ] README and affected user docs describe latest verified features, practical setup/use cases and internally consistent examples matching installed/current CLI and actual native MCP setup; obsolete claims/links are corrected.
- [ ] Saved lifecycle, local configuration/normal trust, operational limits and explicit history Git inclusion are accurate; no secrets/owner-profile changes or unverified behavior claims.
- [ ] Proportional documentation/link/help/example checks and independent reviewer acceptance pass on exact source.083 closes before081 final release qualification; final CI/package checks include the documentation revision.

## Progress
Documentation safe checkpoint: `d3920c6e5db4a4d6a7e02ae2607be70b2bc87f6d`, 13 documentation paths atop accepted080 `2a770f2e`; no product/workflow edits. Root/product README and affected guides cover recipient paths/inactivity, saved lifecycle/restoration, five-client local MCP/trust/new-window boundaries, startup limits, history ignores/explicit Git inclusion, and current verification/manual checks. Features are explicitly newer than published 1.0.6.

Checks PASS: 99 local/published-target links and anchors, 36 shell blocks (`bash -n`), 59 CLI examples against current parser, 4 JSON blocks, 5 MCP examples against advertised schemas, all ten tool schemas; current MCP/watcher/timer help and `uv tool install` help inspected. No Native/client operations. Docs still describe the currently approved nine-job matrix; pending CHANGE-020 is not presented as implemented. Final081 must rebuild documentation-inclusive artifacts and complete all source/CI/privacy/release gates.

Dependencies080/082 closed. Owner's2026-12-23 documentation-start exception applies to corrected implementationCI51272043179 public `d3b21cc7` (works=accepted2a), actual8P/bothOS Native17+MCP5+cycle, soleMac3.12 twice unacquired ENV. No full-nine success or release waiver claimed. On manager's new matrix request, developer agrees to pause safely and temporarily switch to086 ONLY after approved scope, settled estimate and canonical activation; preserve this committed docs revision for final matrix reconciliation. No switch/086 implementation yet.

Mind(developer): reused NORM001 and MCP CLI/native fixture boundaries; capture none (documentation reconciliation, no new general technical finding).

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
