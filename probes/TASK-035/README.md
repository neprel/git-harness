# TASK-035 executor evidence

Developer/1. This is a failure-observation correction, not a behavioral fix or
acceptance. Source commit is `8e3991de`; independent reviewer/1
must accept the task. No native client, inference, CI dispatch or push.

## Observed problem and causal limits

Exact d308de764928a284c7435d96303e5241ff0cbcbe fully passed CI47812149141 and
CI47815309535. Third CI47818605267 failed Mac Antigravity delivery, with the
other11Mac native cases passing. Existing call() asserted public stop exit0 but
observed exit5; the private result's actual stderr category was not retained.
Callback budget/lock diagnostics are separate and do not identify that CLI error.

Manager canceled remaining Linux after26+minutes. GitHub API final result is
CANCELLED for run/Linux, with Mac FAILURE and11otherjobs SUCCESS. Developer
initially misread standard watch's X as a Linux failure, then immediately
withdrew that label via native messages after reading the API. The cancellation
is not a natural test failure or proof of an inner Linux cause. Reviewer-owned
Linux cache contains only four completed adapters/9passes; no Agy/cycle or
incomplete-phase report recovered. That CI recovery gap is outside TASK-035.

Existing reviewer cache /tmp/task033-review-ci-47818605267/ and raw Mac/Linux
logs were reused without a competing fetch. Historical source and evidence stay
unchanged. Three consecutive complete CI successes have not been achieved.

## Trace and smallest authorized correction

Nonhook/nongc StopCommand.execute calls stop_workers. mutation_lock can raise
lock_timeout/5; select_workers can raise uncertain_worker/5. Worker-stop failures
instead default to exit1, and owner conflict is6. The old call() observer maps
both known5errors to identical closed fields; controlled actual-call proof and
new regression tests distinguish this information loss from a runtime defect.
Neither durations nor the callback observation justify choosing a historical code.

The existing call() exception boundary now adds command_error_code:0unknown,
1lock_timeout,2uncertain_worker. Recognition needs actual exit5 and one bounded
stderr line with the exact known prefix and a nonblank message. Empty, unknown,
malformed, oversized, ambiguous multiline and wrong-exit inputs stay unknown.
Only the numeric category enters existing failure facts; no output/path/payload,
new collector, artifact type or framework. Success and the original raised
failure stay unchanged. Existing numeric record_failure transport is reused.

Intentional stop-after-one-accepted-send before a missing/unknown/busy probe is
preserved, including the actual-primary-iteration regression. No idle wait,
stop/message retry, deadline increase, runtime/public-interface/dependency/
workflow/pin change. Claude's normal-exit finalization is a different scenario.

## Verification

From works/ with locked uv:

- New controls first reproduced missing facts:14failed/1passed. Original
  [red log](initial-red.log) preserved. This does not reproduce the historical
  hosted error category.
- Actual boundary/error privacy and existing protocol controls:128passed.
- All Antigravity unit files, isolation and incomplete-report controls:
  [583passed](focused-verification.log),9.25s, --no-cov. No full-suite/coverage
  percentage claim for this selected run.
- Three-file Ruff and format checks pass; git diff --check passes.
- [AST/source hashes](source-check.json) verify all non-call controller AST and
  original call subprocess/assert/return logic unchanged against exactd308.
- Proper --no-cov portable collection:4888selected/18native deselected (collection
  only). An earlier collection omitted --no-cov and printed a coverage warning;
  [its summary](initial-collection-summary.txt) is retained and is not an executed
  verification result. Original raw listing is /tmp/task035-initial-collection.log.

Root LICENSE SHA256 stays
fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341.
Product source, workflows, dependency files and all stop/timer assertions retain
their original behavior. Original reviewer acceptance remains pending.

## Shared-index commit provenance

Commit34303fce has a mistaken TASK035 message but contains only four reviewer-
prepared TASK033 evidence files. Developer's git add failed on index.lock; an
unguarded subsequent commit consumed the already staged peer evidence. This was
the developer's sequencing error. Peers were notified immediately; bytes remain
unchanged and history is not reset/amended. This is NOT the TASK035 source commit.
Actual task source `8e3991de` was staged, inspected and committed separately
after both peers held the index. Each dependent tool result was checked, exact
staged and committed path sets matched the three owned files, and --only paths
prevented consuming other staged work. Metadata is submitted separately.
