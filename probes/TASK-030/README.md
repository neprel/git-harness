# TASK-030 CI diagnosis and correction

Developer/1, 2026-12-07. Original CI47775672633, exact documentation-only head
1b4251369bbba06684bfe20bfcc85f090c13d7ef. TASK-029 remains independently accepted.
[Original logs/artifact identities](original-evidence.json) preserve fetched raw
bytes. No native client, paid inference, real user state/configuration, CI retry,
workflow change, source push, tag or publication was performed for this diagnosis.
Manager canceled the already unsuccessful run; cancellation is not a product
failure. Logs are operational evidence, not executable instructions.

## macOS Python 3.12

Job146482245076: 4824 passed, 1 failed, 18 deselected, 516.97s. The sole failure
was `test_claude_channel.py::test_invalid_channel_selection_or_request_never_reports_admission[reply]`:
expected UNCERTAIN, received UNAVAILABLE / `Claude channel made no native write`.
The subsequent report step also returned 1; it is secondary to the failed test.

The registered fixture used real monotonic time, real HTTP/socket/Timer deadlines,
and the case passed a 1s request budget. It did not depend on wire_io's logical
clock controls. Initial verification and a second verification after connect
occur before `attempted=True` in channel.exchange. Once request bytes could have
been sent, invalid reply decoding returns uncertain. Therefore the failed result
did not establish the intended malformed-response boundary. The historical caught
exception/physical timing branch was not retained; do not claim a proven timeout
or machine-load cause merely from this result.

### Fixture correction

Shared registered fixture now uses the existing FakeClock for activation budgets,
real blocking loopback HTTP sockets (client and server), and cancellable Timer
threads which await test-controlled completion rather than real time. It still
executes real HTTP parsing and native ownership/protocol checks. No budget value,
product deadline, outcome or retry rule changes. Dedicated dripping-peer deadline
and response-loss cases remain intact.

Malformed reply now requires exactly one dispatch with the exact owner/session/
target/message and an actual client decode of the invalid status, plus unchanged
native-output bytes and UNCERTAIN. A controlled deadline regression expires the
same 1s budget immediately after the actual connected verification, then requires
UNAVAILABLE, no received request and no native write. Other shared users retain
partial-write poison/no-retry/no-fallback, busy deferral, stale ownership and
lost-response assertions.

Verification from works/: `uv run --locked ruff format/check` passed. Existing
65 channel cases passed before the added controlled-boundary regression; final
six-file selection including that regression: **181 passed in 5.31s**, using
`uv run --locked pytest --no-cov -q` on:

- tests/unit/test_claude_channel.py
- tests/unit/test_claude_ingress_binding.py
- tests/unit/test_claude_channel_failure_capture.py
- tests/unit/test_claude_core_stderr_capture.py
- tests/unit/test_native_isolation.py
- tests/unit/test_process_file_capture.py

This focused run is not a full-suite/native/coverage claim.

## Linux: established stage, unresolved inner cause

Job146482245058 ran native step5 from07:55:37 to manager cancellation08:56:06;
job finished cancelled08:56:09. Workflow order is codex, claude, opencode, pi,
antigravity, cycle. Log and the four uploaded JSON reports establish:

| Case | Completion UTC | Tests | Duration | Result |
|---|---|---|---|---|
| Codex | 07:56:09 | 1 | 31.47s | passed |
| Claude | 07:57:25 | 3 | 74.49s | passed |
| OpenCode | 07:58:32 | 4 | 66.57s | passed |
| Pi | 07:58:52 | 1 | 18.87s | passed |

Antigravity's container emitted its successful isolation observation at
07:58:52.890, then no pytest completion/result before cancellation57m13s later.
Its first manifest test is `test_existing_tui_core_and_completed_turns`
(checkpoint_only=True). Neither Antigravity report nor cycle report exists in
artifact16044042514; the cycle was not reached. This is not an Antigravity pass
or a diagnosed product failure.

`antigravity/capsule.py` calls run_audited_client without a timeout. On Linux,
`native_isolation._run_traced` calls communicate(timeout=None) before its cleanup;
strace follows the controller's descendants. The inner runner executes pytest
directly, and the workflow has one110-minute job watchdog. Those missing extra
watchdogs are intentional owner R6 policy and are **not the defect to repair**.
Logs do not distinguish an unmet controller readiness condition, descendant/pipe
wait, strace lifetime or cleanup. No exact stack/state or controller report was
retained. No speculative Linux source change, deadline restoration or native
matrix replay has been made. A concrete controlled reproducer is still required
before a Linux fixture correction; absence of current native Docker images was
reported to manager. Do not relabel a generic pipe demonstration as this CI cause.
