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
depends_on: ["TASK-080", "TASK-082"]
---
# Objective
After implementation and successful CI, explain the latest verified features and setup in README and user docs before release.

## Scope
Extract existing081 documentation scope, not a new feature. Update root/product README as applicable, feature/value/use-case overview and affected CLI/configuration/watcher/timer/history/MCP/manual-testing guides. Explain recipient versus command path bases, one-shot inactivity/rearm, --save/--remove/stop/restore, local five-client MCP setup/new tmux window, startup/refusal limits, and default history ignores with explicit Git inclusion. Preserve verified portability and truthful supported modes; no native-version pins, unproven historical fix claims, product changes or process documentation expansion. Approved019 governs history-ignore details;018 governs automation/MCP. No duplication of081 packaging/CI/release work.

## Acceptance criteria
- [ ] Implementation dependencies are closed and manager identifies a successful CI run on the implemented source before documentation implementation starts; record original run/source link without a new proof artifact.
- [ ] README and affected user docs describe latest verified features, practical setup/use cases and internally consistent examples matching installed/current CLI and actual native MCP setup; obsolete claims/links are corrected.
- [ ] Saved lifecycle, local configuration/normal trust, operational limits and explicit history Git inclusion are accurate; no secrets/owner-profile changes or unverified behavior claims.
- [ ] Proportional documentation/link/help/example checks and independent reviewer acceptance pass on exact source.083 closes before081 final release qualification; final CI/package checks include the documentation revision.

## Progress
Corrected implementationCI51272043179/d3b21cc7 (works=accepted0802a) attempt2 is terminal FAILURE again:8carried successful jobs/1selectedMac3.12 cancelled before runner acquisition/0failed jobs; only selectedjob was retried. ENVIRONMENT availability gap, no product failure; all9success prerequisite NOTmet and documentation remains unstarted. Sole observers77192/8164 retired; manager owns new availability disposition after the authorized retry also failed acquisition, no reviewer retry/cancel/Native.

Queued after closed080/082; agreed3-point estimate settled.080accepted2a770f2e, but fullcorrected implementationCI stillrequired beforedocs start. Manager is routing existingnormal9-jobCI on coherentcorrectedsource; no documentation implementation before actualsuccess. Reviewer/1 intended whileR2 unavailable; no newestimate or ownergrant.
Mind(manager): reused approved scope, latest owner sequencing and proportional verification rules; no new reusable technical finding.

## CI observation
Attempt2 [51272043179](https://github.com/neprel/git-harness/actions/runs/51272043179/attempts/2), unchanged exactd3b21cc7, terminal FAILURE:8carriedP/1selected acquisitionC/0failed jobs. API verified only [Mac3.12 job158388250370](https://github.com/neprel/git-harness/actions/runs/51272043179/job/158388250370) was queued/rerun; the other8successful results were carried, not executed again. Selected job cancelled2026-12-23T07:35:34Z with runner_name empty/steps[]; original check repeats hostedrunner notacquired aftermultipleattempts and macOSARM64capacity notice. Classification ENVIRONMENT/unexecuted: no checkout/tests/coverage/package checks ran, no source defect inferred. Source and accepted080 unchanged. Solewatch8164 exited1/retired; stop this acquisition route per manager disposition, no automatic third attempt/sourcechange/cancel/Native. All9success still NOTestablished;083documentation remains queued/unstarted pending manager availability resolution,081finalgates unchanged. Mind: reused existing availability/retention distinctions; no new capture/proofartifact.

Reviewer/1 sole observer77192, [CI51272043179](https://github.com/neprel/git-harness/actions/runs/51272043179), exact push/main d3b21cc7a8070b92a7c48080dd97e1401c9d36e1; works tree equals accepted0802a770f2e, only2works paths changed versus523 and workflow unchanged. TERMINAL FAILURE at unchangedsource/attempt1:8/9PASS (lint, all3Ubuntuportable, Mac3.11/3.13portable and bothNative),1Mac3.12 acquisition cancellation/0failed jobs. Docs remain blocked; no fullcohort or release credit.
[Linux job158378916791](https://github.com/neprel/git-harness/actions/runs/51272043179/job/158378916791) PASS4m55; [original17637427083](https://github.com/neprel/git-harness/actions/runs/51272043179/artifacts/17637427083) inspected in memory: allfive adapter suites and sharedcycle exit0/noerrors/skips on Linuxaarch64, plus version suites. Every MCP observation has actualnested discovery/config-preview, native+audited0,2mockrequests/0rejections/no writes; consent_menu_coverage:false. Clients Codex0.180.0/Claude2.1.357/OC2.6.7/Pi1.11.0/AG1.6.3. [Ubuntu3.12 job158378916869](https://github.com/neprel/git-harness/actions/runs/51272043179/job/158378916869) original log7065P/41deselected/90.38% +freshwheel/sdist clean-install29P. [Mac3.13 job158378916913](https://github.com/neprel/git-harness/actions/runs/51272043179/job/158378916913) original7079P/27deselected/90.46%. No source edits/retry/cancel/Native from reviewer; same watch continues. Server expected-check warning is preserved above, no waiver/release credit. Mind: reused QUALITY/native oracle/retention and existing scoped MCP lessons, no new capture.

[Mac Native158378916921](https://github.com/neprel/git-harness/actions/runs/51272043179/job/158378916921) PASS11m50; [original17638105355](https://github.com/neprel/git-harness/actions/runs/51272043179/artifacts/17638105355) six JSON reports independently inspected in memory:17adapterP (Codex3/Claude4/OC5/Pi2/AG3)+sharedcycle1P, all exit0/noF-E-skip on Darwin24.6.0/arm64. Same five client versions as Linux; all5MCP report actualnested discovery/real configpreview/native+audited0/2requests/0rejections/no previewwrites, consent_menu_coverage:false. Existing approved Codex psutil7.2.2 process-query fixture remains scoped; no production consent-UI or historical-cause claim. BothOS owning lifecycle/history/normal-exit/cleanup assertions passed; full9still awaits actual Mac3.12. Solewatch77192 retired at terminal, no retry/cancel/Native from reviewer.

Terminal [Mac3.12 job158378916833](https://github.com/neprel/git-harness/actions/runs/51272043179/job/158378916833) cancelled2026-12-23T07:19:02Z before acquisition: runner_name empty and steps[]. Original check annotations explicitly state "The job was not acquired by Runner of type hosted even after multiple attempts" and macOS ARM64 capacity constraints. Classification ENVIRONMENT/unexecuted, not a test/package/coverage failure or inferred product cause. No Mac3.12 checkout/tests/distribution checks ran. Preserve8actualP, no gate waiver; manager owns any selective availability retry. SAME solewatch77192 exited1 at terminal and is retired, no duplicate watch/CIcancel/retry/Native. Minimal original links above are evidence; no copied logs/new proof artifact. Mind: reused existing CI availability/retention distinctions, no novel capture.

## Review request
Initial submission review/.unassigned, intended reviewer2. Exact documentation revision, implemented source/CI reference, affected docs checks; corrections directly original reviewer. No repeated full Native tests for doc-only edits;081 final gates remain mandatory.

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
