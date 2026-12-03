# TASK-028 Claude private socket and existing failure data correction

Ready for original source review. Manager approved the fixture-only socket
relocation and the minimum existing-fact reporting changes below. No actual
Claude result, new Native run or budget/guard change is claimed.

## Concrete private tmux prerequisite

The retained47090560702 raw log supplies actual pytest tmp_path values. Reviewed
fixture composition derives an ordinary socket of113 bytes and an imported
socket of123 bytes (correcting the earlier122 estimate). Apple XNU's immutable
[sockaddr_un definition](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/bsd/sys/un.h)
has sun_path104. The ordinary probe confirms both derived lengths are refused
by AF_UNIX and the actual Scenario.tmux method as too long. No exact hosted
tmux stderr was retained, so this establishes a fixture defect, not an assertion
that it explains every hosted failure or the imported failure's unknown stage.

Under the unchanged sandbox and private HOME, a short private tmux server starts,
answers its namespace query and runs only an ordinary Python pane. That pane
exits0 normally and the private server is stopped. Child loopback succeeds;
external IPv4/IPv6/DNS are denied. No Native client or tmux key input is used.

The only ordinary controller behavior change is the socket parent on Darwin:
use existing canonical PRIVATE target.launch_directory, retaining the same
phase filename, UID, isolated server, workdir, commands and owner/receipt guards.
Linux retains its prior evidence-directory socket. No new directory namespace
or product path/default changes. The imported scenario inherits this same
fixture method. A real deep-evidence-root probe executes Scenario.launch with
the Core command intercepted and replaced by the ordinary Python control;
all remaining tmux operations execute, with the same normal0/closed-server
checks. Unknown/unintercepted Core commands are refused by the probe.

## Existing failure evidence only

The imported capsule previously asserted nonzero exit before loading the child
JSON and never called record_failure. It now attaches an existing valid report
before that same assertion and uses the existing recorder with claude-imported.
A missing/malformed/non-object diagnostic on nonzero exit cannot mask the
original nonzero AssertionError or produce success; exit0 still requires valid
evidence and every original history/cleanup criterion. Parent and imported
controller exception handlers record type, basename and source line from the
exception they already caught. Exception/result semantics remain unchanged.

The global report now deduplicates only its existing failure-file glob by
resolved path, using the same pattern already applied to observation files.
The11-file/16KiB limits, test counts and public privacy filters remain unchanged.
Pytest current aliases no longer become duplicate facts or additional cases.

Channels already saves a final frame. Thirteen CLOSED booleans from that frame
and the existing completed-step set now report known menu visibility and
controller step completion. These are diagnostic controller observations,
not Native consent receipts. Unknown menus yield no inferred state. The helper
does not read the TUI, invoke a probe, send a key or upload raw frame content.
No input/registration/End/history/cleanup predicate or deadline changes.

## Verification and reproduction

From works/:

```sh
uv run --locked pytest -q
uv run --locked pytest --no-cov -q tests/unit/test_claude_native_gate.py tests/unit/test_claude_failure_evidence.py tests/unit/test_claude_channel_native_proof.py tests/unit/test_claude_channel_native_suite.py tests/unit/test_ci_release.py
uv run --locked python ../probes/TASK-028/check_claude_tmux_paths.py --launch
uv run --locked python ../probes/TASK-028/check_claude_correction_source.py
uv run --locked python scripts/lint_workflows.py
uv run --locked python scripts/check_native_acceptance.py
```

4138 PASS/18 Native deselected/61warnings/90.67% with branch measurement/
117.92s. Focused324 PASS9.49s, including six platform/phase/deep-root cases,
optional report/error/privacy tests and existing input/consent/history guards.
Ruff/format10 PASS; workflow lint/map PASS. Short-socket-only checkpoint had
4123 PASS117.27s and16 focused PASS0.57s. Ordinary basic/deep-launch probe pairs
are byte-identical, with no owner-host/configuration changes. Initial probe
long-string lint and file-edit cwd errors were corrected without a Native run.

Whole-module AST reversals prove the exact described socket/data-only changes
to ordinary/import/Channels controllers, imported capsule and global runner.
Runtime package, workflow, support, all timing helpers and node selection stay
exact reviewed f461f30f. Product111-file distribution bytes are unchanged;
previous independent package checks remain applicable without another build.

[Source controls](claude-correction-source-controls.json),
[verification](claude-correction-verification.json),
[ordinary namespace proof](claude-tmux-basic-observation.json),
[deep actual-launch proof](claude-tmux-launch-observation.json),
[upstream metadata only](darwin-unix-path-source-facts.json).
Codex47094199771 runs exactf461 and excludes this work. Prior Claude3FAIL and
both Codex unknown failures remain retained; TASK-028 WORK/TASK-016 held.
Original review is required before any manager-selected actual Claude replay.
