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
Queued after closed080/082; agreed3-point estimate settled.080accepted2a770f2e, but fullcorrected implementationCI stillrequired beforedocs start. Manager is routing existingnormal9-jobCI on coherentcorrectedsource; no documentation implementation before actualsuccess. Reviewer/1 intended whileR2 unavailable; no newestimate or ownergrant.
Mind(manager): reused approved scope, latest owner sequencing and proportional verification rules; no new reusable technical finding.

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
