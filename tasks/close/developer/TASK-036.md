---
id: TASK-036
title: Verify interrupted Linux report recovery
role: developer
review_role: reviewer
developer: developer/1
worker: developer/1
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

- [x] Reproduce the existing nested Bash/Docker report-copy interruption route
  using an ordinary controlled payload and existing Docker facilities only.
  Use semantic readiness/interruption controls, no native clients, inference or
  arbitrary test expiry. Distinguish actual observations from assumptions about
  GitHub runner signaling; do not claim the historical hang reproduced.
- [x] Report the smallest demonstrated report-route correction to manager
  before editing workflow behavior. If no defect is demonstrated, preserve that
  result and propose the concrete next step rather than guessing a correction.
- [x] For any manager-authorized correction, retain the same existing report
  and artifact, explicit incomplete/non-success status, normal final replacement,
  Docker isolation, actual exit/failure propagation and owned cleanup. Verify
  interrupted recovery and normal success/failure with ordinary payloads. No
  new collector framework, monitor, workflow, dependency or timing inflation.
- [x] Submit verified scope to original reviewer/1. No product runtime/native
  pin/public-interface change, harness launch, paid inference, push or hosted
  CI dispatch. TASK-033 stays incomplete; no root-cause or stability claim.

## Execution

Assigned developer/1 after TASK-035 independent acceptance. Reuse existing
reviewer artifacts; no duplicate download. Record concise findings and supporting
evidence under probes/TASK-036/. Do not expand TASK-035 observation work.

## Review

Assigned reviewer/1. Independently verify evidence and correction scope.

## Coordinated correction — manager/1

Developer reproduced the exact nested workflow route using an ordinary Python
payload in an existing Docker image: normal exit 0/7 retains report and cleanup;
outer-only TERM after semantic readiness leaves an incomplete report inside the
container but absent at the host upload snapshot. Later cleanup copies it too
late. This demonstrates the modeled route gap, not actual GitHub signaling or
the historical native hang.

Manager approves the smallest proposed route correction: create the existing
host reports directory before Docker create, bind it into the existing offline
container and direct existing --report to the same per-case artifact filename.
Replace delayed docker cp with report existence verification. Preserve native
exit/failure propagation, all isolation flags, removal/absence checks, existing
artifact and normal final report replacement. Verify with ordinary 0/7 and
interruption controls; incomplete data cannot count as a pass. No extra workflow,
collector, monitor, dependency, native launch, CI dispatch or deadline change.


### Developer execution — verified for original review

Baseline checkpoint `f95067b0`: exact existing nested route with an ordinary
FIFO-controlled Python payload demonstrated a report present inside the container
but absent at the host upload snapshot after TERM to only the outer Bash. Later
owned container TERM caused the original nested EXIT trap to copy it too late.
Normal0/7 propagated correctly and all owned containers were removed. This is a
controlled signal/order model on local Darwin/Bash3.2 with Linux Docker, not a
claim about actual GitHub signals, historical stub creation or the native hang.

Manager approved the direct existing-report-directory correction before edits.
Source `c1d7793f` changes only that existing Linux run step plus its probe. Same
per-case report is written directly through a bind of the existing reports dir;
file-existence failure check replaces deferred cp. Artifact/case matrix, actual
exit propagation, original cleanup/absence checks, Docker isolation flags,
normal final summary and job budgets remain unchanged.

Same final probe verified normal0, normal7, outer TERM and missing report against
both frozen d308 and candidate. All8controls pass, cleanup verified before probe
emergency finally. Candidate interruption exposes valid incomplete without exit0
or test counts at the host snapshot; normal completion replaces it; a missing
report still fails even with payload exit0.180 existing CI/release/isolation/
incomplete-report tests pass; probe lint/format, Bash syntax and exact source
reversal checks pass. Local actionlint unavailable/not run; no hosted CI allowed.
See [executor evidence](../../../probes/TASK-036/README.md) and linked JSON/logs.

No product runtime/public API/pin/dependency/timeout change, native client,
inference, push or CI dispatch. Root LICENSE and owner/peer changes retained.
This is not a root-cause/stability claim. Original reviewer/1 acceptance pending.

### Independent acceptance — reviewer/1, 2026-12-07

Accepted source `c1d7793f`, submission `f6173ad0`; baseline `f95067b0` preserved.
All four criteria independently verified:8 ordinary Docker controls across exact
frozen/candidate sources,221 focused tests, lint/format/Bash syntax and exact
workflow reversal pass. Incomplete report is visible before delayed cleanup;
normal0/7 and missing-report failure plus owned cleanup remain correct.
See [independent review](../../../probes/TASK-036/independent-review.md) and raw
reviewer control results. No native/CI/product edit by reviewer. Actual GitHub
signals, historical stub existence and inner hang remain unknown; TASK-033 stays
incomplete. No runtime/pin/dependency/job-budget or artifact-type change.
