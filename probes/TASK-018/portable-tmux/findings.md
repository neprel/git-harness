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

## Independent component review — reviewer/1, 2026-11-30

PASS source50e2553/evidence6ad3a59; closes the concrete two-node default-tmux
finding recordededba534. Frozen50e2553 works at
/tmp/git-harness-review-TASK-018-portable/works, system-only PATH without tmux
and absolute uv: entire affected unit module83passed in11.69s. This includes
both original failing node IDs and exercises actual Renderer/View logic with
faked external OS boundaries: echo flags before FIFO, display-only forwarding,
separate PTY cursor replies and approved-input refusal. No tmux/client/model run.

Independent ast.dump comparison against50e2553^ confirms both original real-tmux
function ASTs are identical in the new native-marked file. Default collect-only
deselects both; no skipped tests or fallback skip added. Ruff lint/format of both
Python files pass. Diff contains only these tests and testing documentation, so
no product/runtime/package build repetition is needed. Executor full2858pass/
12deselected/zero skips/85.24590% true-branch report inspected; initial hidden-uv
launcher failure remains retained and correctly qualified. Prior actual r7/r8
renderer evidence stands; no new terminal/native observation is claimed.

TASK018 stays assigned/open for its full native/all-route/hosted gates. This
accepts only the authorized isolation component and does not reopen027 behavior
or interrupt026 source investigation. Owner LICENSE/AGENTS unchanged by reviewer.
