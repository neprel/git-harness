# TASK-028 bounded Mac process capture and failure evidence — developer/1

Manager authorized this infrastructure correction after the independently
reproduced [stdio counterexample](macos-stdio-investigation.md), consultation
34b05221 and actual failure0807067e. It is not a historical Codex cause verdict.
No new native attempt, larger timing budget or product guard change is included.

Both existing Mac boundaries now use private file-backed capture: the audited
controller and the outer confined pytest process. The existing Processes helper
starts the same root, waits once with the same timeout, and performs the original
bounded group cleanup. TemporaryFile descriptors are private0600 in the selected
work directory. Existing spawn defaults remain PIPE for every old caller;
Linux's capture path and its syscall/network audits remain unchanged.

Collection snapshots each file's current fstat size and uses bounded pread at
offset0. It does not wait for inherited-pipe EOF, read future descendant output
until EOF, move a writer's shared file offset or introduce an output quota.
Root return codes and raw byte output are preserved. A root wait exception keeps
its exact object/cause/timeout, with available partial stdout/stderr; optional
cleanup, read or spool-close errors cannot replace it. Cleanup failure after an
otherwise successful root still fails. Owner interrupts are not successful runs.

This is root capture, not an actor cleanup receipt. Every case's original
known-native/PID-birth/lease/history/normal-exit/no-forced-cleanup assertion stays
mandatory. The ordinary control's detached holder intentionally remains alive
through root capture and is separately released by the test with positive kernel
exit0; that fact is never called a native lifecycle PASS.

The existing Mac --report destination now retains a content-free infrastructure
error when the generic handler returns4: known client/suite/OS, error type,
entrypoint scope and selected timeout if applicable. It writes no case counts,
Native phase, SDK execution, confinement success or raw exception/output. Error
exit and legacy stderr remain; report-write failure cannot replace the original
runner error. Normal pytest summaries remain unchanged. Linux error handling
retains its prior behavior.

## Verification

From `works/`, ordinary Python only:

```sh
uv run --locked pytest --no-cov -q tests/unit/test_process_file_capture.py tests/unit/test_ci_release.py tests/unit/test_native_isolation.py
uv run --locked ruff check tests/support/workspace.py tests/support/native_isolation.py scripts/run_native.py tests/unit/test_process_file_capture.py tests/unit/test_ci_release.py tests/unit/test_native_isolation.py
uv run --locked ruff format --check tests/support/workspace.py tests/support/native_isolation.py scripts/run_native.py tests/unit/test_process_file_capture.py tests/unit/test_ci_release.py tests/unit/test_native_isolation.py
uv run --locked pytest -q
```

Full4075 PASS/18 Native deselected/90.67% coverage with branch measurement/
119.79s;61 warnings. Focused191 PASS8.64s; Ruff/format6 and workflow lint PASS.
Controls cover detached stdio, real exact
stdout/stderr bytes and nonzero status, exact timeout/partial bytes/root reaping,
private descriptor mode, original exception identity/cause over optional cleanup/
read/close errors, failed cleanup refusing success, fixed-size reads with later
writer bytes and unchanged writer offset, both OS selected deadlines/one expiry/
one cleanup, typed unknown-count error reports and report-write failure privacy.

[Before](macos-descendant-stdio-before.json) / [after](macos-descendant-stdio-after.json)
control: root0 before/after cleanup, separate holder alive. Before, communicate0.2
becomes cleanup Timeout3 after1+3; after, the exact root result/output returns
without waiting for that holder. Its later controlled kernel exit0 is independent.
The after result repeats byte-identically. Network policy is stubbed only in
this network-free synthetic control, never in the native runner.
The initial focused run had56 legacy mock/expectation failures after changing
the Mac capture call and error-report behavior; mocks now model the selected
capture interface and explicitly verify unknown-count errors. These were not
native results. All final controls above pass.

[AST/source controls](macos-file-capture-controls.json) restore the complete
runner/isolation modules after removing only Mac capture/error branches, and the
whole Workspace module after removing capture and restoring identical default
stdout/stderr forwarding. Existing group cleanup is unchanged. All timing helpers,
workflows, Codex controller/capsule and product modules are unchanged by this
component. Separate Claude runtime/foreground source acceptance69c25d9c/890084ac
and its incomplete two-capsule OS preparation are not this Codex correction.

Original source review precedes any manager-selected hosted run. Preserve the
first outer-timeout failure and lack of stage evidence. TASK-028 WORK;
Codex/Claude/shared cycle pending, TASK-016 held. Pi2567ca8d/Agy90245489/
OC11878ce1 acceptance remains qualified and unchanged. No local native client,
extra session, run/retry, push, dispatch, archive or release.
