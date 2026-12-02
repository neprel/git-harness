# Bounded passive observations for the existing two Antigravity cases

Manager authorized the missing failure facts after actual run46870935325; this
source checkpoint repairs no product behavior and claims no native acceptance.

- Existing public command failure retains the same AssertionError or
  TimeoutExpired, no retry. It adds command name, actual returncode (null for
  subprocess timeout), elapsed monotonic milliseconds and timeout boolean.
  command_status is0 unknown,1 unavailable,2 unsupported,3 deferred,4 uncertain.
  command_reason is0 unknown or the1-based exact fixed reason in call()'s tuple;
 13 means native admission unconfirmed,12 current native model unverified,
 3 shared session availability unknown. No arbitrary reason text is exported.
- Provider guard5 remains allowed-turn mismatch; guard9 marks the existing
  first-response wait(5) expiry. No validation/order/body/budget/wait change.
- Both cases export the already cached last probe state and history_read_error:
 0 no last caught HistoryConflict,1 last read caught HistoryConflict. These
  values are observations, not a fresh admission/owner/current-state proof.
- Shared failure exporter accepts only seven fixed command-name strings;
  arbitrary strings/buffers remain filtered. Existing2048-byte bound remains.
  The prior largest delivery record plus new scalar fields serializes1438bytes.

Verification (from works/):

```
uv run --locked pytest -o addopts= -q tests/unit/test_antigravity_acceptance_protocol.py tests/unit/test_native_isolation.py tests/unit/test_antigravity_native.py tests/unit/test_antigravity_integration.py tests/unit/test_antigravity_delivery.py
uv run --locked python ../probes/TASK-028/check_agy_passive_controls.py
```

Initial affected suite244PASS7.09s. After the final new cached-read test and secret
command-name negative control, final protocol55PASS4.18s and isolation32PASS1.71s;
Final exact-source affected suite245PASS6.64s (`agy-passive-tests.log`).
Ruff/check-format5files PASS. Actual HTTP fixture distinguishes admission refusal from barrier expiry;
mocked subprocess controls cover success, uncertain, unavailable, unknown and
unchanged timeout, keeping stdout/stderr/target secrets out of exported JSON.
Caught-read control observes exactly one existing read per call, caches and clears
HistoryConflict without an extra request.

Reproducible AST controls retain all main assertions/if/while predicates and
functional calls/arguments, exact public subprocess command/options/assertion,
and the whole provider module after removing its passive guard assignment.
Product/workflow diff is empty. All2/5/45/60 bounds remain unchanged.
No local native client, hosted execution, push, retry or release by developer.
Exact source needs original reviewer consultation before manager's single hosted
bounded diagnostic. Both failed runs remain failed; TASK028work/TASK016held.

## Original reviewer correction

Reviewer found fixed exporter spelling configure differed from actual config.
Changed only that whitelist entry, retaining arbitrary-string filtering. Source
inspection also showed configure/prime failures occur before Actor creation;
command observations now copy outside the Actor conditional, with cached native
probe/read facts still conditional. No new process/request/condition/assertion.

Eight fixed-name controls (seven actual command names plus configure refusal) and
both existing main modes exercise config failure before any Actor/native creation.
Subprocess is mocked and still called once with existing5s bound; both reports
retain config/returncode/elapsed plus existing provider cleanup counters and no
private buffers. Final focused protocol+isolation97PASS5.47s; four-file lint and
format PASS; original AST controls PASS. Original independent245PASS7.29s remains
qualified for b9b17686; final delta requires only these focused controls. New-test
setup index/cleanup-counter oracle errors were corrected, not product failures;
counts retained in agy-passive-config-tests.log. No native/hosted execution.
