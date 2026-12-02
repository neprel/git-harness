# TASK-028 positive worker fixture timeout consultation

Reviewer: reviewer/1. Date: 2026-12-02.
Exact source: `673791fae16f60ad9bd6e1d3a05f48b743beb290`.
Baseline: `100ea5976bf93177296727b135e5b8de25260661`.

Qualified SOURCE/CONTROLS PASS. No concrete source blocker found to manager's
next bounded actual validation of the existing cases. This is a test-only partial
correction, not confirmed delivery or TASK-028/native macOS acceptance.

## Scope and independent verification

FEATURE-001 R2/R6 specify ordinary15s transport-operation default, including
watcher/timer; FEATURE-004 preserves bounded workers and no resend after uncertain
admission. The old positive test arguments3s are not a normative latency SLA or
the configured Stop3/internal callback3 envelope. Manager approved exactly two
positive watcher/timer --timeout substitutions to DEFAULTS.timeout on both OSes.

Independent byte comparison proves the entire controller equals baseline after
only those two replacements. It is the sole changed works/ path. Product,
configuration/public defaults, hooks/status/Stop, negative tests, deadline helper,
protocol/quota/interval/debounce, capsule/runner/workflows and actual test-node
assertions are byte-identical. No new diagnostic, query, request or retry.

Exact isolated relevant controls passed **194 in9.25s**. From works/:

```
uv run --locked pytest -o addopts= -q tests/unit/test_antigravity_acceptance_protocol.py tests/unit/test_native_isolation.py tests/unit/test_ci_release.py
```

[Raw controls](agy-positive-worker-review-controls.log), [independent scope/parser facts](agy-positive-worker-review.json).
Controller Ruff check/format passed. Independent evaluation of the exact two
existing AST argument lists followed by the real CLI parser confirms watcher and
timer operation timeout15 equals their ordinary public default; explicit1ms still
parses as0.001. No CLI execute method, Native process or provider turn runs in
these parsing controls. Prior owning product/negative test files are unchanged;
no unrelated broad suite replay was needed for the two-argument test delta.

The existing wrapper20 covers default15 plus5 grace; controller120/capsule135/
selected two-case runner315 remain as approved. Existing timer8s, debounce200ms,
maxwait1s, check intervals, short stop arguments and all running-worker/receipt/
owner/model/fresh-Stop/history/cleanup criteria stay exact. Timeout expiry and
uncertainty remain failures; this change cannot convert an unconfirmed send into
accepted or authorize retry/fallback.

## Actual proof and qualifications

The independently verified46907577260 checkpoint-case PASS remains qualified to
exact3e054dfc/DarwinIntel/Agy1.5.20. Its unchanged checkpoint_only branch completes
and breaks before either modified command list. Its regular/nested automatic
checkpoints, no-op, original-owner and normal-exit assertions remain intact.
No successful-case timing or global support claim is invented; full maintained
acceptance still requires both cases.

Delivery in that run remains FAILED: missing required live watcher after a
recognized delivery_uncertain terminal error. The retained stage8 pre-SEND expiry
can belong to another attempt among two batches. Neither the old final uncertainty
branch nor success with15s is proved. The same full hash/current-owner/model checks
remain mandatory, and actual next validation must preserve liveness and timer
criteria rather than weaken them. All earlier failures remain unchanged.

Reviewer made no product edit, coding-client/version/help invocation, user-profile
access, paid inference, hosted dispatch, push, release build/publication or account
action. Only isolated Python/unit/OS controls ran. TASK-028 stays with developer/1
in work pending actual all-five/shared-cycle evidence and whole-task review-queue
submission; TASK-016 held. No new SLA/framework/standalone preflight gate added.
