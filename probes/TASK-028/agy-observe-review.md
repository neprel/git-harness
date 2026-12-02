# TASK-028 observation caller and phase consultation

Reviewer: reviewer/1. Date: 2026-12-02.
Exact source: `50bde1f4fbf39d1b2588397114699945ffc4a98f`.
Baseline: `dc78182e08c9edddfab45369d3fc6468a99f2897`.

Qualified SOURCE/CONTROLS PASS. No concrete source blocker found to manager's
next bounded two-case hosted diagnostic. This is passive-only partial work, not
a callback-budget repair or whole TASK-028/native macOS acceptance.

## Independent verification

Exact isolated source passed **549 controls in10.96s**. From works/:

```
uv run --locked pytest -o addopts= -q tests/unit/test_antigravity*.py tests/unit/test_native_isolation.py tests/unit/test_ci_release.py
```

[Raw controls](agy-observe-review-controls.log), [independent scope/export facts](agy-observe-review.json).
Five-file Ruff check/format passed. Outer expiry confirms caller main and no
observe metadata; inner pre-lock expiry confirms caller observe and no lock
entry, with original user delegation. Modeled parent, preparation, pre-lock,
lock-acquisition and locked-body failures retain the original exception identity
and partial/completed phase timings. Diagnostic-clock failure while handling the
error cannot replace that original error. Existing success/identity/stale/history
and delivery controls remain passing; no coding client is invoked.

Independent whole-module AST reversal establishes runtime.py is identical after
removing only passive phase/clock assignments, exception metadata wrapper and
imports. Its original calls, hash/UID/cwd/PID/birth checks, locks, publication,
return paths and Budget remain. Registration.py is identical after removing only
caller tracking and private observe metadata in existing error JSON. Controller.py
is identical after removing only the closed summary and accepted schema variant.
Native transport, hook, protocol, capsule, composed timing helper, runner and
workflows are byte-identical to baseline.

Only diagnostic clock reads and fixed exception metadata are added; no extra
hash, process/identity query, native request, history read, cache or delivery
attempt. STATUS bridge1s, separate completed-turn1s, configured Stop3s and all
approved composed fixture bounds are unchanged. Bare re-raise preserves the
original exception and caller decision; successful observations add no output.

The controller accepts exact keys/types/ranges for phase data, maps caller/source
symbols to fixed categories and drops malformed/private values. Source locations
are existing code sites, not paths or error text. An independent replay through
record_failure augmented24 prior actual failure records with all current fields
and large finite sample values; largest2004 bytes under unchanged2048. This is a
sample check, not a raised report limit or universal size guarantee.

## Interpretation and limits

Observe phase1 covers all parent validation, not solely executable hashing;
phase2 covers original target/identity/filesystem preparation; phase3 includes
pre-call budget check plus lock acquisition and publication. lock_entered records
context entry only. Partial phase elapsed values cannot independently establish
what operation dominated. Phase4 denotes post-lock construction/optional pane;
no unmeasured tail duration is invented. Caller main vs observe distinguishes
outer pre-entry expiry from an inside-observe check. A false lock_entered alone
does not distinguish pre-check from acquisition failure.

The latest actual run46892565887 remains FAILED2/2: observe-stage expired1s budget
at innermost remaining120, no registration/probe/SEND. mutation_lock uses its own
clock/lock_timeout source and does not call Budget.remaining; the earlier exported
site was not evidence of lock-acquisition timeout. These passive additions will
observe the missing distinctions; they do not prove hash cost or justify removing
hash/owner checks, caching them, or increasing status/Stop deadlines. Source
planning retains the separate statusLine and configured Stop envelopes.

No product implementation was edited by reviewer; zero coding-client/version/help,
user-profile, paid inference, hosted dispatch, push, release build/publication or
account action. Only isolated Python/unit/OS controls ran. Prior failures and
qualified source reviews remain historical. TASK-028 stays with developer/1 in
work pending actual all-five/shared-cycle evidence and whole-task review-queue
submission; TASK-016 held. No standalone preflight gate or framework introduced.
