# Stable owned-Actor observer and complete functional watchdog

Source response to manager after46926750744 (15d83181). No new Native/run/retry.
Actual2FAIL/initial Stop-gate inference/timer0due remain qualified, not reclassified.

## Requirement trace and selected observer correction

FEATURE-011 R7/R8 and approved CHANGE-011 require exact pinned real clients,
verified origin, isolated normal functional scenarios and finite execution.
No requirement mandates hashing the same binary on EVERY test observation or a
3s observer performance SLA. Both choices originate b92cca98 test preparation.
Capsule verifies manifest/version/platform/pin metadata and FULL resolved binary
SHA before controller/client launch; Actor then verifies actual owned PID/birth/
cwd/executable path and records that origin. Each callback verifies that known
live origin, UUID/workspace/path/ancestry and Stop flags. It is not an external
origin discovery service and does not need a hash-result cache.

Manager explicitly approved removing ONLY redundant test observer importhashlib
and its per-event file hash. Capsule pin check, Actor binding, event origin/
PIDbirth/path/cwd/ancestry/SID/fullyIdle/continuation, freshStop/currentidle/payload
predicates stay. Product native_parent/current/allSHA checks remain byte-unchanged.
Test observer/native managed hook budgets3 are unchanged. This is removal of
unrequired duplicate test I/O, not proof the previous missing record timed out.
No global cache/new authentication framework or weaker product guard.

## Source deadline defect and selected ledger

Old controller actors*45+MAIN*15 was a coarse allocation, not a product SLA. It
omitted additional admitted CLI startup/wrapper operations, independent worker
sends/reads/exits and first8s timer wait. Delivery's9 default15 transport/history
operations plus setup45 alone reserve180s, exceeding old120s even before separate
completion observations/timer/cleanup. Source permits starting a background timer
near the initial deadline, then exiting the while loop before its first8s due.
Observed elapsed124269ms/due0 is compatible; actual timer-ready timestamp was
not retained, so no exact scheduling/observer cause is invented.

Manager selected one initial per-case deadline from this conservative full-path
ledger, SAME on both OSes. Existing45s per Actor is a setup reserve covering up
to config/prime/owned launch, not a measured sum; receiver has config/no prime.
Every actual CLI outside setup is allowed its existing20s wrapper (15+5), even
when its command requests stop/sync3. This prevents double-counting CLI admission
as only a model turn. MAIN waits remain separate because admission is not model
completion. Native/history reads and normal-exit observations use existing15s
fixture allowances; no new per-phase latency gate or policy framework.

| Mode | Actors | CLI outside setup | MAIN waits | Worker sends | Reads | Exits | Timer wait | Local restore |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| checkpoint |2|5|4|0|4|2|0|0|
| delivery |1|8|5|2|3|1|8|0|
| full legacy |2|10|6|2|5|2|8|13|

Checkpoint5CLI: primarysync/repeat/gc/receiversync/repeat. Delivery8:2messages+
2background starts+2workerStops+finalsync+gc. Full10 adds initialsync and receiver
repeat to delivery. Reads4/3/5 are required reply reads/final source read, plus
full's fixture history read. Local13 is writer3+sync5+reuse5. These count required
paths, not an upper bound for arbitrary repeated polling/OS/scheduler stalls.

Formula: actors*45 + CLI*20 + (MAIN+worker sends+reads+exits)*15 + timerwait + local.
Controllers340/378/536; existing capsule finalization+15 gives355/393/551; actual
two-case acceptance/adapter aliases get355+393+15=763. Other clients, foundation/
cycle/isolation-only retain120 and all selector guards. Mac job bound20minutes
matches existing Linux20, leaving437s for provisioning at763s watchdog; it is a
finite infrastructure envelope, not guaranteed timing. No workflow sprawl.
Only existing helper and selected Mac timeout field change. Product CLI20wrapper,
positive15, Stop3, interval8, protocol quotas, responses, guard/prefix/loss,
normal-exit oracles and one initial deadline/barrier semantics remain unchanged.

## Executor verification

650 focused PASS11.48s/Ruff+format4files PASS. Includes existing40 runner selector
combinations, actual helper mode totals and explicit short-timeout guards. Native
map complete is source assignment validation only, not executed acceptance.
Workflow actionlint PASS (empty log/exit0), checksum-pinned tool only, no client.

Actual hook.main/Actor.stops private cases retain origin/path/birth/cwd/workspace/
ancestry/UUID/busy/continuation refusals and protocol/single record. Separate REAL
capsule path tests reject mismatched manifest pin and wrong binary bytes BEFORE
confinement/client launch; fake unexecuted data only. Existing provisioning hash/
platform/integrity controls included. No repeated observer SHA/result cache.

Source controls prove exact hook delta only test hash removal; whole acceptance
module except selected pure timing helper unchanged; workflow JSON only selected
Mac15->20; ALL works/src product bytes unchanged. Capsule fullpin/Actor origin/
freshStop/currentidle/helpers/protocol/quotas/interval/negative/runner selector
bytes remain unchanged. Ledger calculator verifies actual helper against all
selected mode totals. Initial Ruff import-group finding fixed before final check.

From works/:

```
uv run --locked pytest -o addopts= -q tests/unit/test_antigravity*.py tests/unit/test_native_isolation.py tests/unit/test_ci_release.py tests/unit/test_provisioning.py
uv run --locked python ../probes/TASK-028/check_agy_owned_fixture_controls.py
uv run --locked python ../probes/TASK-028/agy_fixture_budget_ledger.py
uv run --locked python scripts/check_native_acceptance.py
uv run --locked python scripts/lint_workflows.py
```

Logs/results: agy-owned-observer-controls.log,agy-owned-observer-workflow-lint.log,
agy-owned-observer-source-controls.json,agy-fixture-budget-ledger.json.
Original reviewer assesses coherent source before manager's actual validation.
No previous Nativecause or new actualPASS claimed; TASK028WORK/all-five+cycle
pending/TASK016held/LICENSEfac6 preserved. No developer Native/push/dispatch/retry.
