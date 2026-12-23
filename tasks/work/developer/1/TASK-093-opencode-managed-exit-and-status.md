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
READY for independent component review at `687b67cc81e2097a2ac9e58b5d30616e41c32198` atop accepted092 `b5374d65` (17 paths, live byte parity/diff check PASS). Runtime candidate is `871dc68b`; later commits add owning controls and repair three stale091 test expectations, with no subsequent runtime change.

Core's optional exit preparation reserves the original existing managed receipt, invokes adapter settlement outside the mutation lock and checks inactivity before/after export and before/after publication. OpenCode verifies original generation/foreground exit/backend birth/origin/profile/SID/cwd, sends at most one bodyless interrupt `resume=false` only when active, waits for actual inactivity, and refuses observed restart/association change/ambiguity. Admission/helper replacement cannot overwrite the live finalization receipt; positively stale reservations carry no authority. Original worker cleanup and primary nonzero foreground status remain. Read-only check may observe a verified backend after TUI exit, without granting delivery. Native interruption is not durable pause/inbox deletion.

Supplemental startup correction: identical public bytes with a new committed generation fail under prior `initialized()` (1 expected RED). Exact committed receipt/current generation plus actual child/birth now succeeds; stale/missing receipts, wrong child/birth/generation refuse. Closed091 acceptance remains historical. Full candidate run: **6874 PASS, 3 TEST failures, 4 opt-in deselections** (144.88s). All three failures were stale091 expectations in unchanged tests: Antigravity stub returned a dict instead of RegistrationReceipt (2 cases); managed-run expected changed public ID (1 case). Minimum fixture/assertion corrections preserve budget/original-owner/resume checks. Full corrected owning Antigravity + managed-run integration + launch modules: **202 PASS** (24.41s); completed exit + launch controls: **75 PASS** (0.76s), including two invalid-hook plans and actual loopback SID settlement. Prior 755 affected suites PASS (24.30s) remains scoped to unchanged runtime/owning paths; no full-green claim from the failed broader invocation. Ruff lint/format **15 files PASS**, requirements and affected local links PASS.

Owning proof includes real disposable Python foreground/birth/receipt and simultaneous lock/admission controls, HTTP interruption acknowledgement/drain, both inboxes retained and other SID execution untouched, activity restart before/after publication, changed/unknown association, ambiguity/time budget, primary cleanup, stale reservations and backend-status/delivery separation. No owner Native/profile/API or paid model execution. Actual changed Native pending-work/restore/bothOS/package/coverage/release gates belong to TASK-095; synthetic controls do not substitute for them.

Mind: recalled NORM-001, TASK-090 protocol research and [runtime-identity lesson](../../../../agents/developer/.notes/saved-config-runtime-identity.md); captured the dependent startup-generation gap there with source871. No historical Native cause claimed.

## Estimation
Developer/1 proposes **8 points**, initial manager **5** preserved. Reason for 5→8: the approved outcome couples a new optional adapter exit-preparation boundary, exact-session interrupt/ack/drain, successor serialization without holding callback locks, activity revalidation around history export, and truthful dead-TUI/live-backend status. The current API has no interrupt method; actual supported protocol and ambiguous/changed-backend responses require owning controls while unrelated sessions remain running. TASK-091 supplies generation semantics; TASK-095 owns integrated release qualification, so neither is counted again. Comparables: completed TASK-078 (5, one receipt-confirmed restore boundary) is narrower; TASK-087 (8, realistic native/process/history composition with strict negatives) is a closer boundary-coupling comparison. No global shutdown, new ownership service or extra native matrix is estimated.

Original developer proposal belongs to one TASK-091–095 batch; reviewer agreement is recorded below. This is not product acceptance or implementation activation. Mind: reused NORM-001, approved packet/research and completed comparison outcomes; capture none, planning application only.

Reviewer/1 agrees, 2026-12-23: **8 points**. 8 is justified over initial5 by interrupt admission/drain, local successor serialization and export/status coordination across existing boundaries;078 is narrower and087 is the closer composition.091 generation implementation and095 release qualification are excluded from this estimate. Proposal4b81a4e2 and approved021 scope reviewed in one response; initial manager points retained. No counter, added obligation or implementation approval. Manager verifies the full committed batch before continuation.

