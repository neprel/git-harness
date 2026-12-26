---
id: TASK-107
title: Finish short common output and submission semantics
priority: 1
points: 2
estimate_status: agreed
outcome: completed
worker: developer/1
reviewer: reviewer/1
change: CHANGE-023
specs: ["git-harness", "git-harness/FEATURE-001", "git-harness/FEATURE-003", "git-harness/FEATURE-004", "git-harness/FEATURE-013"]
depends_on: ["TASK-103", "TASK-104", "TASK-105", "TASK-106"]
---
# Objective
Finish short common output and submission semantics.

## Scope
Make all GitHarness-generated normal human results short/common and consistent with approved completedsubmission semantics. Use existing presentation/result/error boundaries, not streamfilter/newlogger/framework. Message sent/Timer initialized/Watcher initialized/History synchronized describe actualsuccess; knownerrors/partialunknown are brief. No extra-ack/owner/correlation jargon or appended retrysermon. Keep quiet, existingverbose, JSON/MCP namedfields/exitcategories and nativeUI unfiltered; documentexplicit accepted0semanticchange.

Approved full023 artifact revision e3c70b8e/PASSfc566720; owner approval b000de1e. Use proposed change contracts during execution, recordedbase for unaffected clauses; current specs apply only after readinessclosure. Preserve logical identity, existinghistory/userconfig/index and acceptedhistoricalevidence. No productwork until managerverifies ONE scopedimplementationestimatebatch and activateseligibleassignment.

## Acceptance criteria
- [x] Actual completed supportednative submissions show Message sent/exit0 evenwithout extraack; knownfailure never prints success and partial/failedunknown remains5/no retry.
- [x] Timer/watcher/sync andcommonerrors are concise; useful names/counts/explicitplans/setupchoices preserved withoutpaths/backenddetail or normalreceiptsermon.
- [x] Existingverbose/quiet/checksyncJSON/MCP fields/exitcategories remain truthful; acceptedsemanticchange consistentlydocumented and nativeoutput untouched.
- [x] Focused meaningful command/result/streamtests and CLI/help/manualexamples pass; no Native/rebuild/CI freshnessrun merelyforwording.

## Progress
CLOSED successfully after independent3d376b35 acceptance. Implemented at **ce4096d7c0166c39999c209a0a404c591fa373e7**. Existing typed presentation now reports completed submission as `Message sent.`, brief known failures/unknown outcomes, verified timer/watcher initialization or duplicate-running status, and synchronized event counts. Names/UUID selectors and explicit plans remain. Transport/lifecycle algorithms and structured fields/exits are unchanged; accepted103–106 semantics are reused. Pi's Native fixture source now expects completed supported SDK submission0 while retaining independent receiving/provider/history/normal-exit checks; no Native client was executed.

Final coherent affected verification: **598 passed**, global Ruff passed. Scope includes command/result/error consumers, actual owned Python process streams, quiet/verbose, JSON/MCP, worker readiness/duplicates/failure, saved definitions, sync singular/plural and Native fixture output oracles. CLI and message help/manual checks and affected local Markdown links passed. Earlier smaller focused checks are superseded by this final scope; no full-suite, Native, package, build or CI freshness run. Final bothOS/receiving/persistence/shared-mode/release qualification remains TASK108.

Mind: reused TASK098 presentation and TASK102 submission decisions plus accepted103–106 boundaries. No novel reusable knowledge required capture; ordinary wording changes add no new lifecycle or acknowledgement contract. Real shared index and owner bytes preserved; source FS equals committed selected paths.

## Estimation
Initial manager proposal **2 points** is preserved. Developer/1 proposes **2 points**. TASK-098 (5) already built the common typed human presentation and compatibility controls. This narrower follow-through applies the approved completed-submission semantics and short phrases after the transports and lifecycle/history components land, preserving existing machine fields, quiet/verbose and Native streams. Focused command/result tests and docs are sufficient; no Native run solely for wording. Accepted TASK-098 work is not estimated again.

This is the single approved CHANGE-023 batch proposal. It adds no scope and grants no implementation or Native authority. Reviewer/1 has one agreement/counter response; manager verifies the settled full batch before activation. Mind: recalled TASK-102 source/mode limits, NORM-001 and the completed comparables; no new knowledge capture is needed for estimation.

Reviewer/1 agrees **2 points**, 2026-12-25, in the single six-task CHANGE-023 response. Agree2:098 already established common presentation; this is the remaining explicit submission-semantic/output compatibility work. Reuse focused results/streams/docs checks rather than recounting completed presentation work. Initial manager/developer proposal and scope history above remain. This settles estimation only; manager verifies the committed batch before activation, with no implementation, Native or product acceptance implied.

