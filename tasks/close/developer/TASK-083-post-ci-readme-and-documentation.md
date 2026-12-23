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
- [x] Implementation dependencies080/082/087 are closed; owner-authorized sequencing exception permits documentation while currentCI51313079679 exact1ad has6PASS and onlyMac3.12ENVunexecuted. Reconcile approved020 implemented seven-job matrix/source-ready086 without claiming its external qualification/protection closure. Record actual source/run/coverage limits; finalsame-source CI/release gates remain mandatory.
- [x] README and affected user docs describe latest verified features, practical setup/use cases and internally consistent examples matching installed/current CLI and actual native MCP setup; obsolete claims/links are corrected.
- [x] Saved lifecycle, local configuration/normal trust, operational limits and explicit history Git inclusion are accurate; no secrets/owner-profile changes or unverified behavior claims.
- [x] Proportional documentation/link/help/example checks and independent reviewer acceptance pass on exact source.083 closes before081 final release qualification; final CI/package checks include the documentation revision.

## Progress
Independent reviewer/1 ACCEPT at exact88cce950; B1 resolved, all083ACs pass. Await manager closure;086AC4/081 gates remain open.

**Independent review returned B1: disclose both disabled Claude MCP entries in the older ring.** Exact source `88cce950be7e27146d4cac64952e399647731766`,13 documentation paths atop accepted087 `c6a93db3`; product src/workflows are unchanged. Preserved d392 checkpoint reused, then reconciled approved020 matrix and closed087 evidence. Initial/agreed3 unchanged;080/082/087 all closed. Owner-authorized docs-before-lastENVcell exception and manager agreed resume apply;086 is NOT counted complete and081 final gates remain.

Root/product README and11 affected guides cover current feature value/setup/use cases, recipient-relative notifications/one-shot inactivity, typed --save/--remove/stop/managed restore, five-client project-local MCP/new owned tmux window/EOF behavior, normal trust/input/refusal limits, history-ignore defaults and explicit Git inclusion. Published1.0.6 is explicitly distinguished from the current checkout/later release; no new feature is claimed inside that old release. Normal current CLI/examples and installed invocation behavior preserved, no owner/profile/product edits.

