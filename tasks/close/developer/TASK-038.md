---
id: TASK-038
title: Retain original Claude timer exit status
role: developer
review_role: reviewer
developer: developer/1
worker: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-008", "git-harness/FEATURE-011"]
depends_on: ["TASK-031"]
---

# Actual original timer exit observation

## Source

CI47830425859 exact9b942f89 Mac Channels testcase failed at13:37:24 UTC,
before manager cancellation. controller951 asserted normal native exit0;
controller953 called OriginalTimerExit.observed(), which obtained and validated
the original known-PID exit event then failed channel_darwin.py57 status==0.
The actual decoded nonzero timer status was not retained in closed facts or logs.
This differs from TASK-031's missing immediate event. Later missing-metadata
snapshots do not establish a cause. TASK-033 three-pass goal remains unmet;
no behavior fix is justified by the retained facts.

## Acceptance criteria

- [x] Retain the actual decoded signed timer exit status through existing
  controller failure_observation and numeric record_failure reporting, only
  after original PID/filter/event flags are validated and status is decoded.
  Use the existing report; no raw logs, output, paths or new collection route.
- [x] Preserve status==0 assertion, original event wait, exact captured worker
  identity, normal native-exit ordering, before-cleanup evidence and all functional
  success criteria. No fabricated status, message/stop retry, idle wait, timeout
  increase or runtime/public-interface/workflow/native-pin change.
- [x] Verify using the actual existing helper with ordinary local Python
  children: normal0, nonzero7 and signal exit; exercise the existing closed
  report path and unknown/malformed/privacy controls. No native harnesses or paid
  inference. Do not weaken nonzero/signal failure assertions to make tests pass.
- [x] Submit exact verified work to original reviewer/1. No push or hosted CI.
  Preserve earlier task/review history and all failure/cancellation records.
  Historical actual status and its cause remain unknown.

## Execution

Assigned developer/1 after original reviewer's minimal missing-observation
assessment. Reuse /tmp/task033-review-ci-47830425859/ and existing Mac log.
TASK-037 is independently accepted; no changes to its narrow permission fix.
Read-only tracing of existing worker exit paths may continue, but coordinate any
proposed behavioral correction separately before implementation.

## Review

Executor submission: source `c83e7c57`; exact five owned paths verified after
coordinated checked staging/--only commit, index empty. Actual Darwin helper
normal0/nonzero7/SIGTERM(-15), existing JSON/stdout roundtrip and refusal/privacy
controls pass. Focused143 and broader Claude/isolation1280 tests pass; Ruff and
diff checks pass. Evidence/reproduction: [README](../../../probes/TASK-038/README.md).
Historical status/cause remain unknown; no behavior fix or native/CI/push.
Root LICENSE hash preserved. Original reviewer acceptance remains pending.

Assigned reviewer/1 for independent actual-helper and report-path verification.

### Independent acceptance — reviewer/1, 2026-12-07

Accepted exact source `c83e7c57`, submission `173759df`; all four criteria
verified. Independent143 tests pass, including actual Darwin ordinary0/7/SIGTERM
helper, existing JSON/stdout transport and unknown/malformed/privacy controls.
Five-file lint/format and exact source/AST reversal pass. Blocking event wait,
original identity/event checks, status0 assertion, native/history/cleanup ordering
and all functional criteria remain unchanged. See
[independent review](../../../probes/TASK-038/independent-review.md) and raw output.
No reviewer product edits/native harness/CI/push. Historical status/cause remains
unknown; earlier failure/cancellation records retained. TASK-033 remains incomplete.
