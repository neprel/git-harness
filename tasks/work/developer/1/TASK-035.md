---
id: TASK-035
title: Retain actual Antigravity stop failure code
role: developer
review_role: reviewer
developer: developer/1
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

- [ ] Project the actual known CLI error category from the already captured
  stderr at the existing Antigravity call() failure boundary into existing
  closed numeric failure facts. Reuse the existing reporting path; unknown or
  malformed input remains unknown. No raw output, paths, transcripts or new
  collection framework/artifact type.
- [ ] Verify the actual call boundary distinguishes lock_timeout and
  uncertain_worker despite identical exit 5, with meaningful unknown/private
  input controls. Preserve original failure, exit code, assertions and privacy.
- [ ] Preserve intentional stopping immediately after acknowledged timer
  delivery before unavailable/unknown/busy probe; do not await idle, retry stop
  or message, increase deadlines, weaken functional oracles or change runtime,
  public interfaces, workflow, dependencies or native pins.
- [ ] Submit verified work to original reviewer/1. No native client runs,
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
