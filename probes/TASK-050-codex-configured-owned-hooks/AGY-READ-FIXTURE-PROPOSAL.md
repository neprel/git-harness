# TASK050 source-only Antigravity read-fault design check

Developer/1. Source-only manager assignment; no implementation, tests, Native, CI, index or owner actions. Frozen source e71fcdd1 /44025f05cc9 remains unchanged. The old macOS Python3.11 extra cleanup failure remains unexplained; current Mac3.11 success does not identify its operation/class or establish a fix.

## Existing coverage and boundary

`works/tests/unit/test_antigravity_native.py` already separates real process behavior from injected fault categories:

- `test_real_bounded_standin_reply_and_refusal_redaction` starts the actual short Python stand-in and checks reply/redaction. Its fixture wait wrapper already calls captured real wait without a timeout; this is not deadline coverage.
- `test_timeout_or_excess_output_is_uncertain_and_child_is_reaped` has two actual child variants: an indefinitely waiting child, and excessive output. It uses real selectors and actual OS I/O, exercises kill/reap after partial operation and verifies exactly one invocation, uncertain result, actual child termination and output boundaries.
- `test_exited_leader_does_not_leave_pipe_holding_descendant_alive` separately starts an actual pipe-holding descendant, waits/reaps the leader at a known I/O boundary, expires the controlled budget and verifies the descendant is gone/zombie with finally cleanup. It exercises why group cleanup remains necessary after the leader exits.
- The current eight-fault postspawn test already injects wait/wait-timeout errors **after actual reap**. Its purpose is propagation, uncertainty and attempting every cleanup, not measuring real wait latency. The new finite receipts retain additional actual OS failures without accepting either diagnostic arbitrarily.

## Smallest proposed option: establish the read-fault precondition

For **only the read variant**, immediately before its existing injected OSError in the existing read wrapper, wait/reap the **same already spawned, finite-print child** and assert its zero exit:

```python
if fault == "read" and children and fd == children[0].stdout.fileno():
    assert children[0].wait() == 0
    raise OSError("PRIVATE pipe read failure")
```

This is a proposal, not an applied patch. It adds one fixture precondition and does not change the child script, process count, streams, parent/argv/ownership context, fault being raised or production code. The existing wrapped wait records this precondition as a reply-wait attempt. Production cleanup still calls kill exactly once, wait with the unchanged0.5 argument exactly once, then both original stream closes; the existing counts and error/uncertainty/no-retry assertions remain exact. Its cleanup wait now consumes the child's already cached actual exit rather than racing interpreter shutdown/scheduling after the read fault.

No duration value is increased and no new handshake, process, retry, sleep, service or framework is introduced. **This does add an explicit fixture wait() without a timeout**, using the existing finite child and the same pattern already present in the real-reply test; it is not a replacement or extension of the production bounded wait. If the manager's no-timeout-increase constraint excludes any new fixture wait, do not implement this option. Deterministic pre-reap cannot be obtained from poll() or a guessed sleep instead.

## Exact limits

This isolates the intended read fault from an additional **not-yet-reaped-child wait** failure. It does not make every real OS signal/stream-close operation infallible. A real cleanup-close failure must still fail the expected diagnostic assertion with the new finite receipt; do not suppress it, replace it with success or allow both errors. No retained evidence establishes that wait was the old failing operation, so this is a test-design precondition improvement only, not an old-cause correction.

Full deterministic isolation from every possible real cleanup operation would instead require replacing this unit test's process/streams/selector with controlled doubles. That is a larger fixture rewrite and would turn the test's live-child reap assertion into a model assertion. Existing live-child tests could retain the real cleanup coverage, but this larger change is not the smallest option and is **not proposed for implementation** from current facts.

Proposed source scope if manager accepts the explicit fixture wait: **one existing path**, the read branch of `works/tests/unit/test_antigravity_native.py`; no product or Native fixture change. Preserve diagnostic receipts and every current expected error/count/uncertainty/no-retry assertion. Validate only the existing eight-case parameterization and focused lint/format; no Native/full-suite repetition. Keep old hosted evidence and the current nonreproduction scope unchanged. Manager decides whether this bounded precondition is warranted or whether to retain the current receipt-only fixture until a real extra cleanup failure is captured.
