# TASK-018 portable tmux isolation correction

Executor developer/1; source `50e25534a3a0b3b19b028302000cc3126ee3a00a`. Interim component only; TASK-018 remains
assigned/open. No product runtime, dependency, workflow, build or native replay.

The two default renderer tests now fake OS/renderer boundaries. They verify
ECHO/ECHONL removal only on the output renderer TTY before FIFO input, preserve
other flags, and verify separate native PTY input/DSR routing and unsafe-input
refusal. No terminal renderer implementation is simulated or claimed verified.
The original two real-tmux function ASTs are unchanged in
works/tests/native/test_claude_channel_renderer.py, using the existing native
opt-in marker. Default collection excludes them; no required skip is added.
The portable fixture restores only existing openssl lookup, not tmux.
Testing documentation identifies the boundary and explicit real observations.
Accepted TASK-027 source/native evidence remains unchanged.

Validation from works/:

- Original reviewer PATH-only exact two unit node IDs: 2 passed, 0.10s.
- Focused Channels support module with PATH excluding tmux: 83 passed, 12.72s.
- Full default portable suite with uv on PATH and tmux absent: 2858 passed,
  12 deselected, zero skips; 95.20s. Four existing Python forkpty deprecation
  warnings remain. See portable.log and report.json.
- True branches: 3848/4514,
  85.24590163934427%; existing report_ci.py gate passed. Combined 90.64%.
- Ruff check/format for both touched Python modules, git diff --check and
  existing report_ci.py --requirements passed. No wheel/build repetition:
  runtime/package unchanged.
- Source AST comparison verifies both original real-tmux functions preserved.
  They were not executed; this is not a new native/rendering claim.

Reproduction (run from works/; choose the existing absolute uv path):

```sh
PATH=/Users/neprel/.local/bin:/usr/bin:/bin:/usr/sbin:/sbin command -v tmux
PATH=/Users/neprel/.local/bin:/usr/bin:/bin:/usr/sbin:/sbin /Users/neprel/.local/bin/uv run --locked pytest --junitxml=/tmp/portable.xml --cov-report=json:/tmp/portable-coverage.json
```

First command returned no path; uv remains available. The initial full cohort
used system-only PATH, which also hid uv from test_worker_gc's intentional
actual uv launcher check: 1 failed, 2857 passed. initial-no-uv.log preserves
that failure. Corrected only the test invocation PATH, then repeated the full
suite successfully; no code relaxation or retry of a native client.

Root owner AGENTS.md and LICENSE were not changed or staged. Return this
component to original reviewer/1; no complete TASK-018 acceptance is claimed.
