# Observed prompt and complete-trace preparation

Source snapshot48df911.

PREPARATION ONLY. No Native execution or binary copy, product changes, dependencies,
source archaeology or broad test replay. Original right-result remains FAILED /
INCOMPLETE AUDIT; its raw six files and ledger are unchanged.

[Preflight](prompt-preflight.md) defines the exact minimum change: observed literal
`> ` with trimmed capture plus physical cursor and exact one-paste readback before
separate Enter. Existing source-supported Right/onboarding, normal model/header,
parent ownership, request/context/history and cleanup guards remain in force.
The tracing parent alone has a finite16MiB file limit. The unchanged controller
and Native descendants lower to2MiB before client/renderer work. No common audit
source, syscall/address parser, payload suppression or isolation is changed.

A retained-prefix parser success cannot establish complete audit. Qualification
also requires expected tracer status0or1, a completed fresh controller JSON object,
nonempty trace below16MiB and a newline record boundary. Cap hit, abnormal status,
partial record or missing report stays incomplete/exit1; raw trace is preserved.
Functional controller failure1 remains failure even with a complete address audit.

## Focused verification

From works/:

```
uv run --locked pytest ../probes/TASK-026/test_prompt_preparation.py --no-cov -o addopts='' -q
uv run --locked ruff check ../probes/TASK-026/prompt_probe.py ../probes/TASK-026/test_prompt_preparation.py
uv run --locked ruff format --check ../probes/TASK-026/prompt_probe.py ../probes/TASK-026/test_prompt_preparation.py
```

Final macOS3.13:14PASS/0.05s; Ruff lint/formatPASS. Private Linux ARM3.12:
14PASS/0.12s,140 exact input hashes verified, Native absent, actual current
View/Renderer classes importPASS. Only OS prerequisite `file -b` Python is allowed
in that import check. Full commands/stdout/stderr/isolation/removal are retained
in [preparation evidence](prompt-preparation-linux.json). Container ba7c08fc0ddd
removed; absence verified. No client copied or run. No unrelated11/108/full cohort.

Checks cover actual trimmed input/cursor, wrong glyph/partial/multiple/unsafe/mode
refusal; real submit_step one bracketed paste, exact readback and separate Enter;
existing parser accepting a mid-sendmsg AF_UNIX prefix while completion rejects
it; signals/cap/record end/report absence; unchanged external IPv4 rejection;
real capsule with fake tracer records16MiB and correct statuses; real unchanged
controller's first resource call remains2MiB, intercepted before Native work.
Initial test fixture failures (missing tests import path; croniter import invoking
OS file prerequisite under blanket fake-Popen guard) were corrected in test setup.
No actual client ran. Initial lint import-order/unused import findings corrected.

Manifest prompt-manifest.json SHA256
`889c82de8630754fd92c594707686c74b8a2f76709b4db99adaecc79f016e410`
binds140inputs, retaining all137 prior right-manifest bindings unchanged. All60raw
files in prior nine hash ledgers remain identical, plus original failed setup
driver retained. Root owner LICENSE/AGENTS edits remain unchanged and unstaged.
No model/context/adapter support claim. Original exact review, then a new manager
ONE finite execution scope, is required before any Native run.
