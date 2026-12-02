# Confirmed origin shadow and acknowledged timer cleanup ordering

Actual46923437335 proof6833ecd7 stays2FAIL. This source response does not change
its result, invent lost prior facts or attribute the sixth MAIN to one tick.

Confirmed checkpoint wiring correction is exactly registration.main's existing
metadata local origin -> context (assignment and target lookup). The separate
same-invocation origin from _observe reaches after_status unchanged. A real
registration.main -> observe/register/capture/on_stop/current/synchronize private
Core regression now appends2events and clears pending with exact original
command/stdin delegation; no mocked intermediate boundary. No new budget/guard/
interface. This corrects9525faca's own variable-shadow defect, not a Native fault.

## Smallest timer source proposal

Current controller starts timer, then on subsequent primary-loop iterations calls
actor.current and requires available+idle+some verified Stop BEFORE reaching
stop_accepted_timer. The helper itself already requires exactly one accepted
status in THIS timer log, verifies its existing worker is running and calls the
public exact-worker stop with original PID/birth/record checks. It does not need
Native availability and its result cannot prove the rendered reply or freshStop.
FEATURE-002 manual stop semantics explicitly do not depend on Native availability.
Its existing comment says stop recurrence on acknowledgement before waiting for
reply/completion; the preceding availability gate defeats that intent.

Propose move ONLY this existing helper call from the late timer branch to just
before session,state=actor.current(), after the existing submitted-input guard:

```
if timer is not None and not timer_stopped:
    timer_stopped = stop_accepted_timer(actor, timer, caller, root / 'timer.log')
session, state = actor.current()
```

Remove the old late call, keep the helper and every acceptance condition intact.
No timer interval8s, MAIN5/AUX2 quotas/schema, hook/status/CLI/stop/default budget,
case deadline, provider mock or product timer change. Still require MAIN5,
timer_stopped, exact TIMER_REPLY, CURRENT idle+fresh verified Stop and no workers,
then normal exit/final history sync/equality. An accepted log schedules cleanup
ONLY; busy/unknown/missing state must still prevent functional completion. No
receipt leaves cleanup pending, and timer_stopped prevents repeated stop.

This removes an unnecessary controller gate before cleanup. It does not prove
which extra MAIN request was refused or guarantee eliminating every race: an
operation may span8s and a second scheduled due can occur before controller gets
its acknowledgement. No automatic resend-after-uncertainty is claimed. Do not
raise quota/interval/deadline or add diagnostics from that possibility. Original
reviewer/manager select this smallest source change before implementation.

Focused control if selected: execute the ACTUAL primary-loop AST for one private
iteration with an existing timer, acknowledged/unacknowledged log and missing/
unknown/busy probe. Accepted receipt must call exact existing cleanup BEFORE
probe, no duplicate stop; unknown state still cannot satisfy completion. Source
reversal must restore the whole controller exactly; product/helper/interval/
quota/functional assertions stay byte/AST unchanged. No Native/newrun.

## Authorized correction and executor verification

Manager approved exactly the guarded cleanup move; reviewer source consultation
supports it with the original scope/uncertainty. Implemented only that move and
the two registration metadata-name substitutions. No product behavior change
beyond correctly preserving the authorized local origin. All timer product code,
helper, quota, interval8s, delivery/Stop/origin guards, budgets and final oracles
are unchanged. Accepted log still only schedules cleanup, never proves completion.

618 focused PASS11.90s; Ruff/format4files PASS. Real registration.main-through-Core
regression has no mocks of observe/register/capture/after_status/on_stop/current/
synchronize: exact original delegate/stdin preserved,2events appended/pending
cleared and no unverified status error. This covers the wiring missed by605 and
the independently accepted old source checkpoint; that old ready verdict is
superseded for the demonstrated shadow defect, not rewritten as a native pass.

Twelve controls execute the ACTUAL primary-loop AST for exactly one iteration,
using the real stop_accepted_timer and bounded timer log with private fake worker/
stop/probe surfaces. Acknowledged1 stops before missing/unknown/busy probe,
unacknowledged0 does not stop, already_stopped prevents duplicate stop. Unknown/
busy/missing availability still exits the iteration before functional completion;
no provider quota/reply/freshStop bypass. This models the exact control-flow
regression without claiming the real sixth MAIN was one particular tick.

Whole registration bytes equalbd23c4e7 under ONLY the metadata local rename;
whole controller bytes equal it under ONLY the existing guarded cleanup move.
Every other product/receipt helper/runtime/Native/protocol/oracle/hook/interval/
quota/report/timing/workflow byte is unchanged. Controls/result:
check_agy_shadow_timer_controls.py,agy-shadow-and-timer-source-controls.json,
agy-shadow-and-timer-controls.log. Initial Ruff line/import format findings were
corrected before final checks; no new actual Native result.

From works/:

```
uv run --locked pytest -o addopts= -q tests/unit/test_antigravity*.py tests/unit/test_native_isolation.py tests/unit/test_ci_release.py
uv run --locked python ../probes/TASK-028/check_agy_shadow_timer_controls.py
uv run --locked ruff check src/git_harness/harnesses/antigravity/registration.py tests/native/antigravity/controller.py tests/unit/test_antigravity_acceptance_protocol.py tests/unit/test_antigravity_checkpoint.py
uv run --locked ruff format --check src/git_harness/harnesses/antigravity/registration.py tests/native/antigravity/controller.py tests/unit/test_antigravity_acceptance_protocol.py tests/unit/test_antigravity_checkpoint.py
```

Original reviewer assesses coherent correction before manager selects actual
validation. No Native/newrun/retry/push/dispatch, no3s-fit/delivery/timer pass or
exact rejected-request cause claim. All prior actual failures/passes retained;
TASK028WORK/all-five+shared-cycle pending/TASK016held/LICENSEfac6 preserved.
