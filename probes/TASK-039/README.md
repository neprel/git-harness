# Lifecycle ordering diagnosis

Developer/1; probe source/evidence `e8d05975`. Darwin arm64/Python3.13.0/uv0.13.0.
No product, test-support, workflow, dependency, pin or deadline changes.

## Result

Actual ordinary worker logic reproduces exit0 or owner_changed/exit6 depending
on whether captured stop or the ownership check follows original-owner death.
Replacement and unknown-proof controls also produce6, so6 cannot be accepted as
normal cleanup without distinguishing the case. This supports an ordering
hypothesis, **not the actual cause of CI47839909697**.

| Controlled order | Actual worker exit/category | Captured callback stop |
|---|---|---|
| Live original; stop before next tick | 0/no error | Stops exact worker |
| Original exit0 observed; stop before next tick | 0/no error | Stops exact worker |
| Original exit0 observed; actual tick before stop | 6/owner_changed | Not invoked |
| Original exit0; actual register of different live owner; old callback; tick | 6/owner_changed | Refuses6/owner_changed; replacement preserved |
| Original alive; local owner proof removed; old callback; tick | 6/owner_changed | Refuses6/owner_changed; original preserved |

Every case confirms actual worker PID/birth against its published record before
the controlled event, exact captured agent identity, zero worker records after
actual process exit, no delivery and preserved registration. All ordinary owned
processes are reaped, including the still-live original/successor controls.
Only closed categories, exits, booleans and semantic order are retained.

## Reproduce and limits

From works/:

```
uv run --locked python ../probes/TASK-039/owner_order.py
uv run --locked pytest --no-cov -q tests/integration/test_worker_shutdown.py tests/integration/test_timer.py tests/unit/test_timers.py
# 44 passed in2.49s
uv run --locked ruff check ../probes/TASK-039/owner_order.py
uv run --locked ruff format --check ../probes/TASK-039/owner_order.py
# pass
```

[Final ordinary output](owner-order-macos-default-stop.jsonl) contains all five
outcomes. [Initial output](owner-order-macos.jsonl) is preserved unchanged: the
first probe used15s for the stop API argument; the final source derives the
existing default5s stop budget from DEFAULTS, with identical output. No product
budget was edited or increased. Registration retains its normal15s budget. There
is no test/phase timeout, wall-time assertion, sleep-based ordering or retry.

The probe uses real ordinary Python owner processes, actual register and local
proofs, real worker subprocesses, existing synthetic TimerHarness, actual CLI
error mapping, TimerRuntime.initialize/tick, WorkerSession, run_foreground,
worker publication/lease/SIGTERM handling, finish and stop_workers. It replaces
only TimerRuntime.run scheduling inside the disposable child: stdin gates the
first actual tick after initialization/receipt capture/publication. Clean stop
uses the real captured-owner stop path while that gate is held. Ownership
failure cases release one actual tick after the specified event. No probe result
is injected into the CLI or worker checks.

This does not run the ordinary polling loop, Claude, SessionEnd hooks or native
finalization; it proves no particular interleaving/error category in the old CI.
It sends nothing and tests no inference. Temporary isolated HOME/state/workspace
and explicit children are used; no user native configuration/state is accessed.

## Requirements and smallest disposition

[FEATURE-004 R3](../../specs/current/git-harness/FEATURE-004.md) requires exit on
removed registration or changed owner, and normal resource release. It does not
explicitly assign exit0 to natural original-owner termination.
[FEATURE-001](../../specs/current/git-harness/FEATURE-001.md) assigns6 to conflict.
[FEATURE-002 R5](../../specs/current/git-harness/FEATURE-002.md) preserves registration,
native processes/history and refuses stale callbacks before signaling successors.
[FEATURE-008 R1](../../specs/current/git-harness/FEATURE-008.md) requires exact original
receipt for final sync/stop, even after sync failure, and retains refusal of
replacement/unpaired callbacks. Its accepted native End description says the
original timer stopped; it does not independently specify the timer exit number.

