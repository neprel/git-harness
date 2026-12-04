# TASK-016: closed Codex state before cleanup

Developer/1 submits the manager-authorized diagnostic-only change against
accepted OpenCode source66ea30d6. Current d7 CI still fails; no physical Codex
cause or timeout fix is claimed, and no Native/new CI was run.

## Change

The three existing Codex controller checkpoints before/around cleanup now receive
the already constructed report. The existing optional writer projects only:
pre-cleanup passed/failed, error type, up to four source basename/line/function
frames, and bounded list counts for views/commands/known native/known workers/
forced cleanup. It writes the same `controller.json`, always with
`incomplete: true`, and puts these facts under `prior`. It never writes a
top-level success `result` from the partial snapshot.

The recovery reader keeps only those validated closed fields. No raw error or
traceback text, paths, PID/birth/owner/token/session identities, transcripts,
messages or Native responses are exported. All information already exists in
the report; there is no additional process/file/Native query, signal, thread,
capture, checkpoint stage, timeout or file path. Projection and writes stay
inside the existing optional exception suppression. Full final controller
report remains written only after the original cleanup and export steps, and
all original controller/capsule success gates remain exact.

## Ordinary evidence

[Verification](verification.json), [six source controls](source-controls.json):

- [Mac258PASS3.19s](mac-focused.log), [Linux257PASS1.25s/one Darwin-kernel
  deselection](linux-focused.log); zero skips. Includes [47 progress-module
  cases](unit-47.log),14 new, with all original unit oracles unchanged.
- Two ordinary Python children execute the actual controller try/except/finally
  AST, replacing its operation and liveness boundary with controlled code. They
  pause at cleanup, once after a passed main operation and once after an original
  AssertionError. The already written incomplete snapshot retains the original
  result/site; after release, controlled cleanup raises and exits nonzero while
  the snapshot remains. This is not a reproduction of the hosted physical cause.
- The unchanged capsule's first success gate rejects each partial snapshot even
  when a zero root return is supplied. Prior passed is not completed cleanup or
  a passing Native case. An actual runner control preserves exit4/1134s timeout
  and the closed prior, without fabricating tests/failures/counts.
- Privacy, malformed input, invalid counts, optional projection failure preserving
  the original exception and reaching caller cleanup, prior recovery and all
  existing bounded-file/platform/runner/provider controls pass.
- Ruff/format334, acceptance map and dependency check pass. The Linux current
  source hashes match the host; init/umask022/networknone/current wheel offline
  environment was used and its owned container is removed/absent.

Whole-controller restoration permits only three report keyword arguments.
Cleanup signals, captured identity checks, waits, exports, final report write,
original success oracles and all other product/runtime/tests/capsule/provider/
file capture/Native pins/workflows/specifications/dependencies remain unchanged.
The helper adds two pure closed projections inside the existing optional writer
and reader. Source controls compare whole helper module and preserve every old
progress test, LIMIT, stage allowlist, nonblocking reader and quotas.

## Source lead and limits

Existing timings remain controller1089s/capsule1097s/runner1134s. The capsule has
8s beyond the controller allowance; the controller ledger already includes a
final25s term and four close allowances, so8s is not proved to be the sole cleanup
budget. Cleanup candidates are the known-native and
known-worker lists plus at most two active Core-child rows. Each still-live
captured identity has declared terminate wait1s, then kill wait1s on timeout;
there is no aggregate deadline in this block. Thus multiple live candidates
could use more than8s of declared waits, but d7 retains neither candidate/live/
wait count nor exact blocked call. Identity observations also have no separate
timeout in this block. This is a source lead, not a proven cause or authorization
to increase a limit. Cleanup behavior is unchanged.

Current d7 only retains capsule controller_wait/controller cleanup/main6/title2/
unknown0. Its original result/error was written only after cleanup, so a blocked
or failed cleanup could hide that original state. This change preserves it before
cleanup without approving a partial result. Historical d7 files and collector
records remain immutable; the new diagnostic cannot fill missing old facts.

## Reproduce

From `works/`:

`uv run --locked pytest tests/unit/test_codex_progress.py tests/unit/test_codex_native_gate.py tests/unit/test_process_file_capture.py tests/unit/test_native_isolation.py tests/unit/test_ci_release.py -o addopts='' -q`

`uv run --locked python ../probes/TASK-016/check_codex_prior_source.py`

The source control needs baseline Git history; a clean archive may use a
read-only Git-history pointer. Collection only:4791 Mac portable/18 Native
deselected; expected Linux4785 after six Darwin-kernel deselections. No full
suite, build or prior Native case was replayed. Product archives remain unchanged
because these test fixtures/helpers are excluded from distributions.

Original coherent source review is required before manager selects any next
head. TASK-016 remains WORK/current CI failed; exact Native/release workflow
archives and owner handoff remain open. Owner root LICENSE is preserved.
