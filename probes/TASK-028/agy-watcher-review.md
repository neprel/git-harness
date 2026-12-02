# TASK-028 existing watcher/Core failure facts consultation

Reviewer: reviewer/1. Date: 2026-12-02.
Exact source: `e3af7f9b25b72502789aba720f4185c1685a2e70`.
Baseline: `c5f8ef37eb90b47f2853df2db0e4f88b51f30595`.

Qualified SOURCE/CONTROLS PASS. No concrete source blocker found to manager's
bounded next two-case hosted diagnostic. This is partial evidence work, not a
watcher/checkpoint repair or TASK-028/native parity acceptance.

## Independent verification

Exact isolated source passed **563 controls in13.91s**. From works/:

```
uv run --locked pytest -o addopts= -q tests/unit/test_antigravity*.py tests/unit/test_native_isolation.py tests/unit/test_ci_release.py
```

[Raw controls](agy-watcher-review-controls.log), [independent facts](agy-watcher-review.json).
Three-file Ruff check/format passed. Pure log controls distinguish fixed CLI
error codes from diagnostic-prefix lines, preserve zero recognized errors as
unknown rather than success, pair a valid unverified send with its preceding
valid RPC frame and clear that association for a later send without an RPC.
Malformed/private frames produce no invented send outcome or raw-value export.
Existing code ranges remain fixed; on_stop appends caller7 without renumbering.

The failed-command call helper now shares the pure parser. Independent normalized
AST comparison retains its entire subprocess invocation, options, assertions,
exception handling and return flow after only diagnostic parsing is removed.
Full controller AST matches baseline after reversing only the pure parsers,
watcher-log summary, caller enum and already-computed final scalar export. Full
capsule AST matches after reversing only the public null-summary copy. Product,
workflows, runner/scripts, shared exporter/cap, hooks, protocol and timing helper
are byte-identical. No new history read, sync, process/hash query, native request,
clock call, retry, timing change or functional relaxation.

The Core count comes from the existing actor report's canonical_event_count;
idle_reply is membership of the exact verified IDLE_REPLY in existing reply_sources.
Pending Stop and managed status/checkpoint error counts reuse existing private
facts. Absence is unknown. No child exit/status was retained, so none is queried
or invented. Watcher --timeout3 operation budget remains distinct from Stop-hook3.

Independent replay through the exact public summary/exporter augmented all four
latest retained failure records with maximal closed codes and999 counters. Largest
record2007 bytes under unchanged2048. Every measured non-null value, including
False/0, survives. Only optional None values disappear from the public copy;
the private report remains byte-equivalent as data and unknown absence never
becomes false. Old watcher_errors is represented as w_diag_lines with the same
counting semantics; historical artifacts are not edited.

## Limits and source interpretation

Run46897742951 stays FAILED2/2. Delivery reached a rendered watcher reply and
fresh completed idle Stop, then lacked the required live worker record; no timer
or full cleanup/history acceptance followed. The old diagnostic-line count1 did
not identify a CLI failure. These fields will expose the existing error code
and existing Native/RPC facts, not repair worker liveness or justify skipping it.

Checkpoint's last failed callback caller201 maps to checkpoint.on_stop before
runtime.current; that attempt did not reach synchronization. Native4events and83
reads alone did not establish exact IDLE reply match or Core4events. New cached
facts distinguish those required predicates without adding an explicit sync or
weakening the automatic-checkpoint requirement. Callback summary selects a failed
callback if any; it does not prove all callbacks failed or represent current state.

The1054ms parent measurement remains aggregate mandatory parent validation before
the pre-lock remaining check, not isolated hash cost. No budget/cache/ownership
change or prior failure-cause claim is inferred by this source verdict.

Reviewer made no product edit, coding-client/version/help invocation, user-profile
access, paid inference, hosted dispatch, push, release build/publication or account
action. Only isolated Python/unit/OS controls ran. TASK-028 remains with developer/1
in work pending actual all-five/shared-cycle evidence and whole-task review-queue
submission; TASK-016 held. No new framework or standalone preflight gate added.
