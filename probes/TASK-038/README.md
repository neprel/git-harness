# Original timer status observation

Source: `c83e7c57` (five files, verified exact commit tree and empty index).
Executor: developer/1. Environment: Darwin arm64, Python3.13.0, uv0.13.0.

## Change and traceability

TASK-038 adds only `original_timer_exit_status` to the existing diagnostic
report path. OriginalTimerExit.observed receives the controller report and calls
the existing Darwin observe helper after the exact PID/filter/flags assertions
and wait-status decoding, immediately before the unchanged status==0 assertion.
The controller passes its existing report only after native exit0 is observed.
Failure handling still saves that report before fixture cleanup. No new capture
route, raw output or process path is added.

The existing record_failure artifact and closed stdout projection retain exact
integer statuses in [-255,255], including zero and negative signal values.
Explicit None remains unknown; missing/invalid input is not converted to zero.
Bool, float, oversized integers and structured/text values are rejected for this
new field at both report boundaries. Existing other fields retain their behavior.

The event subscription, blocking control(None,1,None), captured PID/birth,
zero-status assertion, history order, failure cleanup and functional lifecycle
assertions remain unchanged. No runtime/public interface/workflow/pin/deadline,
message/stop retry or readiness change is included. TASK-037 remains unchanged.

## Verification

Run from works/ using existing locked dependencies:

```
uv run --locked pytest --no-cov -q tests/unit/test_claude_darwin_native_fixture.py tests/unit/test_claude_failure_stdout.py
# 69 passed
uv run --locked pytest --no-cov -q tests/unit/test_claude_darwin_native_fixture.py tests/unit/test_claude_failure_stdout.py tests/unit/test_claude_full_failure_content.py tests/unit/test_native_isolation.py
# 143 passed
uv run --locked pytest --no-cov -q tests/unit/test_claude*.py tests/unit/test_cycle_claude_observation.py tests/unit/test_native_isolation.py
# 1280 passed in 16.98s; no skips/failures
uv run --locked ruff check tests/native/claude/channel_darwin.py tests/native/claude/channel_controller.py scripts/run_native.py tests/support/native_isolation.py tests/unit/test_claude_darwin_native_fixture.py
# All checks passed
```

Actual Darwin-kernel tests use the existing helper with three ordinary local
Python children, stdin-held until observation is armed: normal0, nonzero7,
SIGTERM(-15). Parent returncode independently confirms each actual status.
Both nonzero cases still require the original assertion to fail. All three
statuses survive helper -> controller-shaped report -> actual record_failure
JSON file -> closed stdout numeric projection, before test cleanup. These tests
introduce no per-test wait limit, harness invocation or inference.

Portable controls cover absent event, wrong PID/filter, EV_ERROR, missing exit
or exit-status flag, malformed status data and undecodable stopped status.
Invalid events never acquire a timer status. Existing birth/subscription and
functional lifecycle negative controls remain. Additional roundtrip/direct
stdout controls cover unknown None, signed boundaries, malformed types/ranges
and private text/path sentinels; neither output exposes the sentinel.

`git diff --check` passed. Root LICENSE SHA256 remains
`fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341`.
All ordinary test children completed; no native clients, Docker containers,
inference, push or hosted CI were launched for this task.

## Limits

Historical CI47830425859 exact9b Mac Channels testcase failed at13:37:24 UTC
after native exit0 and valid original timer event, before manager cancellation.
Its actual decoded nonzero status and cause remain unknown; this diagnostic
does not reconstruct them or justify a behavioral fix. The Mac job conclusion
remains manager-cancelled; the earlier testcase failure remains distinct.
TASK-033's three-pass goal remains incomplete. This is not native acceptance
or a correction of the historical timer behavior. Independent review pending.
