# TASK-016 staged test intent and Channels timeout location

Exact source `3fc89312b5d6e1f39f6c83bdd40d4b004a95e243`.
[Verification](verification.json): Mac360PASS18.78s/Linux360PASS24.23s, no skips;
[seven whole-source controls](source-controls.json); Ruff/format334/map/depsPASS.
No product runtime, specification, workflow, dependency, provider, input/close
oracle, timeout or existing16KiB failure/report cap changed. Native remains12
cases perOS. Future portable collection4812Mac/4806Linux (eight new parameter
vectors for known fixed timeout values). No full suite/build/Native replay.
Original078 fullCI remains FAIL, independently NOT ACCEPTED36ded0e3.

## Changes and ordinary proof

Three OpenCode tests retain their intent using local staged clocks:

- Successful committed WAL read uses existingDEFAULT15 instead of0.5. Byte-equal
  DB/WAL assertions and real SQLite remain.
- Real exclusive WAL lock: DEFAULT15 covers real ordinary fakeCLI setup, then
  local clock consumes remaining budget at actual metadata entry to0.25. Actual
  SQLite timeout must be positive and at most that smaller remainder; one metadata/
  connection is required, actual connection is closed, error5 and real elapsed
  belowDEFAULT remain asserted. This does not mock SQLite or reset product budget.
- Deadline recheck: real HTTP uses default setup allowance; local clock advances
  past the actual Budget deadline at origin.recheck and requires exactly one
  recheck before refusal. Other cases and dedicated drip/owned-childkill negatives
  remain unchanged. No generic test clock abstraction added.

[Exact old/current function counter](../opencode-staged-budget/mac-final-counter.json)
uses controlled0.6 latency before original fakeCLI/metadata and0.04 before HTTP
health. Old positive/lock functions fail; old deadline negative passes without
recheck. Current same-intent cases pass and hit the actual target boundary.
Six vectors on EACH OS, real ordinary I/O, all threads/children ended. These
prove fixture gaps, not the physical cause of the historical078 unit failure.
Initial manual root used /var alias, so locked profile failed origin validation
before the delay: `mac-original-counter.json` locked result is INVALID as budget
proof. Canonical `.resolve()` and >=0.6 delay/phase controls corrected the counter;
final vectors pass. The invalid initial record is preserved, not retrospectively
claimed as valid. Probe import/format/diagnostic-assert setup errors were fixed.

Channels reuses EXISTING `observe_timeout`, which current Channels handlers did
not invoke. Optional calls now occur in already-caught controller and capsule
exceptions; failure of diagnostics is suppressed and original failures remain.
Existing fields only: commandkind/operation/limit_ms/callerfile/callerline.
Known privateRenderer -u/-N/-S/-f forms map kind1 and original operation codes;
known currentPython channel_controller.py parent maps kind3/operation3. Existing
core remains kind2. Caller4 identifies channel_capsule.py; old1/2/3 stay intact.
Existing stdout enum maxima extend only kind2->3 and caller3->4. No argv/path/
PID/session/output/traceback dump, new observation query/process, schema framework
or larger quota. Existing observer uses caught.cmd/.timeout and bounded already
owned traceback; no new exception generation in the fixture.

[Six actual ordinary roots](mac-final-counter.json) on EACH OS cover current
Renderer and existing Processes.capture parent with normal, nonzero and actual
TimeoutExpired outcomes. Renderer stays2s; counter parent1s is within unchanged
real fixture capsule allowance. Fixed fields distinguish the two scopes; regular
root exit/nonzero never becomes a timeout or positive acceptance. Four actual
Channels handler checks (observer success/failure each) preserve original error,
precleanup save/cleanup and failed result. Closed record_failure+stdout retain
only known fields. All actors reaped. This is diagnostic-only, no demonstrated
Channels Native fix or078 physical command/timeout explanation.

[Retained078 assessment](078-retained-assessment.json) reads SAME cached bytes:
zero timeoutfields/zero raw timeoutcommand markers, artifact contains only closed
reports. Private caught exception.cmd/timeout were discarded from retained
projection; no exact old command/limit can be recovered. No refetch/invented cause.

Linux ran clean source archive offline/UID1000/init/networknone/umask022/capdropALL
in existing ordinary image, acceptedwheel334e offline/no-deps. Both runtime111 and
source7 hashes match. Initial finaldata query forgotHOME and did not execute its
body dueuvcache permission error; all tests/counters/collection had passed.
Repeated ONLY the dataread withHOME, no test replay; both containers removed and
absence verified. Verified expected hashes are retained after successful equality
comparison. Old failedCI packets/finalized collectors and ownerLICENSEfac6 intact.
TASK016WORK; original coherent source review before manager nextpush/CI/Release.

## Reproduce from works/

```sh
uv run --locked pytest --no-cov -q tests/unit/test_opencode_cold.py tests/unit/test_opencode_missing.py tests/unit/test_opencode_api.py tests/unit/test_claude_timeout_projection.py tests/unit/test_claude_channel_native_suite.py tests/unit/test_claude_failure_stdout.py
uv run --locked python ../probes/TASK-016/check_opencode_budget_stages.py
uv run --locked python ../probes/TASK-016/check_channels_timeout_location.py
```

Linux uses identical selection with --no-sync/acceptedwheel and root-only
PYTHONPATH; pass frozen078 cold/missing test files as two explicit paths to the
budget counter when no Git history exists in the clean container.
