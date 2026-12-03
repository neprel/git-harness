# Pi existing probe-call failure observation, TEST ONLY

Manager authorized narrow observation after actual47050248564 reached initial
registration/check/seed/provider-held then busy probe UNKNOWN. No product fix,
probe outcome change, physical cause or new Native run. Earlier actual facts and
reviewera1454c24 qualifications remain intact.

## Exact observation scope

The existing native controller wraps only these three existing callable slots:
phase1 activity.select, phase2 managed.current, phase3 activity.known_activity.
Each wrapper invokes the original callback exactly once with the exact arguments
and returns its exact result. On Exception it records only the FIRST observed
caught error for the current state() sample, then bare-raises the SAME exception
object. Nested or fallback errors cannot replace it. No predicates/reasons are
reexecuted. No product ProbeResult/CLI/logger/interface/dependency change.

Six scalar fields: probe_error_phase, probe_error_kind, probe_error_site,
probe_error_line, probe_error_caller, probe_error_caller_line. Reset toNone at
start of each existing state() call; no stale error from previous startup polls.
The existing failed-work snapshot BEFORE cleanup retains these fields even if
cleanup executes more probes. This means first CAUGHT AMONG THESE THREE CALLS,
not necessarily first exception anywhere in the adapter or entire run. A primary
exception outside those slots can precede an observed fallback error.

Type/site classification reuses existing registration._error_diagnostic from the
already-caught error (same kind1..13/site1..11 enums). Test-only kind14 denotes
ProtocolError. When helper site is otherwise unknown, supplement only managed.py
with site12 using its already-caught traceback. Both walks are bounded32 frames;
truncation never invents a site. Sources are LAST KNOWN allowed frames, not
necessarily absolute innermost/immediate caller. Kind0/site0/line0 becomeNone;
source line bound999999. Metadata is integer/range validated; malformed/unknown
values becomeNone, never raw payload. Optional classifier or sink failure cannot
replace the original exception. No raw message/path/PID/content exported.

No new Native/process/history/socket request, read, clock, poll, retry or budget
change. These are wrappers around the existing calls, not another probe or
fallback. Product/history/ownership/transport guards remain unchanged. No new
framework or returned-reason inference is added.

## Verification and reproduction

Run from works/:

```sh
uv run --locked pytest --no-cov -q tests/unit/test_pi_managed.py tests/unit/test_pi_native_suite.py
uv run --locked pytest --no-cov -q tests/unit/test_pi* tests/unit/test_provisioning.py tests/unit/test_ci_release.py tests/unit/test_native_isolation.py tests/unit/test_codex_api.py::test_kernel_peer_identity_is_the_actual_python_server_child
uv run --locked python ../probes/TASK-028/check_pi_probe_observation_scope.py
uv run --locked ruff check tests/native/pi/controller.py tests/unit/test_pi_managed.py tests/unit/test_pi_native_suite.py
uv run --locked ruff format --check tests/native/pi/controller.py tests/unit/test_pi_managed.py tests/unit/test_pi_native_suite.py
```

- [Focused](pi-probe-observation-focused.log):106PASS4.10s; initial existing
  controller suite63PASS3.70s before new controls. [Final suite](pi-probe-observation-suite.log):
  658PASS7.99s after final source corrections.21 additional meaningful controls.
- Real ManagedAdapter.probe/current/known_activity path with synthetic source-
  selection fixture/protocol replies: baseline and observed have IDENTICAL
  ProbeResult and callback order for success/currentUNKNOWN/selectionerror/
  unchangederror. Actual currentUNKNOWN calls exchange twice as before; first
  phase2/error8/site12 retained instead of secondary known-writer error. This is
  Python path evidence with fakes, NOT actual held-provider cause or Native proof.
- Return and argument identity, one callback attempt, SAME exception identity,
  first failure, metadata/sink failure, closed class/site, managed-only supplement,
  unknown/malformed/noninteger/out-of-range privacy, bounded/truncated traceback,
  per-sample reset and pre-cleanup retention tested. No new query/clock behavior;
  existing state query-order/reload exception rules still pass.
- [Lint](pi-probe-observation-lint.log):checkPASS/format3PASS. Initial lint found
  test import ordering/blind assertion and optional fallback style; corrected
  before submission, with final suite covering current source.
- [Scope](pi-probe-observation-scope.json): removing only two private observer
  functions, three wrapper bindings, added imports and sixNone reset fields
  restores ENTIRE controller execution AST to29acd0b8. All product/other native
  fixture/runner/workflow/filter/budget bytes identical. No product build needed.
  Unchanged public scalar filter preserves a max-new-field sample with False/None;
  sample350B under unchanged16KiB report bound. This is a sample, not a new
  arbitrary-value/global worst-case claim. Reproducer is check_pi_probe_observation_scope.py.

Original reviewer coherent exactsource review before manager-selected actual
validation. No Native/client/run/retry/push/dispatch. TASK028WORK/PiCodexClaude+
allfivecyclepending/TASK016held/oldPiFAIL/Agy902OC11878/LICENSE retained.