## Review request
Initial component submission: inspect `687b67cc81e2097a2ac9e58b5d30616e41c32198` versus `b5374d6558aa4ee19f367ed17b40710bc4d3aa07`. All 17 paths match live bytes. Runtime/API proof is concentrated in `tests/unit/test_opencode_exit.py`, `test_opencode_api.py` and the existing launch/trigger/run controls. Review exact captured-owner reservation/admission, adapter-only interruption, outside-lock checkpoint observations, backend-only status authority and the manager-folded supplemental startup correction. Source/schema basis and scope decision below. Reuse adequate affected evidence; TASK-095 holds actual Native/package/full coverage/release qualification. No Native or redundant full replay requested by this submission.

Normal inbox routes to reviewer1; any correction returns directly to that reviewer. No product/config defaults, global kill, owner-profile mutation or publishing changes.

## Review
Reviewer/1 **CHANGES REQUIRED**, 2026-12-24; exact687b67cc81e2097a2ac9e58b5d30616e41c32198 atopaccepted092b537. Inspected all17 paths/live pin parity, existing receipt/reservation/launch admission and history lock boundaries, bodyless exact-SID interrupt acknowledgement/drain, restart guards, cleanup and supplemental initialized() committed-child-generation checks. Reused scoped755 affected and corrected202+75 evidence; no full-green claim from6874P/3 subsequently corrected TEST failures. No Native/package/coverage replay;095 integration remains mandatory.

**B1 — BLOCKER / PRODUCT: required actionable surviving-writer diagnostics are absent.** Approved021 FEATURE-002 R5 explicitly requires busy/unknown with an actionable reason after foreground death; FEATURE-003 R5 requires a later blocked launch to report the exact surviving-writer reason and native manual recovery. session.check_registration:1154–1164 copies only result.available/status, discarding ProbeResult.reason; its report has no reason. commands/check.py:29–45 prints status only. launch.inactive:69–74 likewise discards the reason and always raises generic native session is active/native activity is unknown. Thus the newly truthful busy result still gives no explanation that the TUI ended while its backend SID survives, and later run provides no safe recovery direction. The new docs' general boundary explanation does not implement the required per-operation diagnostic. Existing status test checks only state/delivery separation, so it cannot catch this omission.

Minimum correction: expose a bounded content-safe adapter-owned reason for this verified dead-foreground/backend-active or unverified-backend case through check JSON/human output, and preserve actionable native-session manual recovery in blocked launch diagnostics. Retain quiet/machine-readable/exit/status semantics, never print raw native/API exception text, credentials or private content. Do not add automatic interrupt, a new flag/collector, global shutdown or a harness-specific Core branch. Add affected output/unknown+changed-observation negatives so a stale reason cannot describe another generation. Safe direction can instruct recovery through the native selected-session controls without inventing an unverified command. Return direct to reviewer/1 for affected re-review.

No other concrete blocker found: reservation rejects live successor/helper replacement while native I/O/guard callbacks run outside the target mutation lock; actual foreground/backend/generation/SID binding and original cleanup remain conjunctive. Interrupt acknowledgement is separately followed by inactivity observations; no retry/queue deletion/durable pause is claimed. Existing guards reject observed restart before/after read/publication without falsely reporting successful finalization. Supplemental startup correction uses exact committed current receipt and actual child/birth, rather than public byte inequality. This is component review only; actual pending-work/other-SID Native preservation and final qualification remain095. Mind: applied090 truthful observation/actionable retained-writer recovery and original-owner lessons; finding recorded once here, no redundant proof artifact or new research/Native execution.


## Decisions
Owner approved CHANGE-021 on 2026-12-23; no product changes preceded approval. Research TASK-090 is separate from the implementation estimate. Existing seven-job policy/three-final-source-green/build-only/privacy/review gates remain.

Supplemental scope disposition (manager, 2026-12-24): include the minimum committed-generation/actual-child `initialized()` correction in active093. Stable public identity exposed an existing021 dependent startup obligation; do not silently amend closed091 acceptance or borrow a successor generation. Reviewer1 must inspect this startup correction; TASK-095 actual restoration qualification remains required. Agreed8 unchanged.

Protocol basis: official OpenCode v2.6.7 [session schema](https://github.com/anomalyco/opencode/blob/v2.6.7/packages/protocol/src/groups/session.ts) declares bodyless `POST /api/session/:sessionID/interrupt?resume=false` and bare `{interrupted: boolean}`. [Execution/coordinator](https://github.com/anomalyco/opencode/blob/v2.6.7/packages/core/src/session/run-coordinator.ts) distinguishes interrupt acceptance from settlement; the existing active-session query covers cleanup lifetime. Native interruption is not durable pause/inbox deletion. New execution observed around checkpoint must refuse, not trigger another cancellation. No raw owner API data or private history used.
