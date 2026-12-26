---
id: TASK-107
title: Finish short common output and submission semantics
priority: 1
points: 2
estimate_status: agreed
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
- [ ] Actual completed supportednative submissions show Message sent/exit0 evenwithout extraack; knownfailure never prints success and partial/failedunknown remains5/no retry.
- [ ] Timer/watcher/sync andcommonerrors are concise; useful names/counts/explicitplans/setupchoices preserved withoutpaths/backenddetail or normalreceiptsermon.
- [ ] Existingverbose/quiet/checksyncJSON/MCP fields/exitcategories remain truthful; acceptedsemanticchange consistentlydocumented and nativeoutput untouched.
- [ ] Focused meaningful command/result/streamtests and CLI/help/manualexamples pass; no Native/rebuild/CI freshnessrun merelyforwording.

## Progress
ACTIVE2026-12-26 after successful103-106 closures (106 closurebe45dfda) and settled batch34452e13. Existing accepted transports/lifecycle/history remain the baseline; no107 product changes are yet claimed. Manager owns assignments/delivery; original reviewer directcorrection loops apply. Mind: recall NORM001, TASK102 source/Native/mode limits and relevantrole notes beforework; capture meaningful newfinding only.

## Estimation
Initial manager proposal **2 points** is preserved. Developer/1 proposes **2 points**. TASK-098 (5) already built the common typed human presentation and compatibility controls. This narrower follow-through applies the approved completed-submission semantics and short phrases after the transports and lifecycle/history components land, preserving existing machine fields, quiet/verbose and Native streams. Focused command/result tests and docs are sufficient; no Native run solely for wording. Accepted TASK-098 work is not estimated again.

This is the single approved CHANGE-023 batch proposal. It adds no scope and grants no implementation or Native authority. Reviewer/1 has one agreement/counter response; manager verifies the settled full batch before activation. Mind: recalled TASK-102 source/mode limits, NORM-001 and the completed comparables; no new knowledge capture is needed for estimation.

Reviewer/1 agrees **2 points**, 2026-12-25, in the single six-task CHANGE-023 response. Agree2:098 already established common presentation; this is the remaining explicit submission-semantic/output compatibility work. Reuse focused results/streams/docs checks rather than recounting completed presentation work. Initial manager/developer proposal and scope history above remain. This settles estimation only; manager verifies the committed batch before activation, with no implementation, Native or product acceptance implied.

## Review request
Pending component/integration submission through normal firstreviewinbox; component acceptance doesnot imply finalNative/release qualification.

## Review
Pending.

## Decisions
Ownerapprovedexact023packet; task-estimate/activation remains separate. No duplicateproof/receipt/substituteframework or silentrequirement/gate waiver.


## Manager activation
Finish the narrowly scoped common human output and documentation using existing typed results/presentation boundaries. Preserve the already accepted actual completed-submission boundary in103-105; do not reopen transport algorithms or demand a new acknowledgement. Success wording describes actual supported submission/initialization/sync; known errors and genuinely partial/unknown outcomes remain short and truthful with their established exits. Keep useful trigger names/counts, explicit plans and required setup choices.

Preserve Native UI/streams unchanged, existing quiet/verbose behavior, JSON/MCP named fields and documented semantic changes. No stream filter/logger/framework, Native run, rebuild or external CI freshness run merely for wording. Necessary focused command/result/stream/help/manual checks and direct concrete reviewer discussion are authorized. No owner profile, real credentials/paid inference, new dependency, publication or108 version/release operation. Escalate only material scope/behavior/method gaps, not routine file decisions.

Commit meaningful source/task outcomes and submit normally; stop after acceptance. Preserve accepted component evidence, user files/history and real shared index using actualbytes/explicit trees. Mind: reuse098 presentation and102 submission-boundary decisions; capture only a novel reusable failure, no routine note quota.