Existing accepted integration test_worker_shutdown.py explicitly expects
GitHarnessError when actual original-owner death is detected, then validates
guarded final history sync after lease release. WorkerSession._current converts
unverified registration/owner/live/binding to owner_changed/CONFLICT6; it records
original liveness separately. SIGTERM handling raises SystemExit0. Timer tick
checks ownership before schedule/delivery; no1h notification is due here.

Conversely, accepted [TASK-031](../../tasks/close/developer/TASK-031.md) explicitly
requires preserving the fixture's exit0 assertion, and TASK-038 retains it.
This investigation does not override those acceptance instructions. The source
and reproduced behavior fit the existing worker-owner-loss rule; a mandatory
zero for natural owner death is not independently established by current feature
text. **Recommended smallest disposition: leave runtime and oracle unchanged
pending manager/reviewer requirements reconciliation.** No behavior correction
is justified solely by actual CI status6.

If a distinct normal-owner-ended zero result is approved as intended semantics,
the smallest candidate would distinguish only positively dead original process
with unchanged exact original registration/proof/binding and captured receipt,
then end before any send; changed/replacement/unknown cases must retain failure.
That is an **unapproved proposal**, not implemented or claimed safe by these
controls. Treating every6 as success would violate the negative controls. An
alternative is retaining current conflict behavior and separately revising the
fixture's normative expectation, but that too requires explicit disposition and
evidence that the actual failure is original termination, not unknown/replacement.
No oracle relaxation or new product requirement is made here.

## OpenCode: reuse accepted evidence, identify the missing fact

Reuse [TASK-032](../TASK-032/README.md), its accepted actual healthy tracer/root0/7
and retained-child controls, and [independent Linux output](../TASK-032/independent-linux-controls.log).
The healthy strace-f remains pending until its controlled descendant releases;
that full audit lifetime is intentional. The distinct killed-tracer-9/held-stdio
defect was corrected by existing file-backed capture. No duplicate tracer
experiment or claim of a new healthy-wait defect is made.

CI final evidence is preserved by reviewer `e999b5e1` in
[final review](../TASK-033/ci-47839909697-final-review.md). Cache reused read-only:
/tmp/task033-review-ci-47839909697/. Actual Linux reports are Codex1P,Claude3P,
and incomplete opencode-family/controller-return. Linux hit the110min GitHub
job watchdog, not manager cancellation or a natural test assertion failure.
No later Pi/Antigravity/cycle result was retained. Mac's separate actual+6 is
not backfilled into earlier historical runs.

Source family_controller.py365 places controller-return after finally: any
required TUI kill/reap, stop_io/drainer.join, PTY close, server wait/any forced
fallback, server stdout close, controller.json and tui.bin writes. Those
statements were reached/completed. However both normal and except/failed paths
reach this marker. It precedes print(report) and SystemExit; it proves neither
passing result nor successful process exit, tracer exit, outer capture return,
network audit completion or pytest completion. The recovered report is not a
success receipt. The failed path can also force cleanup before reaching it.

The current _exercise waits for run_audited_client before reading the private
controller report/asserting result, forced flags, server result and family
oracles. On Linux _run_traced calls Processes.capture with ordinary strace-f as
the Popen root; capture waits for the tracer, then runs existing owned cleanup,
reads its regular stdout/stderr files and performs full network audit. Retained
descendants are one possible remaining wait; file-backed stdout avoids the old
PIPE EOF issue. No retained fact identifies the actual blocking operation or
whether controller exit occurred. No extra controller thread beyond the joined
drainer is shown by this source assessment; that is not a live thread census.

Smallest **unimplemented** additional observation: at the same existing
controller-return report write, project closed actual controller result,
forced_tui/forced_server and existing tui_exit/server_exit. This resolves the
concrete unknown of whether the marker followed successful natural cleanup or
failed/forced cleanup without new collection route/PID broker/monitor. It still
cannot certify OS process/tracer exit or prove a hang cause. Resolve that first
before selecting any further narrowly scoped observation or correction. Do not
change tracer lifetime/flags/audit, add a deadline or weaken lifecycle oracles.

## State

No native client, inference, hosted CI, Docker, push or product change was used.
Root LICENSE SHA256 remains
fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341.
TASK-033 remains0/3 and incomplete. Independent assessment is pending.
