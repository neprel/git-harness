# TASK-029 documentation verification

Developer/1, 2026-12-07. Documentation only; no native client invocation, paid
inference, user configuration/session changes, publication or new agent/thread.

## Source audit

Compared `works/docs/cli.md` with `cli.py`, all ten command modules, `options.py`,
`defaults.py`, `validation.py`, `errors.py`, target/check/registration services in
`session.py`, `delivery.py`, launch preparation/execution in `launch.py`,
`SyncResult.public()` and synchronization/status in `history.py`, worker
selection/start/stop/session services in `processes.py`, timer settings/runtime,
and the five adapters' `configure_options()`. Requirements: current SPEC/TASK,
FEATURE-001 through FEATURE-006 and FEATURE-011; accepted pins/platforms from
current SPEC and TASK-028 support/evidence links. No material code/spec conflict
requiring a behavior change was found.

Related guides had obsolete foundation-only/no-native and macOS exclusions;
corrected them to current configured Linux ARM64/macOS Intel support, preserving
historical Linux-specific evidence and remaining mode/loss/ownership limits.
README installation now reflects published 1.0.0; both READMEs link the reference.
No runtime, requirements, dependencies or workflows changed.

## Isolated checks

From `works/`, `uv run --locked python` with the actual `build_parser()`:

- Enumerated every public action/flag per command (excluding argparse SUPPRESS),
  compared each spelling/alias with its reference section plus shared sections.
  All ten commands covered: [inventory](parser-audit.json).
- Parsed all 24 shell example lines with `shlex` and the real parser, handling
  piped stdin as the receiving command. The syntax placeholder COMMAND was
  instantiated as check. This validates syntax, not native execution.
- Executed `main()` for no-command/help/version/prime and all ten command helps
  (14 calls) with empty temporary HOME/cwd, empty PATH and cleared environment.
  All returned 0 with stdout, no stderr failures, zero files created. No config,
  init, check, run, delivery, history mutation or worker example was executed
  against a real native session. Existing synthetic tests validate those results.
- Checked relative Markdown destinations/heading anchors across both READMEs and
  all guides; 66 links valid. External website URLs were not fetched.
- `git diff --check` passed. Root LICENSE SHA256 remains
  `fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341`;
  owner AGENTS.md/LICENSE edits and unrelated untracked artifacts were preserved.

The one-off audit program lived outside the repository; no new test framework or
implementation-mirroring product tests were added. Its first attempt treated the
literal COMMAND syntax placeholder as an actual command and failed before the
example audit completed; substituting check fixed that verifier assumption.

## Existing tests

Final command from `works/`:

```sh
uv run --locked pytest --no-cov -q \
  tests/unit/test_cli.py \
  tests/integration/test_message.py \
  tests/integration/test_registration.py \
  tests/integration/test_config_command.py \
  tests/integration/test_sync_command.py \
  tests/integration/test_run_command.py \
  tests/unit/test_watcher_options.py \
  tests/unit/test_timer_command.py \
  tests/unit/test_workers.py \
  tests/unit/test_worker_gc.py \
  tests/integration/test_worker_lifecycle.py \
  tests/integration/test_worker_shutdown.py \
  tests/unit/test_timers.py \
  tests/unit/test_watcher_command.py \
  tests/unit/test_watcher_runtime.py \
  tests/unit/test_watcher_batches.py \
  tests/unit/test_worker_session.py
```

Result: **471 passed in 31.95s, exit 0**, on macOS/Python 3.13. Tests isolate HOME,
configuration, cwd, PATH, executables and native endpoints; no native clients run.
Coverage was intentionally disabled for this focused documentation verification;
this is not a full-suite/coverage/native compatibility claim.

Earlier subset (same first twelve files, default coverage settings):
**377 passed in 26.76s**, but overall **exit 1** because subset coverage 28.61%
was below the whole-suite 85% threshold. No test case failed. That failed command
is retained here, not represented as a passing full gate.

Task acceptance remains the original reviewer's responsibility.
