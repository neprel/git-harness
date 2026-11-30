# Exact offline inspection preparation

Source e6340d1; inspection-manifest.json SHA-256:
`3e8961f17796b0490c86293528b589cdce293c2d750aa0db7a36d0c24ee7f3b7`.
See inspection-preflight.md for exact commands, conditions and limits.

PREPARATION ONLY: Native0, zero model replies, no accounts, native binary never
copied into the preparation containers. No runtime/product/registration change.

Verification from works/:

```sh
uv run --locked pytest ../probes/TASK-026/test_inspect_cli.py --no-cov -o addopts='' -q
uv run --locked ruff check ../probes/TASK-026/inspect_cli.py ../probes/TASK-026/test_inspect_cli.py
uv run --locked ruff format --check ../probes/TASK-026/inspect_cli.py ../probes/TASK-026/test_inspect_cli.py
```

Final:9 fake-boundary checks pass on macOS3.13 (0.03s) and existing private
Linux ARM64 image91ef (0.05s); Ruff/format and git diff --check pass. Final Linux
input hashes match manifest/current bytes; all preparation containers removed.
preparation-linux.json records the exact source hashes, commands, output and
removal. Initial8-check preparation and the9-check source before moving the
birth lookup inside cleanup are separately preserved. Initial lint formatting
findings were corrected before final checks. One Git add was attempted from
works/ with root-relative paths and refused; no file was staged by that command.

Checks exercise import/host refusal before process launch, exact argv/private
stdin and timeout without retry, changed-source binding refusal, conditional
zero-prompt TUI policy, no secret/user-content export, and a single EOF-only
terminal action with forced cleanup retained. All Native subprocess/PTY
boundaries are faked in these checks. They do not establish actual CLI behavior.

Docker image/loader/strace/Python/uv/psutil prerequisite inspection used only
Python/OS tools, without Native lookup or execution. No TLS/tmux dependency is
needed for this non-model metadata inspection. Artifact ELF dependencies and
normal Gemini provider configuration remain source/documentation evidence;
actual startup prerequisites are not claimed verified by running the binary.

Original reviewer exact source preflight and manager finite execution scope are
still required. Do not invoke any Native --help, agentapi or TUI yet. The closed
local provider endpoint returns no responses; a missing command, outside-network
attempt, output bound, timeout, hook absence or forced TUI quit remains an actual
qualified result and cannot authorize a retry or configuration expansion.
