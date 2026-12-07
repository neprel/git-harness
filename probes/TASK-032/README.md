# TASK-032 traced capture diagnosis and narrow correction

Developer/1,2026-12-07. Only test support/cases change; no runtime/default/version,
dependency, workflow, client mode, model request, CI retry/push or publication.
No host native client or paid inference. Real strace controls used the existing
private Linux ARM64 Docker image and ordinary Python only. Original independent
review remains required. [Source/evidence hashes](verification.json).

## Historical observations remain distinct and unknown

Reuse the original logs/identities without another collection pipeline:
[TASK-030 original CI evidence](../TASK-030/original-evidence.json),
[TASK-031 subsequent CI evidence](../TASK-031/verification.json).

| Run | Completed Linux cases | Last observable case/container | Inner controller/process/stdio state |
|---|---|---|---|
| 47775672633 | Codex1,Claude3,OpenCode4,Pi1 passed | First Antigravity case,57m13s without a result | Not retained |
| 47788606508 | Codex1,Claude3 passed | First OpenCode case,23m49s without a result | Not retained |

Both runs were manager-canceled after separate failures. Neither log proves a
controller exit, tracer exit, blocked PIPE EOF, failed cleanup or common cause.
Native root-family readiness and server shutdown waits can also keep the
controller itself alive. This correction **does not claim either hang fixed**.
It adds no speculative controller change or native replay.

## Controls which do not justify a lifetime change

[live-tracer-root7.py](live-tracer-root7.py) exercises the original helper using
real strace-f. The ordinary traced controller exits7, while its same-birth child
is held at a private Unix socket. The actual Popen tracer remains alive and the
helper remains pending until controlled child release, then returns7. This is
intentional full-descendant audit lifetime, not enough to justify a helper fix.
The corrected helper also preserves that sequence for controller exits0 and7.

An early read-only [-D observation](rejected-daemon-observation.log) proved that
mode changes Popen identity to the controller while a separate tracer remains
alive; it did not prove safe audit/cleanup. Manager excluded daemon modes/PID
brokers/tracee census. That experiment is retained as a rejected observation;
**no -D mode, PID broker or new process-identity mechanism is implemented**.
The strace argument-list AST is identical to the original aa41 helper.

## Independently reproduced exited-tracer/stdio defect

[exited-tracer-before.py](exited-tracer-before.py) starts a real default-f tracer
and a single ordinary Python tracee. The tracee publishes its PID/birth only after
binding a private Unix socket and flushing known stdout/stderr, then waits for a
controlled release. At that explicit readiness boundary, the test kills its
actual owned tracer. Popen.wait returns-9, but the tracee survives and holds
stdout/stderr. The old communicate call remains pending and cannot reach owned
cleanup. Only manual tracee release permits return-9 with the exact bytes.
[Original output](exited-tracer-before.log). This is a concrete error/EOF defect,
separate from a healthy tracer intentionally following live descendants.

Minimal correction in native_isolation._run_traced: reuse existing
Processes.capture (regular files, actual tracer wait, owned-group cleanup, output
snapshot). Keep every strace argument, timeout parameter and post-spawn network
audit. No new monitor, wrapper, process census, deadline or framework. A failed
tracer remains a failure; a killed tracer does not prove a complete native audit.
Normal-success native audit/lifecycle oracles remain unchanged.

With the correction, [exited-tracer-after.py](exited-tracer-after.py) returns-9
without manual tracee release, preserves exact stdout/stderr, and positively
observes owned tracee termination. An initial aggregate probe asserted death
immediately after the return and failed; its [source](exited-tracer-after-initial.py)
and [log](exited-tracer-after-initial.log) are retained. The final probe awaits
actual PID/birth termination with a polling cadence and no deadline; it does not
require instantaneous kernel scheduling. No helper limit was raised or outcome
weakened.

Reviewer also identified a draft regression: moving spawn into capture/audit try
could replace prelaunch FileNotFoundError with missing-audit failure. Final audit
runs only when owned.children proves a child actually started; two new ordinary
controls retain missing-executable and spool PermissionError without fabricated
trace/audit. Started-tracer missing-audit refusal remains intact.

## Verification

Existing tests were extended to preserve real return0/7 and exact stdout/stderr
while still rejecting non-loopback traces for both statuses. The existing capture
suite verifies root wait failures/timeouts, partial bytes, cleanup failures and
regular-file behavior. Prelaunch controls above verify error propagation.

From works/:

```sh
uv run --locked ruff check tests/support/native_isolation.py tests/unit/test_native_isolation.py
uv run --locked ruff format --check tests/support/native_isolation.py tests/unit/test_native_isolation.py
uv run --locked pytest --no-cov -q tests/unit/test_native_isolation.py tests/unit/test_process_file_capture.py
```

macOS: **67passed in1.76s**. Final Linux Docker: **66passed,1 intentional Darwin
kernel deselected in0.43s**. [Mac log](focused-macos.log),
[Linux/real-controls log](final-real-controls.log). Ruff/format/diff pass.

The same final Linux container also ran the real control programs:

- Healthy tracer/controller0 and7 retain full natural descendant lifetime;
  neither returns before the held child is explicitly released.
- Actual tracer termination-9 returns that failure and exact bytes without
  external tracee release; existing group cleanup ends the tracee.
- [real-audit-controls.py](real-audit-controls.py): real loopback accepts0/7 with
  exact stdout/stderr; non-loopback attempts fail closed for0/7. Existing positive
  syscall-audit control and actual IPv4/IPv6/DNS denials pass. No native client.

For reproduction, use existing tests/native/Dockerfile.foundation image
sha256:e969475ffb5e6d3f569f151df3be446a00e02873f714d9777d6b95260900735f, private
networknone/init/2CPU/2GiB/256PIDs/capdropALL+SYS_PTRACE/no-new-privileges, cwd
/workspace/works. Copy the chosen ordinary control to /tmp and current
works/tests/support/native_isolation.py to its same image path; execute with
/workspace/works/.venv/bin/python -I -B. Do not run installed native clients.
All owned control/collection containers were removed and absence verified;
image/tool cache is retained. No owner directory was mounted.

Actual collection (not full-suite execution) of the coherent tests selected
**4840 macOS/4834 Linux**;18native tests deselected on macOS,24native/Darwin tests
on Linux. `scripts/check_native_acceptance.py` reports complete. Native12-per-OS
selection is unchanged; no native result is claimed by this task.

If the next native CI still waits, its smallest missing fact is whether the
controller and actual tracer remain alive versus only stdio EOF pending at the
last existing case/stage. Current historical reports do not retain that boundary;
this task does not invent it or authorize a broader collection infrastructure.

Root LICENSE SHA256 remains
fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341;
owner/peer edits and all accepted task/history records are preserved.