Testing guide now reflects implemented four portable cells (Linux3.11/12/13,MacARM3.12) and seven release-verifier jobs, bothOS17adapter+2integration cases. Representative accepted Claude→Codex default-MCP/private-real-tmux gate and current visibleTUI/backend/receiver history/postexit cleanup assertions are explained; named disposable trust/tool approvals/no consent-menu UI/allpairs/owner-profile limits remain explicit. Original [CI51313079679](https://github.com/neprel/git-harness/actions/runs/51313079679) actualbothOS Native passes on public1ad/works=c6 are a source-scoped reference, NOT all-seven/protection/release success. Macportable remains ENVunacquired;086AC4 and final081 documentation-inclusive gates are open.

Proportional checks PASS on current13docs:99local/published-target links+anchors (targets validated against released source or these candidate docs),36shell syntax blocks,60CLI parser examples,4JSON blocks,5MCP examples against current advertised schemas, exactfourcells/seven required verifier names;8affected CLIhelp entries check saved/remove/inactivity flags with no operation dispatched. No Native/test matrix replay/dependency required. Existing unchanged feature/source checks reused. Source/package README/docs changed:081 must freshly build/verify documentation-inclusive artifacts; earlier runtime-only distribution results are not final docs-artifact proof.

Mind(developer): reused NORM001/native-oracle/scoped MCP and shared default-MCP-tmux fixture lessons. Capture none (accurate prose/examples and existing evidence limits, no novel product behavior). Local source/task move committed before handoff; stop implementation pending independent verdict, no self-review/closure.

B1 correction versus8db changes only the legacy-ring paragraph in testing.md: both exact Claude server keys git-harness (Channels) and git-harness-tools (general), in source and receiver profiles, are explicitly disclosed. Compared directly with cycle_controller.py988–995; new default-general-MCP composition/private trust/noUI scope unchanged. Whole-file comparison confirms only that paragraph differs; links/examples/CLI/source/workflow unchanged, adequate earlier docs checks reused. No Native/test replay. Original reviewer verdict remains below; no self-acceptance.

## Review request
Affected correction B1 only: exact `88cce950` atop reviewed8db, one paragraph in works/docs/testing.md. It now names BOTH git-harness/Channels and git-harness-tools/general exclusions in the older ring's source and receiver profiles, matching cycle_controller.py988–995. Separate representative default-general-MCP/private trust/noUI coverage remains unchanged.

All other13-doc scope was judged consistent in initial review. Paragraph-only byte comparison and direct owning source read pass; no link/example/parser/runtime/workflow change, so reuse adequate99links/36shell/60parser/4JSON/5MCP/8help/matrix checks. No Native/runtime/test replay needed. Current full7/086protection/081release/privacy/distribution gates remain unwaived. Return directly original reviewer1 for bounded affected verification; task/source handoff committed, no further edits pending verdict.

## Review
ACCEPT, reviewer/1, exact `88cce950be7e27146d4cac64952e399647731766`. All four ACs pass within the owner-authorized documentation sequencing exception; no remaining blocker/debt. B1 resolved: independent source-to-source diff is one paragraph only; the old ring now explicitly disables BOTH `git-harness`/Channels and `git-harness-tools`/general in source and receiver, matching cycle_controller.py988–995. New representative default-general-MCP/private-project trust/named approval/no-consent-UI limits remain unchanged. Live corrected file matches exact submitted revision; affected diff check PASS.

Prior full13-doc scope/contract review and adequate links/shell/parser/JSON/schema/help checks remain valid; no affected link/example/runtime/workflow change and no repeated Native/full-suite proof justified. Published1.0.6 versus checkout, actual scoped bothOS Native results, unresolved MacportableENV/full-seven/protection and081 documentation-inclusive fresh distribution/privacy/finalCI requirements remain explicit. Acceptance completes083 documentation only; it does not qualify086AC4 or release. Manager owns closure.
Mind: reused NORM001/QUALITY and scoped Native evidence lessons; no new reusable capture or proof artifact.

### Initial review history (resolved)
REJECT — one bounded documentation BLOCKER B1, reviewer/1, exact `8db0a32b405348d0b0072edda7b5fa4307c693c6` atop accepted087 `c6a93db3`. All13 changed Markdown files inspected; independent live-byte parity and source-only scope check PASS, diff check clean. Reused adequate submitted99link/36shell/60parser/4JSON/5MCP/8help evidence; no Native/full-suite replay justified. Runtime/workflow unchanged. Installation/version distinction, saved lifecycle, path bases, five-client local formats, history inclusion, seven-job policy and unqualified ENV/protection/release boundaries otherwise align with approved018/019/020 and accepted component behavior.

B1 — `works/docs/testing.md:467` describes the older five-client ring as disabling Claude Channels MCP, omitting its disabled general-tool server. Actual `tests/native/cycle_controller.py:988–995` sets `disabledMcpjsonServers` to BOTH `git-harness` and `git-harness-tools` for source and receiving workspaces. The comparison with the new default-general-MCP case must disclose that older-ring coverage limit explicitly (AC2–3: accurate actual Native setup/coverage and operational limits). Minimum correction: state both disabled Claude entries for the old ring; retain the representative new case's default-general-MCP, named trust/approval and no-consent-UI limits. No test/runtime change or new execution required.

Return the affected wording/check directly to reviewer/1. AC4 acceptance remains pending this correction; no new gate or requirement. 086AC4/full-seven/protection and081 fresh docs-inclusive distribution/privacy/finalCI remain external open obligations, not083 product work.
Mind: reused NORM001/QUALITY and scoped native-oracle/default-MCP fixture lessons; no new reusable finding/capture or proof artifact.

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

Manager routing: exact8db0a32b thirteen-doc-only revision verified againstc6; assigned independent reviewer/1, source docs/help/link evidence proportionate. Owner sequencing exception preserved,086 external gate/081 final documentation-inclusive packages/privacy/sameSHA qualification unchanged. No source/runtime/workflow/Native change or release waiver.

## Closure
Manager CLOSED after independent reviewer/1 ACCEPT exact88cce950be7e27146d4cac64952e399647731766; allACs checked, B1 resolved, zero remaining BLOCKER/DEBT/SUGGESTION. Thirteen docs reconcile accepted implementation and truthful seven-job/representative realNative default-MCP coverage, including old-cycle both-Claude-server exclusion. Dependency080/082/087 closures verified and owner sequencing exception preserved; no missing CI/protection waiver. Agreed3 unchanged. No further083 authoring/review;081 consumes exact accepted docs, rebuilds current distributions and final privacy/qualification.086 coherent7green/protection remains OPEN. Mind: reused independent docs/fixture coverage evidence; capture none.
