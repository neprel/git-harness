# Pi fixture: keep owned PTYs serviced during blocking calls

Manager-authorized minimum interaction correction after sourcecounterexample
e4f63e0d and independent consultation4e9f56f0. TEST ONLY: product/bridge/SDK/runner/
workflow/timing policy unchanged. This is not an actual hosted-Pi cause verdict or
SDK acceptance; actual47055827696 remains initial-idleFAIL75.52/recv137.

## Implementation

Existing two blocking call slots use `_with_pty_pump`: actual subprocess.run
inside run_process(), and actual HARNESSES[pi].probe inside state(). All original
arguments/options (including existing capped timeouts) are computed as before
and passed once. A temporary non-daemon Python worker executes that SAME callback
once. The controller MAIN thread keeps calling existing View.pump for ALL live
owned views whose descriptor is open; dead/closed views are skipped. With no
live views, wait for the same completion event at existing20ms pump cadence.
No new Native query, input command, delivery attempt, polling predicate, diagnostic
field, retry, product callback or timing framework.

Every started worker joins before result/error propagation and before cleanup.
Exact callback return object or SAME callback exception is propagated. Main pump
failure cannot create a false success; after joining, it propagates if callback
succeeded. If both callback and pump fail, the original callback exception is
preferred. Main BaseException cancellation is not swallowed by the pump-error
handler; callback BaseException is transported back unchanged. Worker startup
failure invokes no callback/pump or unstarted join. No worker is retained after
normal return or tested failure. The underlying original callback keeps its own
existing finite budget; no fresh join/operation deadline is granted. Existing
capsule remains the ultimate finite bound for unexpected underlying stalls.

The only View method change marks master=-1 after its existing successful close,
so later pumping cannot use a closed/reused descriptor. Existing output capture,
PID reaping/forced cleanup, trust/dwell/terminal-report handling, rendering and
manual command/echo/Enter sequencing are unchanged. Only main thread pumps and
writes existing terminal responses; worker never pumps a PTY. This is ordinary
fixture OS concurrency, not a new independent agent/Codex thread/session/service.

Positive15/CLIwrapper20/controller603/capsule628/runner643/providerhold75 are
unchanged; same one initial deadline, cleanup15, wrongowner5, workerstop3, reap2,
interval3600, timerdeath3, echo5, normalexit10, observations20, helper4/5/frame2,
all peer/UID/PIDbirth/path/profile/hash/history/uncertainty/context guards.

## Verification and reproduction

From works/:

```sh
uv run --locked pytest --no-cov -q tests/unit/test_pi_native_suite.py tests/unit/test_ci_release.py
uv run --locked pytest --no-cov -q tests/unit/test_pi* tests/unit/test_provisioning.py tests/unit/test_ci_release.py tests/unit/test_native_isolation.py tests/unit/test_codex_api.py::test_kernel_peer_identity_is_the_actual_python_server_child
uv run --locked python ../probes/TASK-028/check_pi_pumped_rpc.py
uv run --locked python ../probes/TASK-028/check_pi_pump_worker_scope.py
uv run --locked ruff check tests/native/pi/controller.py tests/unit/test_pi_native_suite.py
uv run --locked ruff format --check tests/native/pi/controller.py tests/unit/test_pi_native_suite.py
```

- [Initial existing checks](pi-pump-worker-initial.log):214PASS2.73s before new
  controls. [Focused](pi-pump-worker-focused.log):226PASS4.58s.
- [Final](pi-pump-worker-suite.log):680PASS8.64s.12 new controls prove callback
  once/argument identity/exact return/SAME ValueError+KeyboardInterrupt, main-
  thread pumping of all live views, dead/closed skip, joins before callback/pump/
  simultaneous failure, startfailure no callback, original deadline exhaustion
  with no reset, same subprocess TimeoutExpired/private partial action log,
  no-live-view completion, original no-user-input and single DSR-response logic.
  Original descriptor is positively checked closed and sentinel invalidated.
  Existing uncertainty/no-retype/render/cleanup/first-failure controls still pass.
- [Actual corrected helper counterexample](pi-pumped-rpc.json): ordinary local
  Node26.12.1/DarwinARM with synthetic SDK host, actual extension snapshot/respond/
  listen/close + actual Core protocol + ACTUAL View.pump/close/helper.1MiB synthetic
  stdout saturates owned PTY. Baseline no-pump RPC times out at137; corrected
  helper returnscurrent on ONE probe. Ordinary Python CLI-like child executing
  same actual exchange fails without pump and returnscurrent through actual
  corrected run_process/subprocess.run. This is not an actual public Core CLI or
  Native SDK execution. Wrongowner staysunknown. ALL5 processes exit0, owned
  socket dirs removed, workers joined, descriptor invalidated, extra pump input
  writes0. Existing View.close briefly writes only synthetic bytes in its private
  temporary capture; everything is removed, no raw data/path/PID exported.
- Actor gains only an optional controlled synthetic chunk count; default256
  preserves the original16MiB sourcecounterexample. New actual-pump cases use16
  chunks=1MiB, already enough to fill PTY. Initial16MiB stress exceeded the source
  control's independent5s output-marker allowance; [safe metadata](pi-pumped-rpc-initial-control.json).
  This is not a required throughput gate, product budget defect or hosted volume
  observation. Final1MiB cases pass with the SAME2s controlled probe budget;
  no production timeout was increased to make that counterexample pass.
- [Scope](pi-pump-worker-scope.json): removing helper/threading import, restoring
  only two callback call slots and removing the closed-descriptor marker restores
  ENTIRE controller execution AST to revieweda4e704e6. Existing View.pump/command/
  trust/render and every guard/payload/oracle remains unchanged. All product,
  other fixtures/runner/workflow/filter/timing bytes identical. No product build
  needed. [Lint](pi-pump-worker-lint.log):checkPASS/format2PASS.

Source facts and original controlled mechanism are linked in
[backpressure note](pi-rpc-pty-backpressure.md). These ordinary Node/Python cases
prove fixture interaction, not actual IntelNode22/Pi cause/support, earlier busy-
UNKNOWN closure, admission or normal Native exit. No SDK/client invocation, paid
inference, actual replay/run/retry/push/dispatch. Original reviewer coherent
exactsource review before manager-selected actual. TASK028WORK/PiCodexClaude+
allfivecyclepending/TASK016held/oldFAILs/Agy902OC11878/LICENSE retained.
