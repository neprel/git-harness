# TASK-028 minimal OpenCode fixture observation correction

Corrections are TEST ONLY. Product modules, native ownership guards, scripts,
workflow selection, quotas, timeouts and actual acceptance outcomes remain
byte-for-byte unchanged from ready0bf87806. The actual46937766481 result remains
2PASS/2FAIL and independently qualified at5dc9eb93. This checkpoint does not claim
it establishes the physical causes or fixes every possible native failure.

## Missing directory row

The failed assertion reads native["directory"] at cases_controller153. Its
readiness lambda accepted any row containing pid; the fixture emits its initial
pid with optional context.location?.directory, so JSON can omit directory.
The actual raw native row/context was not retained. Consequently this demonstrates
an unsafe test-row assumption, not a confirmed product startup fault.

The existing20ms fixture observer now includes actual process.pid and optional
context.location.directory in its existing changing-value record. A location
change can produce a later actual observation even without a route change.
The same existing15s wait selects a row with BOTH keys. It does not substitute
cwd, infer native directory, accept a different directory, or use an old captured
activation. The exact directory equality and native PID parentage assertion
still runs unchanged, followed by unchanged actual environment/registration/
backend/delivery/exit checks. If the fact never arrives, the original bounded
wait fails; if the fact is wrong/null, the original assertion fails.

## Cold process observer

The retained psutil exe/guess_it/_psosx.wrapper frames do not identify subtype,
PID or originating caller. The cold fixture's global scan previously inspected
exe of every live non-zombie process. An unrelated protected Mac process can
therefore abort a private fixture's no-helper assertion; this is a source-supported
counterexample, not a recovered actual exception identity.

The fixture now checks real UID equals os.getuid() BEFORE reading executable.
The existing native backend contract already requires this UID; foreign-user
processes cannot be this private fixture's verified OpenCode backend. This scopes
only the test observation to that existing fact. Matching current-UID live
non-zombie OpenCode processes are still reported. NoSuchProcess is still the ONLY
caught exception. Current-UID AccessDenied/unexpected identity errors still
propagate/fail; no blanket inaccessible-process ignore or product guard change.
This does not prove an inaccessible current-UID process was not the actual cause;
such a failure remains visible in the next authorized actual run.

## Evidence and reproduction

Run from works/:

```
uv run --locked pytest --no-cov -q tests/unit/test_opencode* tests/integration/test_opencode_materialization.py tests/unit/test_native_isolation.py tests/unit/test_provisioning.py tests/unit/test_ci_release.py tests/unit/test_codex_api.py::test_kernel_peer_identity_is_the_actual_python_server_child
uv run --locked python ../probes/TASK-028/check_opencode_fixture_correction.py
uv run --locked ruff check tests/unit/test_native_isolation.py tests/native/opencode/cases_controller.py tests/native/opencode/cold_controller.py
uv run --locked ruff format --check tests/unit/test_native_isolation.py tests/native/opencode/cases_controller.py tests/native/opencode/cold_controller.py
```

[523 passes/19.69s](opencode-fixture-correction-focused.log), including four new
cases executing the actual existing readiness lambda/assertion and cold scan AST,
not copied implementations. They cover initial pid-only/later actual directory,
wrong-directory rejection/parent check, foreign UID avoidance, actual current-UID
Native candidate retention, disappearance and current-UID AccessDenied propagation.
[Initial45-test control](opencode-fixture-correction-tests.log),
[Ruff/format](opencode-fixture-correction-lint.log).

[Source and original-regression controls](opencode-fixture-correction-controls.json)
with [reproduction](check_opencode_fixture_correction.py) demonstrate both positive
regressions FAIL against original source and PASS corrected source. Full controller
AST/fixture bytes reverse to original by removing ONLY documented corrections;
all product/scripts/workflows stay unchanged. No test rebuild is needed for
unchanged product package bytes; previous independent29 distribution checks keep
their original scope. No Native invocation, paid inference, run, retry or push.

Return this scoped correction to original reviewer/1. Manager selects any next
actual scope only after review. Agy90245489 and OpenCode's qualified two passes,
all failures and root LICENSE are preserved. TASK-028 WORK; other adapters/shared
all-five Mac cycle pending; TASK-016 held.
