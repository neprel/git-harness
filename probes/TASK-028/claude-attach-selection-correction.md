# TASK-028 same-tool attach and existing selection diagnostics

Ready for original source review. Manager approved these narrow fixture changes
after corrected actual47100316762 still reported three failures. No hosted
cause or actual compatibility is established by these source controls.

## Ordinary/import attach portability

attach_client hardcoded /usr/bin/tmux while server/renderer commands resolved
the explicit fixture PATH. That absolute path is absent on the current Darwin
host; PATH provides tmux. The fixture now resolves the SAME PATH tool before
View/fork, preserving the remaining argv, xterm environment, private UID/socket/
pane, target workdir, process-birth tracking and attachment checks. Missing or
empty PATH/tool fails before creating a child. Linux's available /usr/bin/tmux
keeps the original arguments. No fallback/tool installation/product change.

The actual confined ordinary full-attach comparison executes the frozen b4ca
method and corrected method against private tmux/ordinary Python panes. Old
unavailable absolute exec cannot attach; resolved PATH tool attaches through
the actual method. Pane exit0, normal close_attached_client client exit0 and
every known ordinary process inactive are positively checked. No Native client,
tmux key input or owner's server/configuration is used. The probe normalizes a
missing exec to child127 to avoid unwinding copied parent cleanup; it does not
claim to reproduce the exact hosted Renderer318 error/cause. Current retained
hosted command/stderr remain unknown. Probe result is byte-identical on repeats.

## Channels required selection remains unchanged

The last captured shortcuts footer/all six controller steps do not satisfy the
existing selection guard by themselves. selected() still performs the SAME
read_registration, registered_owner, native_session and endpoint calls, with
the same seven predicates/short-circuit order and Native/None return behavior.
Only optional closed observations are added to the existing failure_observation:

| Field | Closed meaning |
| --- | --- |
| selection_error_at_call | 1 registration read;2 owner check;3 native session restore;4 endpoint validation;None outside those calls/unknown |
| selection_reject_predicate | 1 liveness;2 absent owner;3 SID;4 view PID;5 birth;6 runtime prefix;7 tmux field;None if no completed rejecting comparison |
| selection_error_group | 1 OSError;2 ValueError;3 KeyError;4 GitHarnessError;None if not caught |
| selection_missing_file_cause | Direct FileNotFoundError or its immediate cause, without a path;None if no caught exception |
| selection_observed | This existing call returned Native/None, orNone for unavailable/uncaught-error observation; never a consent receipt |

Unexpected exceptions propagate the same object. A predicate exception is not
misattributed to the preceding native_session call. Optional observer errors
are suppressed without changing results/errors. Existing read counts, guards,
input, deadlines, registration/receipt and lifecycle/history oracles stay fixed.
No extra exists/read/probe/clock or raw path/PID/identifier/string export.

## Verification

From works/:

```sh
uv run --locked pytest -q
uv run --locked pytest --no-cov -q tests/unit/test_claude_attach_path.py tests/unit/test_claude_selection_evidence.py tests/unit/test_claude_native_gate.py tests/unit/test_claude_channel_native_proof.py tests/unit/test_claude_channel_native_suite.py
uv run --locked python ../probes/TASK-028/check_claude_attach_tool.py
uv run --locked python ../probes/TASK-028/check_claude_attach_selection_source.py
```

4177 PASS/18 Native deselected/61warnings/90.67% with branch measurement/
128.83s;219 focused PASS8.80s; Ruff/format6/workflow lint/requirement map PASS.
Whole-module reversals verify the described changes only; runtime, workflow,
runner/support, selected nodes, all budgets/quotas remain exact b4ca. Unit
controls cover every predicate/exception group/call site, first rejection,
query order/count, missing cause, unknown state, observer failure and privacy.
The prior4176 check preceded one diagnostic attribution refinement/test; final
results above supersede it. Initial probe lint findings were corrected.

[Source controls](claude-attach-selection-controls.json),
[verification](claude-attach-selection-verification.json),
[ordinary attach proof](claude-attach-tool-observation.json).
All earlier failed actuals and qualified source acceptances remain. Original
review precedes manager-selected actual; TASK-028 WORK/TASK-016 held. Codex
progress work stays a separate existing-report proposal at107412bc.
