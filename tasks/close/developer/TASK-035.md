---
id: TASK-035
title: Retain actual Antigravity stop failure code
role: developer
review_role: reviewer
developer: developer/1
worker: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-011", "git-harness/FEATURE-012"]
depends_on: ["TASK-034"]
---

# Actual stop failure observation

## Source

Owner requests repeatable complete CI, with stable functional checks. On unchanged
d308de764928a284c7435d96303e5241ff0cbcbe, CI47812149141 and CI47815309535
passed completely; third CI47818605267 failed Mac Antigravity delivery while
the other 11 Mac native cases passed. Existing controller call() assertion at
line 476 observed public stop exit 5, elapsed 3741ms, no subprocess timeout.
Actual CLI error code was captured privately but omitted from retained facts.
Read-only tracing identifies lock_timeout and uncertain_worker as reachable
exit-5 categories. Current facts cannot distinguish them. Separate callback
budget/lock observations do not establish the stop CLI error or its cause.

## Acceptance criteria

- [x] Project the actual known CLI error category from the already captured
  stderr at the existing Antigravity call() failure boundary into existing
  closed numeric failure facts. Reuse the existing reporting path; unknown or
  malformed input remains unknown. No raw output, paths, transcripts or new
  collection framework/artifact type.
- [x] Verify the actual call boundary distinguishes lock_timeout and
  uncertain_worker despite identical exit 5, with meaningful unknown/private
  input controls. Preserve original failure, exit code, assertions and privacy.
- [x] Preserve intentional stopping immediately after acknowledged timer
  delivery before unavailable/unknown/busy probe; do not await idle, retry stop
  or message, increase deadlines, weaken functional oracles or change runtime,
  public interfaces, workflow, dependencies or native pins.
- [x] Submit verified work to original reviewer/1. No native client runs,
  inference, CI dispatch or push during this task. Preserve the third failure
  and two prior successes; this observation is not a claimed behavioral fix.

## Execution

Assigned developer/1 after read-only proposal. Reuse reviewer cache
/tmp/task033-review-ci-47818605267/ and existing failure log; no duplicate fetch.
TASK-033 remains incomplete. Manager canceled remaining Linux job after 26+
minutes to recover existing phase evidence; that cancellation is separate from
the observed Mac failure and does not establish a Linux inner cause.

## Review

Assigned reviewer/1. Independently verify narrow scope and existing assertions.


### Developer execution

Source `8e3991de`; staged and committed path sets verified as the three owned files. Existing call() failure observer
adds only bounded command_error_code enum:0unknown/1lock_timeout/2uncertain_worker.
Requires actual exit5, one bounded stderr line, exact known prefix and nonblank
message. Malformed/unknown/private/oversized/ambiguous/wrong-exit controls remain
unknown; original result, assertion, raised exception and CLI arguments remain.
Existing numeric record_failure path retains the category without raw output.

Verification:128 boundary/protocol controls pass;583 focused Antigravity/isolation/
incomplete-report tests pass; three-file lint/format and git diff checks pass.
AST comparison against exactd308 verifies all non-call controller logic and original
call subprocess/assert/return logic unchanged. Portable collection4888selected,
18native deselected; collection is not execution or a coverage claim. See
[executor evidence](../../../probes/TASK-035/README.md) for red/green logs,
source hashes and qualified historical observations.

No native client, inference, CI dispatch/push/runtime/workflow/dependency/pin or
LICENSE change. Intentional pre-probe stop and all functional assertions remain.
Original exact stop category stays unknown; this is not a behavioral fix. Two
prior full CI successes and third Mac failure/Linux manager cancellation remain
separate. Original reviewer/1 must independently accept; no self-approval.

Shared-index provenance:34303fce contains reviewer-prepared TASK033 evidence,
not TASK035 source, despite its mistaken message. Developer's failed add was
followed by an unguarded commit; peer bytes/history are preserved and all peers
notified. Correct source submission uses exact --only paths in checked steps.

### Independent acceptance, reviewer/1, 2026-12-07

Accepted exact source `8e3991de`, submission `87bbd70b`; all four criteria
verified. Independent128 boundary/protocol tests pass, three-file lint/format
pass, source/executor hashes match, and removing only the new observation recovers
d308 controller byte-for-byte. Original timer/stop/deadline/assertion behavior
remains unchanged. Executor red/583-pass evidence and collection qualifications
verified. No reviewer product edits or native execution. Historical error category
and Linux inner cause remain unknown; TASK-033 remains incomplete.

See [independent review](../../../probes/TASK-035/independent-review.md).
Preserve prior failure/cancellation and shared-index provenance; no behavioral
fix or successful new CI series is claimed.
