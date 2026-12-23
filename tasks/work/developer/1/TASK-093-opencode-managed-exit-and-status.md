---
id: TASK-093
title: End managed OpenCode session work before history checkpoint
priority: 1
points: 8
estimate_status: agreed
worker: developer/1
reviewer: reviewer/1
change: CHANGE-021
specs: ["git-harness/FEATURE-002", "git-harness/FEATURE-003", "git-harness/FEATURE-009"]
depends_on: ["TASK-090", "TASK-091"]
---
# Objective
End managed OpenCode session work before history checkpoint under approved CHANGE-021.

## Scope
Use the approved packet at e7c64ae3554f2a2016c5cb6b8f27f34d7ac4f558, recorded owner approval and linked TASK-090 findings. Preserve all unaffected contracts and use existing mechanisms. No new framework/daemon/registry, owner-profile mutation, live owner history copies, paid inference, PR or qualification branch. Native verification uses approved isolated profiles/mocks.

## Acceptance criteria
- [ ] Generic Core invokes the narrow optional adapter-owned exit preparation after managed foreground exit; OpenCode API logic stays inside its adapter.
- [ ] Capture/revalidate original target/generation/backend PID-birth-origin/SID/cwd/profile and serialize legal successor admission without holding a mutation lock during API/callback waits.
- [ ] Normal managed quit cancels SID-wide pending work with at most one verified interrupt resume=false when active; shared server and other SIDs remain running. Inactive sessions are not interrupted.
- [ ] Confirm inactivity and revalidate association/activity around guarded export/checkpoint; restart, unknown, changed owner/backend or ambiguous mutation returns non-success without blind retry. Clean only original workers and preserve recovery history/primary errors.
- [ ] Check observes a verified surviving backend rather than reporting offline solely from dead foreground; backend activity never proves safe delivery. Later retained writers remain refusal/manual recovery, not automatic takeover.
- [ ] Owning lifecycle/status/concurrency/failure controls and isolated pending-work/other-session preservation evidence pass; affected guides describe exact boundaries. No global server kill or owner-profile test.

## Progress
Candidate `871dc68baab1f868a4afa85d8534300cbcda90ce` atop accepted TASK-092 `b5374d65`: 14 product/test/doc paths. Core optional exit preparation reserves the existing original managed receipt, then invokes adapter settlement and read-only checkpoint guards outside the mutation lock. OpenCode uses one bodyless SID interrupt with `resume=false` only when active, waits for actual inactivity, and refuses observed restart/changed association/ambiguity without another interrupt. Existing original-worker cleanup and primary failures remain. Read-only status can observe the verified backend after foreground exit; delivery authority remains separate.

The supplemental startup control reproduces the accepted091 dependent gap: unchanged public bytes with a new committed generation returned false under the prior `initialized()` predicate (1 expected RED). Exact current receipt plus actual child/birth now succeeds; stale receipt, foreign child/birth/generation or missing receipt refuse. TASK-091 acceptance remains historical, not reopened.

Checks on the candidate: 755 affected OpenCode/Core/launch/trigger/history/diagnostic tests PASS (--no-cov, 24.30s); prior focused six-module run 400 PASS. Full unit + managed-run integration is running to cover shared admission/startup changes. API controls verify the exact bodyless POST and bare boolean acknowledgement. Owned Python-child controls cover settlement, at-most-once ambiguity, separate SID preservation, concurrent lock acquisition with successor refusal, guarded publication/restart, stale reservations and backend-status/delivery separation. No owner Native/profile/API execution; integrated actual pending-work/bothOS/package/coverage gates remain TASK-095.

Mind: recalled NORM-001, TASK-090 protocol research and shared [runtime-identity lesson](../../../../agents/developer/.notes/saved-config-runtime-identity.md). New startup-generation lesson will be captured with the pinned correction; no historical Native cause claimed.

## Estimation
Developer/1 proposes **8 points**, initial manager **5** preserved. Reason for 5→8: the approved outcome couples a new optional adapter exit-preparation boundary, exact-session interrupt/ack/drain, successor serialization without holding callback locks, activity revalidation around history export, and truthful dead-TUI/live-backend status. The current API has no interrupt method; actual supported protocol and ambiguous/changed-backend responses require owning controls while unrelated sessions remain running. TASK-091 supplies generation semantics; TASK-095 owns integrated release qualification, so neither is counted again. Comparables: completed TASK-078 (5, one receipt-confirmed restore boundary) is narrower; TASK-087 (8, realistic native/process/history composition with strict negatives) is a closer boundary-coupling comparison. No global shutdown, new ownership service or extra native matrix is estimated.

Original developer proposal belongs to one TASK-091–095 batch; reviewer agreement is recorded below. This is not product acceptance or implementation activation. Mind: reused NORM-001, approved packet/research and completed comparison outcomes; capture none, planning application only.

Reviewer/1 agrees, 2026-12-23: **8 points**. 8 is justified over initial5 by interrupt admission/drain, local successor serialization and export/status coordination across existing boundaries;078 is narrower and087 is the closer composition.091 generation implementation and095 release qualification are excluded from this estimate. Proposal4b81a4e2 and approved021 scope reviewed in one response; initial manager points retained. No counter, added obligation or implementation approval. Manager verifies the full committed batch before continuation.

## Review request
Normal initial submission to review/.unassigned after applicable component checks; corrections return directly to reviewer/1. TASK-095 holds integrated/final release gates; component acceptance must state any explicitly integrated verification limits.

## Review
Pending deliverable.

## Decisions
Owner approved CHANGE-021 on 2026-12-23; no product changes preceded approval. Research TASK-090 is separate from the implementation estimate. Existing seven-job policy/three-final-source-green/build-only/privacy/review gates remain.

Supplemental scope disposition (manager, 2026-12-24): include the minimum committed-generation/actual-child `initialized()` correction in active093. Stable public identity exposed an existing021 dependent startup obligation; do not silently amend closed091 acceptance or borrow a successor generation. Reviewer1 must inspect this startup correction; TASK-095 actual restoration qualification remains required. Agreed8 unchanged.

Protocol basis: official OpenCode v2.6.7 [session schema](https://github.com/anomalyco/opencode/blob/v2.6.7/packages/protocol/src/groups/session.ts) declares bodyless `POST /api/session/:sessionID/interrupt?resume=false` and bare `{interrupted: boolean}`. [Execution/coordinator](https://github.com/anomalyco/opencode/blob/v2.6.7/packages/core/src/session/run-coordinator.ts) distinguishes interrupt acceptance from settlement; the existing active-session query covers cleanup lifetime. Native interruption is not durable pause/inbox deletion. New execution observed around checkpoint must refuse, not trigger another cancellation. No raw owner API data or private history used.
