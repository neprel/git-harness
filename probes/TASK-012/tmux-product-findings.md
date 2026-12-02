# Generic tmux framing correction: component review submission

Runtime sourcea8a749f; final composed test source812989e. Manager authorized the
generic correction under FEATURE-003 R3 after sourcechoiceab72426 and bounded
explicit receiver evidence99ea9d3. TASK-012 tracks this linked TASK-004 defect;
accepted TASK-004 history is not rewritten. Whole TASK-012 remains incomplete.

## Change and requirement trace

Shared tmux.py now loads explicit ESC[200~ + original allowed text + ESC[201~ in
ONE named buffer and pastes with raw -r WITHOUT-p. Remove the nonexistent
bracket_paste_flag from the generic metadata query; no empty value is treated as
safe. No harness-name branch, new interface, daemon, parser or dependency.

Preserve all actual safety contracts: adapter availability/idle/safe_terminal,
owner/foreground/TTY/ancestry/pane/socket checks before load and paste, original
expected_input after paste, separate Enter only on exact input proof, control/ESC
rejection, uncertainty after possible paste, no retry and named-buffer cleanup.
No built-in capability is expanded. The receiving adapter still needs its own
verified native association/prompt/protocol proof. Fixed receiver feasibility is
not native common-path delivery acceptance.

Documentation describes raw framing and its receiver prerequisite. Focused
regressions inspect exact UTF8/LF framing, require the adapter to verify original
unframed text, and refuse Enter on unrelated post-paste input. Existing approval,
stale/foreign pane, foreground, malformed proof and timeout/refusal cases remain.

## Verification and initial failures

Initial focused command named a nonexistent test_delivery.py, ran no tests;
focused log retained. Ruff found a new long line, formatted before the successful
checks. Initial full Mac and offline Linux suites each had14 fixture failures:
the stateful synthetic receiver copied transport delimiters into editable input,
and Codex's read-only fixture still returned the old8-field common pane record.
Logs/failed Linux report preserved. Correct only these fixtures: synthetic receiver
consumes the explicit frame and asserts -r/no-p; common metadata fixture is7fields.
Codex private implementation/capabilities/native evidence are unchanged.
Its separate old visible-only probe still has its own nonexistent field guard;
that source remains fail-closed and is outside this generic correction.

Final24 tmux tests/87 composed tests pass. Full portable Mac Python3.13.0:
2233 pass/6 native deselected, actual branch85.8051%; offline private Linux ARM
Python3.12.12:2233 pass/6 native deselected, actual branch85.9905%. Ruff all source/
tests/scripts and182-file formatting pass; workflow lint, builds and29 clean
installed distribution checks pass. All73 tracked runtime files match current
source, wheel and sdist exactly. `tmux-product-verification.json` records versions,
source/image/archive/artifact SHA and counts. Wheel SHAadc7ae9e3254dee906fc133c7575030eb148370e88d48b49a4883ed68abc0418;
sdist SHA f2ac4cab274ae1f1d8bf786d6098c119c63877f61ee90f046ced309567aaec18.
No native product client, owner client/state, paid inference or extra native
receiver replay used. Both portable containers removed; copy/rm statuses recorded.

Reproduce from works/:
- uv run --locked pytest -q tests/unit/test_tmux.py tests/unit/test_codex_probe.py tests/integration/test_message.py --no-cov
- uv run --locked pytest
- uv run --locked ruff check src tests scripts
- uv run --locked ruff format --check src tests scripts
- uv run --locked python scripts/lint_workflows.py
- uv build
- uv run --locked python scripts/verify_distribution.py
- For offline Linux, adapt tmux-product-linux-corrected-verify.py to a NEW evidence
  destination and exact812989e; it refuses an existing destination and uses no
  mounts/network/native client. Do not rerun without a verification reason.

## Remaining Claude task

`claude-composer-source-plan.md` is manager-approved for narrow private source/
fixtures only. Whole safe_terminal/receipt/lifecycle authority remains unverified;
same-process ABA must not reactivate an old owner. No common lifecycle change,
universal CHANGE-004 requirement or native receiver-only replay is authorized.
Independent review of this generic component takes priority. Preserve owner root
AGENTS.md/LICENSE, all prior failed freezes/runs and TASK-018's open state.
