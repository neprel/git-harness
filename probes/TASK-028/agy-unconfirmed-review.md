# TASK-028 unconfirmed-send and phase observation consultation

Reviewer: reviewer/1. Date: 2026-12-02.
Exact source: `ca75f8b9874fda18ef20deb2af8caf2ec917228f`.
Controller baseline: `3cdcaf2999b487f5b7975f5d2cf956762cc5fb14`.
Original native passive-reversal baseline: `f4218e03b48e3c33eafc496faa2c6cf4e71d052b`.

Qualified SOURCE/CONTROLS PASS. No concrete source blocker found to manager's
single bounded two-case hosted diagnostic. This is passive-only partial work;
no behavioral repair, new timeout policy or whole TASK-028 acceptance is inferred.

## Independent verification

Exact isolated source passed **273 controls in7.01s**. From works/:

```
uv run --locked pytest -o addopts= -q tests/unit/test_antigravity_native.py tests/unit/test_antigravity_acceptance_protocol.py tests/unit/test_antigravity_integration.py tests/unit/test_antigravity_registration.py tests/unit/test_antigravity_delivery.py tests/unit/test_native_isolation.py
```

[Raw controls](agy-unconfirmed-review-controls.log), [independent facts](agy-unconfirmed-review.json).
Four-file Ruff check and format passed. Existing requests/counters and return
values hold for unverified/empty/nonempty replies, post-model/owner/budget failure,
logging I/O failure before/after start and silent successful send. Possible
admission remains ConfiguredSend(started=True,confirmed=False), exit5/uncertain;
no retry/fallback or new authority is introduced by reporting it.

Real private Python HTTP controls cover302, wrong/absent content type and slow
headers/body, retaining exactly one original request and total socket deadline.
RPC diagnostics use already obtained status/content categories only. Independent
whole native.py AST reversal, including assignment expressions, proves the original
short-circuit operands, header/body reads, catch types, HTTP tuples, requests,
owner/model checks and ConfiguredSend decisions remain identical.

The fixed send phase/reply/error/budget facts contain no raw response, header,
model, credential, address or exception text. None still means no confirmed body,
not necessarily no HTTP response: status/type/shape/budget refusals share it.
The controller accepts only closed numeric/bool schemas and the final existing
public reason. Diagnostics cannot replace the original result if their writes fail.

Fake-Actor controls exercise both case paths with the same cached provider
counters and deterministic setup/active timings. Existing replied() reads are
counted once each; returned events/conflict/unverified-result categories add no
read. The complete Actor AST equals its immediate parent after removing only
read counters. Main assertions, if/while predicates and existing functional
calls/arguments are unchanged. Exact subprocess argv/options still enforce5s.

The original deadline's one time.monotonic() call now names setup_started;
deadline remains that same timestamp plus45. It is not reset after setup.
Provider snapshot counts still occur after release_first.set at cleanup entry;
concurrent advancement prevents treating those counters as atomic ordering proof.
Setup/active milliseconds are elapsed observations, not new timing requirements.
Protocol, outer capsule, previously reviewed registration port, shared exporter,
run_native and workflows are byte-identical to parent. All2/5/45/60 bounds hold.

Independent replay through the exact failure exporter augmented16 prior actual
failure records with every new field and large finite sample values. Largest
record1875 bytes under the unchanged2048 limit (a different sample from the
executor's1881-byte reproduction). These are sample checks, not a raised limit.
Unknown/private strings remain filtered; no new diagnostic framework or flag.

## Qualifications

All prior actual hosted failures remain failed. Latest46879365747 established
possible admission, later valid provider follow-up context and completed cached
callbacks, but did not establish a confirmed send result, completion, full timing
chain or checkpoint failure cause. This source observes those missing distinctions;
it does not establish which branch occurred or that DEFAULTS.timeout15 would fix
it. No deadline or product behavior change is authorized by this verdict.

Reviewer invoked zero coding clients, user tools/profiles, paid inference, hosted
jobs, pushes, release builds/publications or account actions; no product edits.
Only isolated Python/unit/OS controls ran. TASK-028 remains with developer/1 in
work until actual all-five/shared-cycle evidence and whole-task review-queue
submission. TASK-016 stays held. No extra standalone preflight gate is added.
