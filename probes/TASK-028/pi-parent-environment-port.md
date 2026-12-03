# Pi Darwin same-parent environment retrieval

Manager-approved minimum TASK-028 correction after sourcecounterexample03f0ecf5
and independent consultationd609fd1c. Replaces only Pi native.snapshot environment
retrieval on Darwin. No local Native client/SDK invocation, hosted Intel cause
verdict or actual Pi compatibility acceptance. Earlier actual failure46973348681
and its last-known/last-matching qualifications remain unchanged.

## Implementation and preserved behavior

`native._darwin_environment(pid)` reads the SAME exact parent using readonly
CTL_KERN1/KERN_PROCARGS2=49 via stdlib ctypes, the existing OS API behind psutil.
Buffer capacity comes from positive kernel SC_ARG_MAX; returned length must fit
that buffer. No hardcoded new public size constraint, retry or alternate source.
Errors propagate into existing helper refusal handling without raw data output.

`_procargs_environment` parses original native int argc, skips executable prefix/
leading padding, consumes original argc fields, then skips remaining zero padding
left when libuv shortens argv to a process title. It reads NUL-terminated name=
value entries, splitting at the first equals; fsdecode and last-value mapping
semantics are preserved. Missing terminators, invalid argc, malformed entries,
empty/restricted data or syscall failures refuse. No HOME/current helper/SDK/user
environment fallback or guessed profile is used. Source/API facts and ordinary
counterexample are in [source note](pi-parent-environment-source.md).

Linux keeps the exact parent.environ() call. Snapshot still selects only HOME,
PI_CODING_AGENT_DIR, GIT_HARNESS_DIR, GIT_HARNESS_FILE,
GIT_HARNESS_HISTORY_MAX_SIZE and original registration key. Defaults are resolved
by unchanged existing code; missing/invalid HOME still rejects. PID/birth/UID/
executable/argv/cwd fields, exact profile checks, Node/entry/165-module/resource
hashes and final complete snapshot equality remain unchanged. All other product,
fixtures, runners, workflow, history/ownership and budgets are unchanged. No new
public interface/dependency/framework or credential/process-memory/census read.

## Verification

Run from works/:

```sh
uv run --locked pytest --no-cov -q tests/unit/test_pi_native.py
uv run --locked pytest --no-cov -q tests/unit/test_pi* tests/unit/test_provisioning.py tests/unit/test_ci_release.py tests/unit/test_native_isolation.py tests/unit/test_codex_api.py::test_kernel_peer_identity_is_the_actual_python_server_child
uv run --locked python ../probes/TASK-028/check_pi_parent_environment_port.py
uv run --locked python ../probes/TASK-028/check_pi_parent_environment_scope.py
uv run --locked ruff check src/git_harness/harnesses/pi/native.py tests/unit/test_pi_native.py
uv run --locked ruff format --check src/git_harness/harnesses/pi/native.py tests/unit/test_pi_native.py
```

- [Focused log](pi-parent-environment-focused.log):133PASS4.98s.35 additional
  controls cover titled/untitled padding, exactsixkeys, equals/fsdecode/duplicate
  values, malformed/empty/restricted/truncated buffer, unknown kernel capacity,
  invalid returned size, exact PID/MIB/one readonly syscall, permission failure
  without helper HOME fallback, missing/empty/relative/NUL HOME rejection,
  six-key projection and unrelated environment omission, profile mutation before
  final resnapshot refusal, exact existing one-call Linux behavior.
- [Suite](pi-parent-environment-suite.log):637PASS9.43s.
- [Actual product snapshot observation](pi-parent-environment-port-observation.json):
  ordinary local Node26.12.1/DarwinARM/psutil7.2.2, no Pi/client. Immutable baseline
  snapshot compiled from03f succeeds untitled but loses sixkeys with titlepi;
  corrected actual snapshot recovers exact synthetic sixkeys BOTH cases. All
  other snapshot fields identical to baseline; repeated corrected snapshot equal.
  Both ordinary processes exit0. This is not hosted Intel Node22 cause proof or
  SDK/native acceptance. Authored reproducer `check_pi_parent_environment_port.py`.
- [Scope controls](pi-parent-environment-scope-controls.json): removing the two
  private read/parser functions and ctypes/sys imports, and restoring the one
  environment assignment, restores ENTIRE native.py execution AST to03f. Every
  other product/fixture/runner/workflow file unchanged. Same sixkeys/defaults/
  checks/full resnapshot preserved. Reproducer `check_pi_parent_environment_scope.py`.
- [Lint](pi-parent-environment-lint.log):checkPASS/format2PASS.
- [Private build](pi-parent-environment-build.json):fresh private0700 uvbuild
  output, wheel/sdist native.py bytes both equal source; archives/log0600. Shared
  old dist artifacts unchanged; no full distribution-suite claim by executor.

The first existing98 native-unit checks passed. Initial new tests gave125PASS/
8FAIL because invalid-HOME assertions expected ValueError instead of existing
HistoryConflict; assertions corrected, no product guard correction needed.
[Safe failure metadata](pi-parent-environment-initial-failure.json), raw0600 outside
Git. Final133/637 results supersede those source-test failures only. Earlier
Native failures and source returns remain preserved; no retroactive PASS.

Original reviewer coherent exactsource assessment precedes any manager-selected
actual Pi validation. No new run/retry/push/dispatch here. TASK028WORK/
PiCodexClaude+allfivecyclepending/TASK016held/Agy902OC11878 retained/LICENSE preserved.
