# TASK-028 selected OpenCode aggregate watchdog correction

Manager authorized ONLY existing OpenCode acceptance/adapter outer allowance
4*existing controller100 + DEFAULT15 =415, on BOTH OSes, after actual46940958640
exhausted outer120 and yielded no per-case result/report. Independent assessment
6d9ec327 confirms that limited fact and source conflict. No exact slow case or
physical cause is known; the prior2PASS2FAIL and corrected-run unknown verdict
are preserved. No retry/native run is included here.

## Exact correction

One small helper in existing tests/support/acceptance.py obtains the actual
OpenCode acceptance node count and existing100 controller allowance plus one
DEFAULT timeout reserve. The native wrapper now reads the same100 value from
that helper; it does not change its controller limit. The existing run_native
selection sets415 ONLY for non-isolation OpenCode acceptance and adapter aliases.
All other paths keep120 or the existing selected Agy763. One initial communicate
call/deadline, cleanup, timeout failure/exit4 behavior and no-retry semantics stay.

This is the manager-selected finite aggregate execution allowance, not a worst-
case proof of every OS wait, a guarantee of fit, a new product SLA, or a phase
reset. The15s is one aggregate reserve; no individual preflight/wrapper budget
was widened. Job20min, controller100, product/public/negative timeouts, provider
quotas, functional controllers, guards, isolation and workflow are unchanged.

## Verification and reproduction

Run from works/:

```
uv run --locked pytest --no-cov -q tests/unit/test_ci_release.py tests/unit/test_opencode* tests/integration/test_opencode_materialization.py tests/unit/test_native_isolation.py tests/unit/test_provisioning.py tests/unit/test_codex_api.py::test_kernel_peer_identity_is_the_actual_python_server_child
uv run --locked python ../probes/TASK-028/check_opencode_aggregate_watchdog.py
uv run --locked ruff check tests/support/acceptance.py scripts/run_native.py tests/native/test_opencode.py tests/unit/test_ci_release.py
uv run --locked ruff format --check tests/support/acceptance.py scripts/run_native.py tests/native/test_opencode.py tests/unit/test_ci_release.py
```

- [568 passes/25.71s](opencode-aggregate-watchdog-focused.log), including80 actual
  runner selector combinations:5clients x4suites x2isolation values x2OSes.
  OpenCode's actual four unique mapped functions exist; the actual wrapper AST
  still resolves controller timeout100 and helper gives415. [Initial119 CI
  checks/1.13s](opencode-aggregate-watchdog-tests.log).
- Four negative actual-main controls (both aliases/both OSes) inject expiry at
  communicate415, verify one spawn/one timeout call/one cleanup, exit4, no report,
  no partial-output disclosure, retry or deadline reset. No native executable.
- [Ruff/format4](opencode-aggregate-watchdog-lint.log).
- [Complete source controls](opencode-aggregate-watchdog-controls.json),
  [reproduction](check_opencode_aggregate_watchdog.py): remove only helper,
  reverse wrapper literal100 refactor and remove ONLY selected OC runner branch,
  then complete modules' ASTs equal reviewedbc5. Product modules, workflows,
  functional controllers and isolation bytes all remain unchanged.

All product bytes are unchanged; rebuilding/repeating29 distribution checks is
unnecessary for this test-only delta. No new dependency, workflow, input, matrix,
framework, diagnostic mechanism or automatic client replay was introduced.
Original reviewer verifies this exact source correction before manager selects
any next actual run. TASK-028 WORK; other native adapters/all-five Mac cycle
pending, TASK-016 held. Agy90245489/old OpenCode evidence/root LICENSE preserved.
No local Native/client, push, dispatch, extra run or paid inference.
