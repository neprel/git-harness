# TASK-024 manual worker collection

Scope: owner-requested CHANGE-005, source-contract reviewfbf43b0; dependencies
TASK-003/005/023 accepted. TASK-013 source draft stays paused at099412f.

`stop --gc` discovers current-user Git Harness watcher/timer commands, derives
canonical targets from observed argv/cwd and configured conventional filenames,
and reuses existing records/proofs, boot/PID/birth/argv and OS lease checks.
Missing registration does not prevent cleanup. A saved owner that ended/restarted,
a different current owner, or removed registration makes a verified worker an
orphan. Current workers are preserved without native socket/activation calls.
Unknown worker/owner identity is skipped; failed termination preserves records.
The last proof/identity/orphan checks happen under the target lock before SIGTERM.
Wait uses the one total deadline, including discovery and target locks. Exited
zombies are positively dead even if their parent has not reaped them yet.

Explicit `--target` restricts collection, including explicit `.`; omitted target
collects across recognized current-user workers. Known stale records at those
targets or an explicit target are cleaned. No recursive disk scan, central
registry, daemon, saved-command execution, native agent signaling, history or
registration mutation. No native clients/inference/dependency/pin changes.
Selector/hook combinations are rejected before cleanup. Output gives counts and
IDs; current skips are detailed under verbose, unknown/failure is incomplete
(exit5/1). Quiet suppresses routine output. Ordinary targeted/hook stop stays on
its existing path. Product README documents the command and scope limit.

Tests use isolated roots and owned subprocesses only. Global discovery is
restricted to the test's actual owned workers; separate real CLI smoke uses an
explicit private target. Actual worker contexts publish real PID/proof/held-lease
records and process SIGTERM. They have inert test run loops, no native clients
or message delivery. Two-target tests preserve the current worker, both simulated
harness processes, and unrelated processes. Other cases cover ended/restarted
owner, removed registration, reused worker PID, unknown/missing proof/whole
record, partial failure and shared deadline, changed classification before
signal, custom path conventions, installed entry points/Python options, other
UIDs, explicit scope, selector errors and CLI counts/quiet/verbose/exit5.

Early test-fixture setup used an existing bin directory and unsupported cwd
kwargs, then was corrected without product effects. An actual CLI wait exposed
non-child zombie handling; the final bounded wait handles that confirmed-exit
case. Initial 1430-test green results are preserved in initial-green/ before the
final ordinary Python-options command-recognition correction and two regressions;
they are not relabeled as final source evidence.

Reproduction from works/:

```
uv run --locked pytest tests/unit/test_worker_gc.py tests/unit/test_workers.py tests/unit/test_cli.py -q --no-cov
uv run --locked pytest tests/unit/test_worker_gc.py::test_removed_registration_actual_cli_smoke -q --no-cov
uv run --locked pytest -q --cov-report=json:../probes/TASK-024/coverage.json --junitxml=../probes/TASK-024/junit.xml
uv run --locked ruff check src tests scripts
uv run --locked ruff format --check src tests scripts
uv run --locked python scripts/lint_workflows.py
uv build
uv run --locked python scripts/verify_distribution.py
uv run --locked python ../probes/TASK-023/linux-verify.py b8df1438ab76b032b910ab09755ce4c71b1a2761 /ABS/UNUSED_OUTPUT
uv run --locked python ../probes/TASK-024/verify-artifacts.py b8df1438ab76b032b910ab09755ce4c71b1a2761
```

Linux verification reuses the exact existing portable driver (hash recorded in
linux/report.json), archives committed works/ plus .github/workflows/, and uses
the same Python3.12.12 ARM image with network none/no mounts/cap-drop ALL/
no-new-privileges and finite bounds. Exact commands, image/archive/driver hashes,
results and container removal are retained in linux/. This is portable Docker
verification, not hosted CI or native/release acceptance. Root LICENSE remains
owner-modified and unstaged. Independent reviewer acceptance remains required.

## Verified final checkpoint

Product b8df1438ab76b032b910ab09755ce4c71b1a2761:193 focused tests,1 separate
actual CLI/worker smoke,1432 full macOS3.12.13 and1432 LinuxARM3.12.12 tests pass,
no skips/one deliberate native deselection. Actual branch85.5705%/85.7569%.
Ruff/format/workflow lint/build and29 installed distribution checks pass.
Three changed wheel modules and four sdist source/README paths match exact
committed source bytes. [Exact verification](verification.json),
[full macOS](full-portable.log), [full Linux](linux/full.log),
[actual worker smoke](actual-worker-smoke.log). All own checks/container ended.
Owner LICENSE untouched/unstaged; no native support/release acceptance claimed.


## R1 launcher correction, 2026-11-28

Reviewb5a532e confirmed a normal uv launcher was mistaken for a second actual
worker, causing exit5 after successful cleanup. Product
f8d9be81d79f9757802989b8dcd2e0565a2bcd61 recognizes the actual program or Python
operand instead of searching launcher argv. Retains interpreter options/managed
invocations and real unrecorded-worker unknown reporting; no cleanup/CLI change.
Original unchanged reviewer reproduction now exit0/cleaned1/skipped0/failed0.
Real uv launcher+worker/actualCLI and3 ordinary launcher argument regressions pass.

197 focused/1436 macOS3.12.13+LinuxARM3.12.12 portable pass, no skips/one native
deselection; actual branch85.6241/85.8098%. Lint/format/workflows/build/29dist,
3wheel/4sdist committed source byte matches pass. [Correction and commands](correction-r1/README.md),
[exact verification](correction-r1/verification.json). Prior review/task evidence
unchanged. All own checks/container ended; native0/deps0/caps unchanged, LICENSE
owner modification untouched/unstaged. TASK-013 updated unverified draft checkpoint
6c9be08 is separate and outside works/; no native run occurred during correction.
