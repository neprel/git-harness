# TASK-028 measured fixture budget consultation

Reviewer: reviewer/1. Date: 2026-12-02.
Final source: `5174d20634ebbe6f0ec6a0eff7cccae8ac3534c1`.
Initial policy: `c7d27594c3decec66562a48f330ec684773649bd`.
Baseline: `d41742126bfbeececf3f44bd78d6d5b33d678ed8`.

Qualified SOURCE/CONTROLS PASS. The isolation-only selector finding is closed.
No concrete source blocker found to manager's next bounded two-case hosted run.
This is a partial consultation, not TASK-028, native Mac parity or release acceptance.

## Independent verification

An exact isolated initial snapshot passed329 controls in11.34s, Ruff/format7.
From works/:

```
uv run --locked pytest -o addopts= -q tests/unit/test_antigravity_acceptance_protocol.py tests/unit/test_ci_release.py tests/unit/test_antigravity_native.py tests/unit/test_antigravity_integration.py tests/unit/test_antigravity_registration.py tests/unit/test_antigravity_delivery.py tests/unit/test_native_isolation.py
```

[Initial log](agy-budget-review-initial.log). Final exact selector delta passed72
controls in0.76s, Ruff/format2:

```
uv run --locked pytest -o addopts= -q tests/unit/test_ci_release.py
```

[Final log](agy-budget-review-final.log), [independent scope facts](agy-budget-review.json).
Forty real-runner/fake-process combinations verify both selected Antigravity
aliases315, every isolation-only path120 and other clients/suites120. Owned
process cleanup is retained. No native process executes in these controls.

## Approved finite policy

One helper in existing acceptance.py derives the manager's explicit arithmetic
on both OSes: actors*45 + fixed Main*DEFAULTS.timeout15. Delivery120, checkpoint150,
full180; capsules add15 to135/165/195. The two maintained cases plus15 report/
cleanup allowance give315 in the external runner. Existing adapter aliases the
same nodes as acceptance; no new nodes/flags/scenarios. Initial setup remains
inside ONE finite case-wide deadline, without pauses or per-TUI resets.

Positive busy/idle public messages and positive controller history reads use the
ordinary default15. CLI wrapper20 includes the old5 startup/finish allowance.
The first-response hold uses max(0, same controller deadline-now), with unchanged
cleanup release and admission/context/Main/Aux validation. Synthetic HTTP controls
verify admission mismatch, future remaining7s and expired0s without a real wait;
both fake-Actor modes continue functional work after measured37s setup.

This shared test policy intentionally replaces the old tighter Linux/Mac fixture
numbers under the manager's written choice. It does not create a product SLA or
invalidate older timing-qualified proof. Lightweight polls, configured3s hooks,
explicit short CLI arguments and negative product-timeout tests remain intact.

Independent AST reversal of only approved timing/import/deadline wiring makes
all five execution modules identical to baseline: helper, controller, provider,
capsule and runner. All functional/assertion/identity/model/fresh-Stop/context/
history/loss/request/worker/normal-exit criteria remain exact. Product source,
workflows, hook implementation and negative native test files are byte-identical.
Documentation matches the approved shared policy and preserves unverified Mac
status and prior failed/accepted timing qualifications.

## Selector correction and limits

Initial c7 also gave315 to isolation-only with irrelevant Antigravity alias
arguments. Independent Native0 runner reproduction found this scope mismatch.
Final5174 adds only not args.isolation_only to that extension; whole runner AST
matches c7 after reversing that single condition, and only runner/selector test
files differ. The first review comparison overmatched an unrelated existing
isolation guard; the corrected exact-condition comparison passed. That was a
review-script error, not a product finding.

Measured9a89 run remains FAILED2/2: expected empty SEND reply then post-model
verification with expired2s budget; setup about37s consumed old45s; checkpoint
reached nested state and read2events. New fixture allocation addresses this
measured coupling while preserving required receipt/rechecks, uncertainty and no
retry/fallback. It is not a successful new run or proof every remaining issue is
resolved. No automatic replay is authorized by the source verdict itself.

Reviewer made no product edit, coding-client/version/help invocation, user-profile
access, paid inference, hosted dispatch, push, release build, publication or account
action. Only isolated Python/unit/OS controls ran. TASK-028 remains with developer/1
in work pending actual all-five/shared-cycle evidence and whole-task review-queue
submission; TASK-016 held. No new standalone preflight or diagnostic framework.
