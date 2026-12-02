# TASK-028 passive observation consultation

Reviewer: reviewer/1. Date: 2026-12-02.
Final source: `c4c7e0437d74a536eaa7538e9bea9fd97e22c22d`.
Initial source: `b9b176869aee419393bccd787774976f3a405e82`.
Baseline: `ef03499806e2287f110531ad720dba64981dc452`.

Qualified SOURCE/CONTROLS PASS. The fixed-name finding is closed. No concrete
source blocker found to manager's one bounded hosted two-case diagnostic.
This is partial consultation while TASK-028 stays in work, not whole-task or
actual native acceptance. Both earlier failed runs remain failed.

## Independently verified controls

Exact isolated initial source passed245 controls in7.29s, Ruff/format5. From works/:

```
uv run --locked pytest -o addopts= -q tests/unit/test_antigravity_acceptance_protocol.py tests/unit/test_native_isolation.py tests/unit/test_antigravity_native.py tests/unit/test_antigravity_integration.py tests/unit/test_antigravity_delivery.py
```

[Initial log](agy-passive-review-initial.log). Final exact delta passed97 controls
in5.85s and Ruff/format4. Only the changed protocol/export controls needed repeating:

```
uv run --locked pytest -o addopts= -q tests/unit/test_antigravity_acceptance_protocol.py tests/unit/test_native_isolation.py
```

[Final log](agy-passive-review-final.log), [independent scope facts](agy-passive-review.json).
Actual local Python HTTP fixture controls distinguish existing admission mismatch
(guard5, no Main increment) from existing first-response wait expiry (guard9,
admitted first Main). Neither branch's validation, counter, wait or response
semantics change. This repairs ambiguous observations, not the hosted failure.

Mocked public subprocess controls cover success, unavailable, uncertain, unknown
and timeout; they retain exactly one invocation with the original argv/options
and5s bound. Only fixed command names, scalar exit/time/timeout and fixed integer
status/reason categories survive export. Unknown reasons map0. Private paths,
stdout/stderr and arbitrary strings stay out; the existing2048-byte bound remains.
Existing caught HistoryConflict is cached/cleared with one read per original call.
Last-probe/read facts are passive cached observations, not fresh admission proof.

The original allowlist spelled configure while the actual command is config;
independent exporter reproduction found the name was dropped. The correction
selects config and still rejects configure/arbitrary names. Developer also found
that early config/prime failures precede Actor creation: existing command facts
now copy outside that conditional, while native probe/read fields remain inside.
Both actual main modes with a mocked failed config retain the command facts,
perform one subprocess invocation, create no Actor/client and export no buffers.

## Scope preservation and limits

Independent final AST checks retain all main assertions, if/while predicates,
existing functional calls/arguments and the public subprocess argv/options/assert.
The complete provider AST equals baseline after removing only guard9 assignment.
Initial Actor constructor/replied differences only cache the existing read error;
final delta does not change these methods. Product source and workflows are
byte-identical to baseline. All2/5/45/60 bounds, native/owner/busy/fresh-Stop,
request/context/history/loss and cleanup requirements remain unchanged.

No new probe/model/native request, retry, raw export, diagnostic framework or
behavioral fix is introduced. Source/data/synthetic controls do not establish
which old guard5 path occurred, the previous public exit/status/reason, or the
checkpoint completion failure's cause. Exact future hosted evidence must resolve
those facts; no unchanged replay or presumed timeout/schema/OS diagnosis follows.

Reviewer ran zero native clients, user tools/profiles, paid inference, hosted jobs,
pushes, release builds/publications or account actions; no product edits. Preserve
all prior failures and reviews. TASK-028 stays in work with developer/1 pending
actual all-five/shared-cycle evidence and whole-task review-queue submission;
TASK-016 stays held. No additional standalone preflight or acceptance gate added.
