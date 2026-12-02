# Measured Antigravity fixture time composition

Manager-approved test-only policy after46886944214. Actual failed evidence remains:
expected empty SEND reply followed by post-model verification with expired budget;
about37s setup consumed most of old45s; checkpoint reached nested state/read2events.
No product default/model/owner relaxation or native pass is inferred.

One small helper, tests.support.acceptance.antigravity_timing, derives allowances
on BOTH supported OSes from the existing actors/Main counts and DEFAULTS.timeout:

| Case | Actors | Fixed MAIN | Controller = actors*45 + MAIN*15 | Capsule +15 |
| --- | ---: | ---: | ---: | ---: |
| Delivery | 1 | 5 | 120 | 135 |
| Checkpoint | 2 | 4 | 150 | 165 |
| Full | 2 | 6 | 180 | 195 |

This is ONE initial case-wide deadline. No per-TUI clock reset/pause and no new
setup framework. The measured initial setup and the existing receiver's setup
both fit within the composed envelope. These are finite test allowances, not
new product SLAs or guarantees of a successful run.

Positive public busy/idle messages and controller positive history reads now use
the existing15s default, with CLI wrapper15+old5grace=20. Lightweight probe1s,
configured hooks3s, short CLI timeout arguments and deliberate negative product
unit tests retain their previous arguments/bounds. The shared CLI wrapper alone
is20s. All request/content/owner/
model/fresh-Stop/history/loss/worker/exit assertions remain exact. A history read
still occurs only at the original callsite, without an extra attempt.

The existing first-response barrier waits max(0, same-case deadline-now), including
registration/CLI coordination; cleanup still releases it. Direct private provider
fixtures also get the same finite default case deadline before any request.
Admission guard/response/frame behavior and Main/Aux quotas stay unchanged.

Capsules use the helper's135/165/195s. Only Antigravity's two maintained acceptance
cases and the EXISTING equivalent adapter alias get135+165+15=315s in the outer
runner. Manager explicitly approved including this semantic alias; it already
selects the same nodes. Other clients, foundation/cycle and isolation-only retain
120s. No workflow/client/node/default/capability changes.

## Verification

From works/:

```
uv run --locked pytest -o addopts= -q tests/unit/test_antigravity_acceptance_protocol.py tests/unit/test_ci_release.py tests/unit/test_antigravity_native.py tests/unit/test_antigravity_integration.py tests/unit/test_antigravity_registration.py tests/unit/test_antigravity_delivery.py tests/unit/test_native_isolation.py
uv run --locked python ../probes/TASK-028/check_agy_budget_controls.py
```

329PASS9.29s; seven-file Ruff/format PASS. Actual HTTP synthetic controls cover
admission mismatch and finite future/expired first-response barriers (7s/0s with
no actual wait); no retry/new request. Both fake-Actor modes exercise continued
functional observation after measured37s setup, preserving phase/read/provider
facts. Existing short/negative product tests stay unchanged. Twenty outer-runner
selector controls execute the real runner with a fake process and verify ONLY
Agy acceptance/adapter=315, all other client/suite combinations=120; no native
process is created. Helper tests cover all three mode/actor/Main compositions.

Whole AST controls reverse ONLY the approved timing/import/deadline wiring in
acceptance helper/controller/provider/capsule/runner and match baseline d4174212.
Thus all other functional predicates/assertions/calls/quotas/cleanup stay exact.
Product/workflow bytes and actual hook/negative-native test files are unchanged.
Controls/reproduction are in check_agy_budget_controls.py and
agy-budget-source-controls.json; safe pytest log agy-budget-controls.log.
Maintained works/docs/testing.md and tests/native/antigravity/README.md document
this allocation and preserve earlier timing-qualified outcomes.

Return exact coherent source to original reviewer partial consultation, then
manager coordinates ONE bounded two-case native run. No local native harness,
source push/dispatch/retry/paid inference/release by developer. All prior actual
failures remain failed; TASK028WORK/all-five+shared-cycle pending/TASK016HELD.

## Original reviewer selector correction

Reviewer reproduced isolation-only with Agy acceptance/adapter selectors getting
315 even though no native cases were selected. The outer condition now explicitly
excludes args.isolation_only; actual Agy aliases still315, every isolation-only
combination120. Expanded the real-runner/fake-process matrix from20 to40 selected
paths; final CI/release controls72PASS0.45s, two-file Ruff/format PASS, all whole-AST
policy reversal checks still PASS. No other policy/product/native change.
The original329 result remains qualified for c7d27594; corrected focused result
is in agy-budget-selector-controls.log. No broad replay or native run performed.
