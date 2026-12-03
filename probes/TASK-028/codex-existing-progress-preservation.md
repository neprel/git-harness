# TASK-028 existing Codex progress preservation

Manager selected the [minimum plan](codex-existing-progress-proposal.md) after
three actual outer-runner timeouts with unknown inner phase. This is test-only
source and ordinary-process evidence. No new Native run, exact hosted cause,
Native cleanup, compatibility, completed case or PASS is established here.

## Source change

On Darwin only, `checkpoint` writes a tiny incomplete code-point record into
**existing** `controller.json` or `report.json` before existing helper regions.
The normal final writes and in-memory reports are unchanged and replace these
records. The optional writer suppresses its own errors; it adds no Native read,
query, input, process, timer, polling, deadline, budget or output file family.
Linux does not write checkpoints.

| Scope | Closed code points |
| --- | --- |
| Capsule | setup, provider_start, configuration, controller_wait, oracles, provider_teardown, final_exports, proxy_teardown |
| Controller | setup, view_new_a, view_new_b, view_resume_a, view_import_c, cli, wait, message, timer_start, normal_close, import_write, history_read, uncertain_send, before_cleanup_export, cleanup, after_cleanup_export |

The provider context's exact original body is enclosed in a `try/finally` solely
to record `provider_teardown` **before** its existing exit, including an exception
path. No exception is caught by this wrapper. Controller helpers otherwise gain
only an entry checkpoint; all original calls and guards keep their order.
Nested helpers can replace a prior checkpoint: e.g. message/timer_start reaches
cli. A code point means only that source execution reached it. It does not prove
completion of the following operation, its Native phase, registration, consent,
delivery, liveness, history or cleanup. A stale/missing file proves no absence.

The outer Darwin runner catches the same existing infrastructure exceptions
inside its private directory lifetime, preserves only optional closed facts,
and uses bare `raise` for the original exception. Recovery errors are suppressed;
the existing outer typed error report receives `progress.incomplete=true` only
if some recognized facts exist. Normal return, non-Codex suites/clients and Linux
keep their original output/report behavior. No case counts are invented.
Existing temporary-directory cleanup semantics are unchanged.

## Read and export bounds

Recovery looks only beneath the runner-owned TMPDIR at the fixed
`native-tests-*/test_owned_core_composition*/codex-evidence` case path. Resolved
case aliases are deduplicated; more than 11 resolved outputs makes recovery
unavailable. It reads only controller.json, report.json and provider-state.json,
checks containment in that TMPDIR and accepts regular files no larger than
16 KiB using nonblocking open, fstat and a bounded read. FIFOs, directories,
missing/malformed/oversized files and read/close errors remain unknown.

Only an allowlisted scope stage and literal incomplete=true are exported from
checkpoints. Full final reports are not relabeled as incomplete code points.
Already-written recognized request arrays contribute **lengths only**, with
MAIN<=6, title<=6, total including unknown<=12. Missing data is not zero. A
zero unknown count does not replace provider.assert_clean or any existing oracle.
No raw request/member values, frames, logs, rollout/history, Native roots, process
IDs, tokens, session IDs, paths or stdout/stderr are exported. Optional recovery
of existing confinement stdout was not needed and is not implemented.

## Ordinary verification and reproduction

Run from `works/` with the locked environment:

```
uv run --locked python ../probes/TASK-028/check_codex_progress_preservation.py
uv run --locked python ../probes/TASK-028/check_codex_progress_source.py
uv run --locked pytest -q -o addopts= tests/unit/test_codex_progress.py tests/unit/test_ci_release.py tests/unit/test_codex_native_gate.py tests/unit/test_opencode_cold.py
```

The ordinary blocked-child counter uses the actual sandbox, private workspace,
Processes.capture and runner error path. Only the child is replaced by ordinary
Python; no Native client is executed. The child writes the existing provider
state and closed checkpoints, verifies confinement, then blocks. A spawn barrier
ensures those files exist before the ordinary 0.1-second timeout (the source's
unchanged Native timeout argument remains 1134). Files are gone after cleanup,
but the report retains only the closed stage/counts; all known ordinary children
are reaped. Two after-control JSONs are byte-identical. The reviewed
[before control](existing-progress-cleanup-observation.json) has the same existing
files recoverable before cleanup but no preserved progress afterward. Its source
can be run against frozen own baseline `1d48a0d1`; no upstream Native source or
binary is loaded or executed by either control.

Meaningful unit controls cover checkpoint-before-operation versus the next
checkpoint, unchanged final-report replacement, actual provider-exit checkpoint
on success/error with original exception identity, Linux no-write, optional
writer/reader/close errors, absent/malformed/oversized/FIFO/directory/escaped
files, unknown stages/types, counts/case bounds, alias dedup and private-value
filtering. Actual runner controls verify recovery occurs with files alive and
the exact original timeout/cause active, original error/report retention after a
recovery error, absence of case counts and no recovery on normal return.

The source script reverses only optional imports/checkpoints, the capsule
checkpoint-only finally wrapper and runner recovery operations. The **whole**
controller, capsule and runner execution AST then equals baseline `1d48a0d1`.
Runtime, workflows, selected node, timing, provider, isolation, capture,
exporter/protocol and all original oracles are unchanged. The existing AST-only
all-method HTTP guard test receives the new optional checkpoint symbol in its
extracted namespace; its real GET and zero-HTTP rejection assertions stay intact.

Initial full check retained two failures: the extracted namespace lacked that
symbol (corrected), and an unchanged OpenCode ordinary fake CLI exceeded its
existing three-second budget during concurrent suites. No timeout or OpenCode
code was changed. The targeted final check passed all 231 tests. Initial Ruff
and source-reversal control failures during constructing the checkpoint-only
wrapper were corrected; neither was a Native execution. Final full and other
verification results are in `codex-progress-verification.json`.

Original reviewer source acceptance and manager's concrete execution scope are
required before another actual Codex run. All three prior Codex unknown timeouts
and both prior Claude three-failure actuals remain recorded; TASK-028 stays WORK,
TASK-016 held. Claude's independently accepted source and its separately running
manager-selected exact `2ee6a7fe` actual exclude this progress implementation.
