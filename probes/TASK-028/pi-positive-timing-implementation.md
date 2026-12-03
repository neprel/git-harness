# Pi stable positive fixture policy implemented

Manager selected source proposal1144cfa0; independent proposal consultation549862d8
verified the complete inventory/603+25+15 and overlapping75 provider gate. This
checkpoint implements only that coherent TEST-ONLY policy. It does not identify
the command or physical cause of47052671737, close earlier busyUNKNOWN, or prove
actual Pi support. Earlier outcomes/review history remain intact.

## Selected behavior and trace

FEATURE-001 R2/R6 DEFAULT15 and accepted Agy wrapper+existing5 policy are used for
normal positive operations. core() sends DEFAULTS.timeout (15s), its subprocess
wrapper uses20; direct busy-followup same values and literal stdin. state() probe
uses15; receiving Core run uses15 for startup, not a total interactive session
cap. Exit5/UNCERTAIN, wrong-owner refusal and every functional assertion remain.

Existing pi_timing() now returns default15/command20/controller603/capsule628/
runner643/provider_hold75. One initial work deadline only; shared cleanup15
unchanged. The helper is imported through the same known test-root mechanism as
Agy; product imports already resolve from the installed package and mandatory
installed-resource equality remains intact. Runner source/selectors and workflow
source are unchanged: BOTH OSes, only Pi non-isolation acceptance/adapter aliases
consume643. Other120, OC415, Agy763 and20min job bounds remain unchanged.

Complete ledger is in [proposal/inventory](pi-positive-timing-proposal.md) and
[proposal calculation](pi-positive-timing-ledger.json), verified against actual
current source by [scope calculator](check_pi_positive_timing_scope.py):
2ownedsetup/local-work45 +12CLI20 +7nonstartupwait20 +6probe-tail/busy15 +3echo5
+2exit10 +wrongowner5 +timerdeath3 =603. Two startup20 windows are inside the
actor45 reserves. Five probing-window tails plus directbusy are charged once,
not perpoll. Actor reserve covers full-pin/setup/localhistory IO; no new per-read
latency gate or guarantee against OS stalls. Current capsule margin25 includes
existing cleanup15 +arithmetical residual10, giving628; runner+DEFAULT15 gives643.
This is a finite fixture allowance, not a product SLA or guaranteed fit.

Provider first fixed MAIN hold now uses75=seedCLI20+heldobservation20+busyprobe15+
busyCLI20. Those steps already occur within603; hold is NOT added again. Same
release barrier, fixed responses/order, exact3MAIN0AUX quotas and context oracles.
No negative test converted into success. All Native/helper/public-product
budgets and product files are unchanged.

Preserved explicitly: wrongowner5, cleanup15, workerstop3, reap2, timerdeath3,
userinterval3600, echo5, normalexit10, existingwait20, Corehelper4/JShelper5/frame2,
all PIDbirth/UID/peer/profile/hash/ownership/history/reload/uncertainty guards.
No additional diagnostics, private fields, logger, retry or framework.

## Verification

Run from works/:

```sh
uv run --locked pytest --no-cov -q tests/unit/test_pi_native_suite.py tests/unit/test_ci_release.py
uv run --locked pytest --no-cov -q tests/unit/test_pi* tests/unit/test_provisioning.py tests/unit/test_ci_release.py tests/unit/test_native_isolation.py tests/unit/test_codex_api.py::test_kernel_peer_identity_is_the_actual_python_server_child
uv run --locked python ../probes/TASK-028/check_pi_positive_timing_scope.py
uv run --locked ruff check tests/support/acceptance.py tests/native/pi/controller.py tests/native/pi/capsule.py tests/unit/test_ci_release.py tests/unit/test_pi_native_suite.py
uv run --locked ruff format --check tests/support/acceptance.py tests/native/pi/controller.py tests/native/pi/capsule.py tests/unit/test_ci_release.py tests/unit/test_pi_native_suite.py
```

- [Initial](pi-positive-timing-initial.log):658PASS8.45s after implementation,
  before added timing invocation controls.
- [Focused](pi-positive-timing-focused.log):214PASS4.47s. Includes80 actual runner
  selector combinations,8 OC/Pi bothOS selected expiry cases (one spawn/communicate/
  close/no reset/retry/no partial-private output), single mapped Pi actual node,
  helper/capsule/controller composition and positive CLI/probe/hold controls.
- [Final](pi-positive-timing-suite.log):668PASS9.69s.10 new controls execute actual
  core() source for check/message/sync/timer (one exact argv/options invocation,
  default15/wrapper20), actual busy-send source with literalstdin and exit5 still
  required (exit0 refuses), actual receiving launch startup15 without session
  cap. Existing state test now captures actual ProbeRequest timeout15 and unchanged
  registration selector/query order. Existing explicit short5 CLI parsing test
  stays unchanged, preserving valid short-timeout inputs.
- Actual fixed_chat source with real MAIN payload oracle and controlled clock:
  firstresponse release at74s accepted, no release at75 refuses same deadline
  assertion/no response. Second MAIN bypasses hold as before; marker/count and
  one original fixed-response call preserved. Fixedpayload/role/AUX/context/guard
  negatives remain in the same suite.
- [Lint](pi-positive-timing-lint.log):checkPASS/format5PASS.
- [Scope](pi-positive-timing-scope.json): restoring ONLY selected positive
  values/deadline/helper import, provider hold and pure pi_timing definition
  restores ENTIRE controller/capsule/acceptance execution AST to reviewedc8ef.
  All product/runner/workflow/other fixture bytes unchanged. Actual fixed-path
  source counts match selected ledger, unchanged negative/cleanup/helper/oracle
  code remains byte/AST-identical. No product build needed for test-only changes.

Original reviewer coherent exactsource before any manager-selected actual run.
No Native/client/run/retry/push/dispatch by executor. TASK028WORK/PiCodexClaude+
allfivecyclepending/TASK016held/oldFAILs/Agy902OC11878/LICENSE retained.
