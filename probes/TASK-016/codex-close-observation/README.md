# TASK-016: observed Codex quit input and closed close-result metadata

Developer/1 submits a fixture-only close correction and the manager-selected
closed diagnostic extension against exact f52. It does not establish f52's
missing actual exit or the cause of either earlier outer timeout. Current actual
CI remains failed, independently assessed at d1bc4e57.

## Counter before selection

The [initial12-case counter](legacy-cycle-counter.json) compared exact f52 Codex
View pump/finish and the accepted cycle enter/wait source using ordinary Python
PTY children. The controlled receiver ignores Enter until it has committed its
command echo. Legacy's one pump/arbitrary0.2s/Enter fails delayed and chunked
echo; cycle typed→echo-observed→Enter passes those cases. Missing echo and
unexpected exit5 refuse; expected exit5 remains accepted. Every child is reaped.
This asynchronous UI model is not proof of the hosted Native cause.

The [final Mac](mac-pty-counter.json)/[Linux](linux-pty-counter.json) counters each
run21 cases: seven legacy, seven accepted-cycle input sequence, seven current
actual View methods. Current code passes immediate/delayed/chunked/ANSI-colored
echo, never sends Enter without echo, refuses unexpected5, and accepts expected5.
The cycle comparison uses a controlled current-screen boundary, not a new tmux
renderer. The source35s cap is unchanged; counter remaining time is clamped to1s
to keep ordinary negative cases short.

## Selected minimum source change

View.finish computes its original remaining35s close end once before typing.
It writes the same single `/quit`, pumps existing output until the complete
command appears in fresh captured text, then writes one Enter while the root is
still live. Existing ANSI/OSC stripping patterns account for colored/chunked
output; the comparison excludes historical transcript bytes. No new renderer,
terminal-query/API mechanism, input key, message retry or clock window. This
observes fresh output text rather than the cycle's complete rendered screen;
Native behavior still requires an exact actual gate.

The same end bounds the exit wait and existing worker-end check. No35/1089/1097/
1134 allowance is increased. Original exact expected exit0/5, owner/TUI absence,
timer retirement, endpoint removal, other main/cleanup/capture/provider/history
and final success oracles remain intact. Missing receipt fails, not bypasses.

Existing incomplete prior now also keeps last-view expected close exit, actual
stored exit and derived exit_known. Missing field differs from a stored None.
The three source-known warning presence flags come only from the existing
captured transcript, plus quit_echo_observed/quit_enter_sent booleans. Absence of
a warning match is not proof that no warning existed beyond captured bytes.
No identities, paths, raw transcripts/errors, messages or new observation query
are exported. Partial prior remains incomplete and cannot pass a test.

## Verification

[Verification](verification.json), [six whole-source controls](source-controls.json):

- [Mac270PASS2.86s](mac-focused.log), [Linux269PASS1.30s/one Darwin-kernel
  deselection](linux-focused.log), zero skips. Progress module now59 cases,
  including12 new since f52: None/known/absent exits, expected0/5, warning privacy,
  typed flags, stale historical quit/no fresh echo, premature exit and old47
  controls. Actual original post-exit/owner/worker/endpoint tail is unchanged.
- BothOS real PTY21-case counters, source hashes match, all ordinary children
  reaped. Initial counter setup misses (cycle wait's sys diagnostic and tracked
  os proxy's WNOHANG) were corrected; finally blocks reaped failed actors. No
  fixture oracle was weakened. Readiness is pump-gated, not wall-clock-flaky.
- Ruff/format334, acceptance map and dependency check pass. Existing Linux image,
  networknone/init/umask022/current accepted wheel offline/no-deps; exact changed
  source hashes verified and owned container removed/absent.
- Collection only Mac4803 portable/18 Native deselected; Linux expected4797 after
  six Darwin-kernel deselections. No full suite/build/Native/CI replay.

Source controls restore the whole controller except this pinned finish method
and stdlib re import, compare its original success/ownership tail exactly, and
enforce one limit assignment/two original input writes. Other progress writer,
reader, quotas, old unit oracles, runtime, cycle renderer, pins, workflows,
specifications and dependencies remain unchanged.

## Reproduce

From `works/`:

- `uv run --locked python ../probes/TASK-016/check_codex_quit_echo.py`
- `uv run --locked pytest tests/unit/test_codex_progress.py tests/unit/test_codex_native_gate.py tests/unit/test_process_file_capture.py tests/unit/test_native_isolation.py tests/unit/test_ci_release.py -o addopts='' -q`
- `uv run --locked python ../probes/TASK-016/check_codex_close_source.py`

The PTY counter can accept a directory containing exact f52 controller,
cycle_controller and channel_controller source under their repository-relative
paths; hard-coded SHA checks permit copied ordinary Linux snapshots without Git.
The source scope control needs baseline Git history/read-only history pointer.
No Native top-level is imported/executed by either counter.

Original coherent source/focused review is required before manager selects any
next head. Old f52/d7/39 packets and FINALIZED collectors remain unchanged. Owner
LICENSE is preserved; TASK-016 stays WORK/current actual Native/release workflow
archive/owner handoff gates open. No developer push/dispatch/Release/publication.
