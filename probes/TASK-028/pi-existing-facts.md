# TASK-028 Pi TEST-only existing-facts failure observation

Manager approved a minimum observation correction after first native Pi run
46957085879 failed initial a.wait(idle) without enough retained facts. Independent
e3780d31 confirms1FAIL60.44s/noouter165expiry and UNKNOWN target/owner/probe/helper
cause. This checkpoint makes no product correction, Native SDK/title/fix PASS or
actual-cause claim; no new run/retry is requested by this evidence.

## Exact source delta

Only tests/native/pi/controller.py and its portable unit controls change.

- state() copies the ALREADY queried target-present, owner-present/alive and
  ALREADY computed probe.available/status into existing failure_observation.
  Unknown/not-yet-queried fields reset to None, not False. Idle=True and busy=False
  are known statuses; other status gives None. No SID, PID, path, payload or
  exception string is copied. Return values, predicates, exception/reread rules
  and all underlying queries keep their original order/count.
- View.pump reuses its EXISTING decoded plain buffer and existing trust/status
  fields. It records trust-prompt seen/trusted/view-exit booleans and presence of
  the11 EXISTING closed startup warning codes (10 helper codes plus startup).
  This is rendered-warning presence, not an authenticated error cause/attempt
  count. A False flag means not seen in that buffer, not a verified healthy SDK.
  The last pump/state sample is not a new atomic current-state claim.
- Existing output-only renderer facts merge per-key with setdefault so new state
  facts do not suppress them, and original False/0/None/first-renderer facts are
  retained. Renderer feed/capture/cursor/cleanup calls remain unchanged.
- A failed-work observation dict is copied BEFORE cleanup. The saved snapshot is
  restored before report writing, so cleanup pumps/renderer additions cannot
  replace first-failure facts. Other report/cleanup/action/exception behavior and
  the original cleanup deadline are unchanged. If first failure is cleanup itself,
  existing cleanup observations remain instead of fabricating an earlier failure.

No product/helper/SDK callback, common filter, capsule, runner, workflow, native
call, file/history read, clock, polling, functional gate, timeout, quota, bound,
Native input or diagnostic framework changes. Controller125/capsule150/outer165,
initial wait20 and negative tests remain. No parent/title/ownership check relaxed.

## Verification and reproduction

From works/:

```
uv run --locked pytest --no-cov -q tests/unit/test_pi* tests/unit/test_provisioning.py tests/unit/test_ci_release.py tests/unit/test_native_isolation.py tests/unit/test_codex_api.py::test_kernel_peer_identity_is_the_actual_python_server_child
uv run --locked python ../probes/TASK-028/check_pi_existing_facts.py
uv run --locked ruff check tests/native/pi/controller.py tests/unit/test_pi_native_suite.py
uv run --locked ruff format --check tests/native/pi/controller.py tests/unit/test_pi_native_suite.py
```

[568 passes/7.39s](pi-existing-facts-focused.log), including15 new controls:

- Missing target/owner, known dead owner, unknown/unavailable probe, busy and idle
  execute ACTUAL state function with exact expected query order/count and return
  identity. Original exceptions are propagated unchanged; invalid-registration
  reread occurs only under the original condition, returns unknown only on actual
  changed data. No extra probe or private metadata projection.
- ACTUAL View on an owned private Python PTY exports known warning/trust/view
  booleans; closed code set matches unchanged product extension. No Pi/Node/harness
  is executed. Original normal Python child cleanup remains verified.
- ACTUAL outer finally body captures before a cleanup that deliberately overwrites
  facts/adds renderer data; original failure dict (including None/False/0) survives,
  same single cleanup clock/deadline and report write.
- ACTUAL View.command renderer success/failure path preserves original exception,
  existing false/zero/unknown fields, one feed/two captures/one cursor/one close,
  existing input count; no raw rendered buffer/exception message reaches public
  record. Missing/malformed field privacy, false/zero/null and existing finite
  FAILURE_REPORT_LIMIT tested. Common privacy filter/bounds stay unchanged.

[Ruff/format2](pi-existing-facts-lint.log).
[Complete execution AST reversal](pi-existing-facts-source-controls.json),
[reproduction](check_pi_existing_facts.py): remove ONLY scalar projection,
renderer merge and failure snapshot; entire controller AST equals reviewedb63.
All product/capsule/scripts/workflows/support/filter/bounds bytes are unchanged.
Earlier private Python control runs remain qualified intermediate logs. No package
rebuild or29 distribution replay is needed for an unshipped test-only delta.

Return exact source to original reviewer before manager chooses any next actual
Pi validation. Static/source controls and actual1FAIL remain distinct; actual
process.title/SDK/idle/delivery/history outcome still unverified. Agy90245489,
OpenCode11878ce1 and all prior proofs preserved. TASK-028 WORK/PiCodexClaude+
shared all-five Mac cycle pending/TASK-016 held/root LICENSE unchanged.
No local Native/client, paid inference, extra run, push or dispatch.
