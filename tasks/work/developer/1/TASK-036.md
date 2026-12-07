---
id: TASK-036
title: Verify interrupted Linux report recovery
role: developer
review_role: reviewer
developer: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-011"]
depends_on: ["TASK-034"]
---

# Existing report recovery on cancellation

## Source

TASK-034 requires interrupted native progress to remain recoverable in the
existing report. Actual CI47818605267 Linux artifact16060539784 retained only
four completed adapter reports, without Antigravity final/incomplete data or
cycle. Manager canceled after 26+ minutes; first Agy isolation ran from
12:22:07.752 UTC until cancellation12:45:00.043 UTC without inner result.
Logs show artifact upload before orphan Bash/Docker cleanup. Existing tests
prove interrupted filesystem state, not hosted runner cancellation-to-copy order.
Neither the missing artifact nor those logs establish whether the in-container
stub was written or the historical inner blocking cause.

See [reviewer source assessment](../../../probes/TASK-033/linux-cancellation-recovery-review.md).
Owner requests stable functional tests and repeatable full CI, without fragile
test deadlines or unnecessary infrastructure.

## Acceptance criteria

- [ ] Reproduce the existing nested Bash/Docker report-copy interruption route
  using an ordinary controlled payload and existing Docker facilities only.
  Use semantic readiness/interruption controls, no native clients, inference or
  arbitrary test expiry. Distinguish actual observations from assumptions about
  GitHub runner signaling; do not claim the historical hang reproduced.
- [ ] Report the smallest demonstrated report-route correction to manager
  before editing workflow behavior. If no defect is demonstrated, preserve that
  result and propose the concrete next step rather than guessing a correction.
- [ ] For any manager-authorized correction, retain the same existing report
  and artifact, explicit incomplete/non-success status, normal final replacement,
  Docker isolation, actual exit/failure propagation and owned cleanup. Verify
  interrupted recovery and normal success/failure with ordinary payloads. No
  new collector framework, monitor, workflow, dependency or timing inflation.
- [ ] Submit verified scope to original reviewer/1. No product runtime/native
  pin/public-interface change, harness launch, paid inference, push or hosted
  CI dispatch. TASK-033 stays incomplete; no root-cause or stability claim.

## Execution

Assigned developer/1 after TASK-035 independent acceptance. Reuse existing
reviewer artifacts; no duplicate download. Record concise findings and supporting
evidence under probes/TASK-036/. Do not expand TASK-035 observation work.

## Review

Assigned reviewer/1. Independently verify evidence and correction scope.
