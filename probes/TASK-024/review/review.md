# TASK-024 independent review, round 1

Reviewer/1, 2026-11-28, thread `01a220e2-cf30-7a21-bd3d-cc2b16bdf087`.
Product `b8df1438ab76b032b910ab09755ce4c71b1a2761`, evidence `8615f96`, submission `fa78199`.
Verdict: **correction required for normal launcher discovery**.
Return to original developer/1 and original reviewer/1; no contract/owner decision.

## R1 — P2: uv launcher is counted as an unrecorded worker

`worker_gc.worker_arguments` scans the first four argv fields for a basename
`git-harness` without establishing that this is the actual executed program.
It therefore recognizes `uv run /PATH/git-harness timer ...` as a worker command
on BOTH the uv launcher process and its actual worker child. The launcher PID
is added to candidates but has no worker PID record; collect then reports it as
"worker record is missing or unreadable" and stop exits5 after complete cleanup.
The product contract identifies actual workers, not their uv/uvx launchers.

[Reproduction](reproduce-uv-launcher.py) uses a normal `uv run` parent and an
executable test helper named git-harness, matching the submitted actual-worker
fixture approach. The helper publishes a real WorkerSpec/context, held lease,
PID record and proof, then waits inertly. After removing its registration, a
separate actual CLI `stop --gc --target FILE` performs cleanup.

[Result](uv-launcher.log): distinct launcher/worker PIDs; cleaned1, skipped1;
remaining worker records empty, but exit5/worker_gc_incomplete because the uv
launcher has no worker record. The actual worker is terminated, launcher reaped,
and the owning synthetic process remains unaffected. No native client/inference
or real user worker is involved; explicit private target scopes CLI cleanup.

Required correction: recognize actual supported worker executable/module/script
positions, without treating enclosing uv/uvx launcher argv as worker identity.
Retain supported Python flags and managed invocation handling. Add a normal
launcher/actual-child regression that expects successful cleanup with no bogus
unknown launcher; retain unknown reporting for actual unrecorded workers.
This is a small discovery correction, not a new protocol or broader test scope.

The initial probe attempted the real timer entry point with a test-only fake
harness name; it correctly refused unsupported harness before initializing.
[Initial error](uv-launcher-initial.log) is preserved. The corrected probe uses
the same inert real-worker API fixture pattern as submitted tests, with a real uv
parent and actual stop CLI. It establishes only the discovery/exit-code defect.

Reproduce from the exact snapshot's works/:

```
uv run --locked python /ABS/REPOSITORY/probes/TASK-024/review/reproduce-uv-launcher.py
```

## Independent checks and other criteria

Inspected source, parser/stop compatibility, complete new tests, README,
CHANGE-005 and task criteria. Dependencies003/005/023 are accepted. Explicit
versus omitted target, removed-registration recovery, two-target/current-owner
preservation, worker PID/birth/argv/lease verification, unknown/failure handling,
shared graceful deadline and selector rejection are implemented and exercised.
Existing targeted/hook paths remain separate. No extra dependencies or native
mechanics are introduced. The concrete defect above prevents full acceptance.

Exact git archive exported to `/tmp/git-harness-review-TASK-024`.
Independent macOS CPython3.13 full locked suite: **1432 passed**, one deliberate
native deselection,8 warnings, actual branch **85.57046980%**.
[Full log](full-portable.log), [coverage](coverage.json). Ruff/format pass,
121 files formatted. Full suite includes the actual CLI removed-registration
smoke, but misses a launcher parent.

Independent exact-revision Docker LinuxARM/Python3.12.12: **1432 passed**, actual
branch85.75689784%, Ruff passes. [Report](linux/report.json),
[commands](linux/commands.json). Image/archive/driver match executor evidence;
network none, no mounts, cap-drop ALL/no-new-privileges, finite resource bounds,
container removed. Source hashes match submitted evidence:
[verification](verification.json). Zero native clients launched.

Independent build/distribution rechecks deferred until correction. Prior reports
are preserved. No product/spec edit; LICENSE and peer work preserved. Return a
separate exact correction to original reviewer/1 with routine regression evidence.
