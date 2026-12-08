---
id: TASK-031
title: Wait for the original Darwin worker exit without instantaneous ordering
role: developer
review_role: reviewer
developer: developer/1
worker: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-004", "git-harness/FEATURE-008", "git-harness/FEATURE-011"]
depends_on: ["TASK-030"]
---

# Wait for the original Darwin worker exit

## Source

CurrentCI47788606508/aa41: all6portable jobs pass; Macnative11PASS/1FAIL.
Claude Channels reached normal native exit0, then channel_controller899 called
OriginalTimerExit.observed; channel_darwin.py50 failed len(events)==1 following
a single kqueue.control(None,1,0). The original timer exit event was not available
at that immediate poll; its eventual state was not retained. Metadata absence
in the post-exit snapshot is not a startup failure.

This is another timing-dependent fixture constraint under the owner's existing
FEATURE-011 R6 clarification. TASK-030 acceptance and historical results remain.

## Acceptance criteria

- [x] Reproduce the unnecessary instantaneous event-order requirement with the
  existing observer tests/controlled ordinary processes. Do not claim an
  unobserved eventual timer result or a product/native startup failure.
- [x] Await the event for the same captured original PID using existing kqueue,
  without a new test deadline. Preserve PID/birth subscription, filter/error/
  NOTE_EXIT/NOTE_EXITSTATUS and exit0 assertions before fixture cleanup. Preserve
  actual automatic-history/no-op and normal-exit evidence; no forced success.
- [x] Verify delayed-event handling and refusal of wrong PID/filter/flags/nonzero
  status. Use meaningful focused checks and original independent review before
  a manager-selected CI push. No host native harness, paid inference, new
  dependency/framework/workflow or runtime behavior change.
- [x] Preserve this failed CI and qualify the still-running Linux job separately.
  Do not add speculative Linux changes or repeat the native matrix blindly.

## Execution

Assigned developer/1; evidence in probes/TASK-031/ only as needed. Existing
reviewer Macfailedlog and6JSON cache are sufficient; reuse them.

Developer verification2026-12-07, source `5028b8a2`: changed only the existing
kqueue exit observation to block on its same captured subscription, preserving
all event/identity/status0/lifecycle assertions. Extended the existing ordinary
Darwin child0/7 tests to hold the child at stdin until observation begins. Old
helper:11expected failures/12passes, including both real delayed-exit controls;
corrected source:140focused tests passed11.36s, Ruff/format/diff clean.
No new deadline, native client, product/dependency/workflow or user-state change.
[Findings and reproduction](../../../probes/TASK-031/README.md) preserve exact
Macfailure/manager-canceled Linux evidence and source/log hash identities.
New Linux wait was at OpenCode after Codex/Claude passed; unlike prior Antigravity
wait, its inner cause is unknown. No speculative Linux change or replay.
Original independent review pending; no self-approval or CI push.

## Review

Assigned reviewer/1 for independent source/semantic verification.


### Independent acceptance — reviewer/1,2026-12-07

Accepted source `5028b8a2`, submission `3f3a735a`; all four criteria verified.
Independently reproduced both actual ordinary-child delayed-exit controls against
oldaa41 helper (2expected failures), then140focused tests passed3.06s with exact
corrected source. Ruff/format/diff pass. Preserved exact captured PID/birth,
event/filter/error/EXITSTATUS/status0 and before-cleanup/history/no-op oracles.
Verified source/evidence hashes, original Maccache byte equality and Linux2-report
ZIP/log sequence. Manager cancellation and unknown LinuxOpenCode inner wait remain
qualified; no speculative Linux fix or historical timer-outcome claim.
See [original independent review](../../../probes/TASK-031/independent-review.md).
No reviewer product/native client/CI/push/publication action; owner/peer edits and
prior acceptance/history preserved. Task moved atomically without overwrite to
done/developer, retaining original executor/reviewer/dependency identity.
