# TASK-030 CI diagnosis and correction

Developer/1, 2026-12-07. Original CI47775672633, exact documentation-only head
1b4251369bbba06684bfe20bfcc85f090c13d7ef. TASK-029 remains independently accepted.
[Original logs/artifact identities](original-evidence.json) preserve fetched raw
bytes. At the initial log-only diagnosis no native client was run. No paid
inference, real user state/configuration, CI retry, workflow change, source push,
tag or publication was performed. One later authorized isolated native case is
recorded below.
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
matrix replay has been made. At that point a concrete controlled reproducer was still required before a
Linux fixture correction; absence of current native Docker images was reported
to manager. The later known-exit reproducer and authorized single native case
are recorded below. Do not relabel a generic pipe demonstration as this CI cause.

## Reproduced readiness-loop defect and narrow native disposition

The known-exit lead was independently investigated, without treating it as the
historical CI cause. Actor.frame returns empty after its View observes process
exit. Both main readiness loops treated that empty frame as another readiness
poll. Existing main failure fixtures were extended: the fake view reports exit0
or exit7 at the first frame; a second frame explicitly raises a sentinel error.
Against old code, all four exit/mode combinations polled again instead of
reporting the already-known terminal result (4failed/2oldbaselinepassed). This
reproduces a latent infinite-readiness path without sleeps, timers or native code;
[red output](known-exit-red.log) records that result.

Minimal correction: assert the native view has not exited immediately after
pumping each primary/receiving readiness frame. This fails the test on semantic
terminal completion, not elapsed time. Normal close_normally is unchanged and
still requires the original two-step exit confirmation plus actual native exit0.
No new watchdog, limit, generic capture abstraction, product behavior or oracle.

Four main failure cases now verify immediate failure publication; six additional
cases execute both actual readiness-loop ASTs with exit0/7/-9 and prove no second
poll. The existing timer-order AST fixture supplies its already-live view status.
First full protocol run exposed12 obsolete fixture doubles without a view field;
adding status=None to that live-view double fixed those12cases without changing
assertions. An initial new negative fixture also lacked provider.refused before
its loop could be exercised; that test setup was corrected before the recorded
semantic red run. All107protocol cases then passed; final Claude+protocol set:
**179 passed in6.56s**, Ruff check/format clean.

### One isolated native observation, not a replay matrix

Manager authorized only the first Antigravity checkpoint test. No prior native
image survived. Rebuilt the existing tests/native/Dockerfile.foundation with
NATIVE_CLIENT=all; provisioning downloads/verifies clients without executing them.
Linux uv0.13.0 wheel was hash-verified (SHA256
5163a516b9a488bccb4001f727720b775719dfb6dcb144a9bc0ef23e5cfdd269).
An initial extraction assumed bin/ inside the wheel; it failed before extracting
or executing a tool. Correcting that extraction selected its actual script path.
This is preparation history, not a native failed run.

Image sha256:e969475ffb5e6d3f569f151df3be446a00e02873f714d9777d6b95260900735f,
ARM64. Container eb9bed39a73b46aef1e336dba42f7d2c9497becdcb84da80879f5f4a802682c2
used workflow-equivalent networknone, private HOME, local mocks, init,2CPU/2GiB,
256PIDs, dropped capabilities except SYS_PTRACE/NET_BIND_SERVICE and no-new-privileges.
No owner mount or client. Direct pytest selected ONLY
`tests/native/test_antigravity.py::test_existing_tui_core_and_completed_turns`,
with native manifest, client antigravity, addopts empty and native marker.

A temporary observer copy adds11 constant stage-file writes, closing/flushing
each write; no polling or timing mechanism. See
[diagnostic diff](controller-stage-observation.patch) and
[AST/hash binding](controller-observation-binding.json). Removing precisely those
writes yields the exact current controller AST. This observer was copied into
the private container's test fixture, not product code or native integration.
It exposed receiving-checkpoint during the same run.

Result: **1 passed in15.30s**, exit0,4MAIN/2AUX/rejected[], both native exits0,
unchanged original checkpoint/no-op/history-disabled/owner assertions.
[Sanitized result](narrow-native-result.json), [original synthetic capsule](narrow-native-capsule.json),
[identity/hash manifest](verification-identity.json), [pytest log](narrow-native.log),
[JUnit](narrow-native.xml). Actual isolation/network audit passed. All111 runtime
source/installed package files matched byte-for-byte and capsule runtime remained
unchanged. Evidence copied before container removal; absence verified. No retry,
second native case, other adapter or history cycle was run.

**The historical57-minute Antigravity wait did not reproduce.** This passing case
does not prove the new known-exit guard caused a pass or identify the old inner
wait. The four successful earlier Linux cases and manager cancellation remain
qualified exactly as above. Further native replay has not been performed.


## Final portable verification

macOS/Python3.13, exact current three-file correction:
`uv run --locked pytest -q`: **4836 passed,18 native deselected,61 warnings,
117.46s,90.95% total branch coverage, exit0**. Ruff check and format pass for
all3changed test files; git diff --check passes. No product/dependency/workflow
or deadline/limit changes. Root LICENSE remains fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341.

Linux/Python3.12.12 portable verification reuses the already-built image with
networknone/init/2CPU/2GiB/256PIDs/capdropALL/no-new-privileges and the exact three
current test files copied in. No native tests are selected. First full attempt:
**4825 passed,5 failed,24 deselected,134.32s,90.96% branch coverage, exit1**.
All5failures were missing /workspace/.github/workflows: the existing native
Dockerfile copies only works/, so this ordinary full-suite invocation lacked
root CI fixture inputs. This was the developer's environment preparation omission,
not a runtime/test/workflow defect. The failed log is preserved unchanged. Exact
root .github was then copied into the stopped container without changing source,
and the same portable full command rerun once to verify the complete layout.


Completed-layout Linux result: **4830 passed,24 deselected,128.49s,90.96% total
branch coverage, exit0**. Six fewer tests than macOS are the intentional Darwin
kernel deselections in addition to the18native deselections. No failure, error
or unexpected skip in either final portable run. Portable container
38371eb2635702ccf76352d6348db8591d6566d6aeb277276486000d494b067f was removed and
absence verified. No native client ran in either portable attempt.

Source corrections: a5bfaa7e (shared Claude ingress control/proofs),63f5f5e6
(known Antigravity exit readiness guards/proofs). No product/default/dependency/
workflow changes. No source push or CI retry: original reviewer must accept the
coherent correction before a manager-selected normal CI push. Historical CI
cause remains qualified, not repaired by an invented timeout explanation.