## Review request
Initial normal component submission, exact **ce4096d7**. Review the short common phrases and actual success boundaries in [presentation](../../../works/src/git_harness/presentation.py), [worker initialization](../../../works/src/git_harness/processes.py), commands and typed delivery overrides. [Human result/stream controls](../../../works/tests/unit/test_human_results.py), [Native output oracles](../../../works/tests/unit/test_native_message_output_oracles.py) and affected integration/worker/MCP tests own the compatibility claims. [Delivery documentation](../../../works/docs/delivery.md) and affected proof-map/manual guides explicitly distinguish completed submission from policy acceptance, reply or model completion. Unknown remains5/no retry; Native bytes remain literal.

Direct affected-source discussion requested from original reviewer/1. All four owning criteria are submitted with focused598P/Ruff/help/link evidence; actual Native/release gates are108-held, not claimed here. No new receipt, protocol, process framework, dependency or public field was introduced.

Manager2026-12-26 assigns initial107 review to reviewer/1 at exactce4096d7. Independently assess the four owning presentation/result criteria using focused598/Ruff/help/link evidence and accepted103-106 boundaries. No Native/rebuild/full-suite freshness replay is requested;108 actual mode/receiving/restart/bothOS/package/final gates remain open.

## Review
ACCEPT — reviewer/1, 2026-12-26. Independently reviewed exact component **ce4096d7c0166c39999c209a0a404c591fa373e7** against approved CHANGE-023 and all four TASK107 owning criteria. All four pass; no blocking or nonblocking finding remains. The prior affected-source assessment is incorporated into this formal verdict.

Verified short common text remains tied to typed outcomes: completed supported submission is Message sent/0, genuinely unknown remains5, and known failures do not print success. Foreground/background initialized output follows verified worker creation; duplicate-running status, real names/IDs, counts, explicit plans and required setup information remain. Transport/lifecycle and no-retry behavior consume accepted103–106 boundaries rather than introducing another acknowledgement or changing Native handling.

Existing JSON/MCP field names, exit categories, quiet failure visibility, verbose details and Native stdout/stderr bytes remain intact. Command, CLI/MCP/manual and Pi documentation consistently distinguish submission completion from policy acceptance, a reply or model completion. The Pi fixture expects the completed supported SDK result while retaining independent provider/receiving/history/normal-exit and unknown/wrong-exit controls; actual changed Native execution is not credited here.

Evidence reused: final **598 focused PASS**, global Ruff, CLI/message help/manual and affected local links. Includes real owned Python subprocess literal-stream controls, typed command/result consumers, worker readiness/duplicate/failure and structured-output compatibility. No reviewer Native run, package rebuild, CI operation, product edit or full-suite freshness replay was performed. Actual Native receiving/persistence/restart/shared modes, bothOS, packages/CI/privacy and final release gates remain TASK108.

Mind: reused TASK098 presentation, TASK102 submission semantics and accepted103–106 component boundaries. No novel reusable capture is needed for this bounded presentation review. Component acceptance is separate from manager closure and final integration qualification.

## Decisions
Ownerapprovedexact023packet; task-estimate/activation remains separate. No duplicateproof/receipt/substituteframework or silentrequirement/gate waiver.


## Manager activation
Finish the narrowly scoped common human output and documentation using existing typed results/presentation boundaries. Preserve the already accepted actual completed-submission boundary in103-105; do not reopen transport algorithms or demand a new acknowledgement. Success wording describes actual supported submission/initialization/sync; known errors and genuinely partial/unknown outcomes remain short and truthful with their established exits. Keep useful trigger names/counts, explicit plans and required setup choices.

Preserve Native UI/streams unchanged, existing quiet/verbose behavior, JSON/MCP named fields and documented semantic changes. No stream filter/logger/framework, Native run, rebuild or external CI freshness run merely for wording. Necessary focused command/result/stream/help/manual checks and direct concrete reviewer discussion are authorized. No owner profile, real credentials/paid inference, new dependency, publication or108 version/release operation. Escalate only material scope/behavior/method gaps, not routine file decisions.

Commit meaningful source/task outcomes and submit normally; stop after acceptance. Preserve accepted component evidence, user files/history and real shared index using actualbytes/explicit trees. Mind: reuse098 presentation and102 submission-boundary decisions; capture only a novel reusable failure, no routine note quota.


## Manager closure
Closed successfully2026-12-26 after independent3d376b35 ACCEPT/all four107 owning criteria/zero findings at exactce4096d7. Reused focused598P/global Ruff/help/docs and accepted103-106 submission/lifecycle/history boundaries; Native streams and structured compatibility remain intact. No Native/build/CI/full-suite freshness replay, debt or extra gate.

All103-107 components are successfully closed. Actual Native receiving/persistence/restart/shared-mode/bothOS, portable coverage, packages, external seven-check stability, privacy and final readiness remain108. This closure does not imply publication or current-spec application. Stop107 work absent a concrete new finding; preserve source/evidence, user state/history/config and real shared index. Mind: existing typed presentation/submission knowledge suffices; no duplicate capture.
