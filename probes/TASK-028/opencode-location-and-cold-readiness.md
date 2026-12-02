# TASK-028 owned optional-location lifecycle and second cold consumer

Manager approved this minimum pinned-API correction after the concrete
[source assessment/reproduction](opencode-registration-location-assessment.md).
Actual46943460175 remains2PASS2FAIL103.07s, independently assessed7a81f8be;
the missing-registration physical cause is still UNKNOWN. This source checkpoint
claims no native correction PASS, whole OpenCode support or TASK-028 completion.

## Product scope

Only opencode/plugin.ts changes. Exact platform/version gates remain. setup
returns an owned cleanup immediately so native UI mounting is not blocked on an
optional live location. Existing Solid createRoot/createEffect primitives start
the existing prepare/bridge chain ONCE when ACTUAL context.location exists.
No process.cwd/default-location substitute or polling loop. The initial actual
directory is canonicalized, native environment captured once, and the unchanged
registration entry rechecks current exact directory/version after prepare.

The existing prepare5000 timer, child streams/exit/frame65536/target/launch checks,
helper arguments and bridge invocation/observer behavior are preserved. One
started flag prevents retries after refusal or later location changes. Missing
location forever starts no child/bridge. Disposal removes the reactive observer,
kills any owned prepare child, waits for its existing pending/finally cleanup,
rejects stale prepare completion through disposed, and retains original captured
cleanup followed by bridge.dispose in finally. One closing promise makes repeated
cleanup calls share the same attempt/result. Existing bridge ownership, root-
family, callback, backend, SID/UID, lifecycle and enrollment logic is unchanged.
Failures use the existing registration-refused diagnostic, without claiming an
owner was enrolled. No dependency, native query, interface, timeout, quota,
history/schema, worker, framework or workflow change.

## Confirmed second test consumer

cold_controller.start_view now uses the same existing15s predicate as launch_case:
a real fixture row must contain pid AND directory before exact directory and PID
parent assertions. Neither wrong/null directory nor a different parent becomes
acceptable. Both actual consumer expressions/assertions have regression coverage;
original0bf pid-only consumers fail those controls and corrected consumers pass.
Existing20ms observation cadence and all functional assertions stay unchanged.
Previous reviewer/executor missed the second consumer; that gap is corrected.

## Verification and reproduction

From works/:

```
uv run --locked pytest --no-cov -q tests/unit/test_ci_release.py tests/unit/test_opencode* tests/integration/test_opencode_materialization.py tests/unit/test_native_isolation.py tests/unit/test_provisioning.py tests/unit/test_codex_api.py::test_kernel_peer_identity_is_the_actual_python_server_child
uv run --locked python ../probes/TASK-028/check_opencode_cold_readiness.py
uv run --locked ruff check tests/native/opencode/cold_controller.py tests/unit/test_native_isolation.py
uv run --locked ruff format --check tests/native/opencode/cold_controller.py tests/unit/test_native_isolation.py
```

- [569 passes/20.08s](opencode-location-cold-focused.log),
  [Ruff/format2](opencode-location-cold-lint.log).
- [Both original consumers fail old/pass corrected; full cold AST reverses by
  removing ONLY the extra directory predicate](opencode-cold-readiness-controls.json),
  [reproduction](check_opencode_cold_readiness.py).
- [Private uv build and wheel/sdist plugin+registration bytes match current
  source](opencode-location-lifecycle-build.json). Existing shared dist artifacts
  remain untouched. No full29 distribution replay claimed for this checkpoint.

From repo root with already available Node supporting builtin TS stripping:

```
node --test probes/TASK-028/test_opencode_location_lifecycle.mjs
node probes/TASK-028/check_opencode_location_lifecycle.mjs
node probes/TASK-028/reproduce_opencode_optional_location.mjs
```

- [17 lifecycle tests PASS/no skips](opencode-location-lifecycle-tests.log).
  The actual product plugin is run through builtin TS stripping, with controlled
  Plugin/Solid host/Bun/helper fakes. The unchanged ACTUAL registration entry
  guard executes; its native listener/bridge body is replaced, so these are source
  unit controls, not actual native Solid/Bun execution or harness proof. No new
  project dependency is installed or required by the default Python suite.
- Cases: missing->actual-ready after setup returns; ready immediate; never ready;
  dispose before first effect/during held prepare; successful stale completion
  rejected; current context changed/disappeared refused; prepare nonzero/invalid
  JSON/wrong launch/oversize refused; exact5000 timer; no repeated attempt;
  Windows/DarwinARM/wrong-version rejection; existing LinuxARM immediate path;
  captured cleanup failure still disposes once without retry.
- [Complete source controls](opencode-location-lifecycle-controls.json),
  [reproduction](check_opencode_location_lifecycle.mjs): preparation block exact
  after removing owned child-reference assignments; exact previous version/
  platform guard except deferral of actual optional location; exact original
  registration call. All other product/scripts/workflows/support/native fixtures
  remain unchanged. Native controller100/aggregate415, Agy763/isolation120, job20,
  public/negative deadlines, provider quotas and all original owner checks remain.
- [Original9c8 source counterexample](opencode-optional-location-reproduction.json)
  remains reproducible through the pinned Git revision. It establishes a source
  initialization gap, not a recovered hosted plugin error.

Upstream lifecycle provenance is URL/blob/SHA metadata only, with newly fetched
source files outside Git. Existing original upstream evidence/root LICENSE and
owner/peer changes are preserved. Return the coherent runtime/fixture correction
plus source lifecycle evidence to original reviewer before manager chooses any
next actual four-node validation. No Native/client, paid inference, run, retry,
push or dispatch. Prior actual outcomes and Agy90245489 remain; TASK-028 WORK,
remaining adapters/shared all-five Mac cycle pending/TASK-016 held.
