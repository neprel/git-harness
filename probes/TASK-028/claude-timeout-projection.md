# Existing TimeoutExpired localization — source submission

Developer/1, TASK-028, 2026-12-03. Manager authorized this narrow test-only
change after failed actual47163327396 (review f29c2f05). Baseline e475fd3c.
This is source verification, not Native acceptance or permission for a new run.

Ordinary `controller.main` and separate `import_controller.main` already catch
and retain the original exception before cleanup. Each now calls the same optional
`failure_projection.observe_timeout` in its own suppressed block, before the
existing optional metadata projection. No replacement exception, changed result,
cleanup order, operation, input, query, wait, deadline or timeout budget.

On Darwin, an already-caught subprocess.TimeoutExpired supplies five nullable
bounded scalar facts. Unknown shapes stay unknown. The original command and
exception are not mutated. Command must be an exact list of at most128 exact
strings; no stringification or raw argv/output/path transport.

| Field | Closed meaning |
|---|---|
| timeout_command_kind | 1 tmux with existing socket-option shape; 2 exact current isolated Python/Core prefix |
| timeout_operation, kind1 | 1 display-message, 2 capture-pane, 3 send-keys, 4 load-buffer, 5 paste-buffer, 6 new-session, 7 kill-server, 8 list-clients, 9 set-option, 10 detach-client, 11 set-window-option |
| timeout_operation, kind2 | 1 config, 2 prime, 3 check, 4 message, 5 sync, 6 stop, 7 watcher, 8 timer |
| timeout_limit_ms | ceil(existing positive timeout seconds *1000), only finite exact int/float <=1000 seconds; output1..1000000 |
| timeout_caller_file | 1 controller.py, 2 import_controller.py, 3 channel_controller.py |
| timeout_caller_line | nearest selected fixture frame line1..1000000 |

The existing traceback is traversed directly, at most64 frames, without source
lookup/linecache, filesystem reads, new stack acquisition or process queries.
If traversal is truncated, caller fields remain unknown. A fixed basename is a
diagnostic classifier, not identity/authority. No new Channels hook was added.

The existing failure report carries scalar observations, and the existing stdout
allowlist now transports these five fields. Its numeric schema is18 (previous13),
boolean schema34 unchanged; original three cases/four frames/16KiB limits remain.
No new diagnostic family/artifact, log dump or public product interface. Future
collector must derive this18/34 schema from the exact executed revision. All past
actual collectors remain finalized and must not be rerun or reinterpreted.

Verification from works/:

- `uv run --locked pytest -o addopts= -q tests/unit/test_claude_timeout_projection.py tests/unit/test_claude_targeted_failure.py tests/unit/test_claude_failure_stdout.py`:133 PASS,7.86s.
- `uv run --locked pytest`:4429 PASS,18 Native deselected,61 warnings,123.23s,90.70% coverage. No Native invoked.
- Ruff check and format-check of all five changed/new Python files PASS.
- `uv run --locked python ../probes/TASK-028/check_claude_timeout_source.py`: [whole-source reversibility and direct call counts](claude-timeout-source.json) PASS. Reverse only the new imports/helper/two optional calls/five allowlist entries: all four original ASTs match baseline. Ordinary direct subprocess.run4->4, separate import0->0; imported fixture continues using unchanged inherited operations. Runtime, workflow, support and other fixtures byte-identical.

The53 new parameterized unit cases cover closed command operations, invalid argv
without conversion, timeout type/range, caller classification/truncation,
nonselected platform/error, zero process/file queries, actual BOTH main paths
and success, original exception/cause/private child report/cleanup, optional
observer failure preserving metadata projection, public privacy and invalid
stdout fields. Existing runner tests retain actual failure branch, broken stdout,
exception/cause/cleanup and original exit behavior. Initial new-test unused/import
lint findings were fixed; the source counter's initial import filter was scoped
to the projection module before recording its successful result.

The last actual remains three FAIL. Its command/timeout cannot be recovered from
the retained raw log or sole artifact; private child files were temporary. This
change localizes a future failure without claiming its cause. No actual rerun,
dispatch, push, Native command, new helper, dependency, profile or parser change.

Channels remains unverified at publication. Static pinned JS process.title
assignment alone does not demonstrate the Node/Pi parent-environment padding
problem in Bun; [official Bun process documentation](https://bun.sh/reference/node/process)
describes POSIX title setting as no-op, and the last actual ordinary/import safe
view already read Native HOME successfully. Neither proves the Channels parent
environment. Its capture/opt-in/wire-ready/publication catches conceal the precise
refusal in the retained evidence. No environment-parser/authority fix is justified
by current facts. Runtime optional-token source acceptance61eb/a18 and the owner
accepted clock/PID-reuse limitation remain unchanged. TASK-028 WORK, TASK-016 held,
shared cycle gated on actual Claude acceptance; original reviewer/1 next.
