# TASK-044 relay and tmux exit-readiness assessment

Reviewer/1. In-work source manifest `97783ba956b7bf3d03995ce97484d1e73322f4e1869da61018a3d62491fa6720`,
scripts manifest `ac7c333045be3ab8d88ccc065c68fef0a55f4b8f2d33ee08645112cf478ae8a4`.
**Task stays in work; no final approval or hosted readiness.**

## Relay correction and Antigravity result

The three-path test-only change disables OPOST on the existing cat-only renderer
PTY, retains echo suppression and adds LF/cursor/incremental-prefix checks.
It does not change product code, input authority or the exact current-frame
reply oracle. This implements the previously demonstrated byte-relay correction.

Verified all 435 manifest product hashes, both manifest hashes and the raw Claude
correlation-file hashes. The original uninstrumented local Antigravity selection
receipt has **2 passed, zero failure/error/skip**, including exact watcher/timer,
normal exit and final history/loss observations. This is valid new local candidate
evidence from the executor; it does not rewrite the old failed/interrupted runs
or establish hosted/fresh-latest acceptance. The installed product wheel remains
aa71ea03…. The shared cycle is held, with no new cycle result.

## Demonstrated Claude fixture defect: pane-dead is not final status readiness

The current predicate branches on pane_dead == 1 and immediately requires status
"0". The reported tmux package is Debian **3.3a-3**. Its implementation separates
descriptor closure from process wait-status readiness:

- pane_dead tests whether the pane descriptor has closed. Normal numeric status
  requires PANE_STATUSREADY and a normal wait result; a signal has a separate,
  **named** signal value. [format.c](https://raw.githubusercontent.com/tmux/tmux/3.3a/format.c)
- The SIGCHLD handler obtains the wait result and marks it ready afterward.
  [server.c](https://raw.githubusercontent.com/tmux/tmux/3.3a/server.c)
- Pane destruction closes the descriptor, then explicitly returns early when
  remain-on-exit is enabled and wait status is not ready.
  [server-fn.c](https://raw.githubusercontent.com/tmux/tmux/3.3a/server-fn.c)

Thus a dead pane with blank status can be a permitted **not-yet-reaped** state;
pane_dead alone is insufficient to assert a final outcome. It is not numeric0,
and it is not evidence of a signal either. The fixture's readiness assumption is
incorrect independently of the missing historical wait result.

Source provenance is preserved under upstream/ with original license notices.
Downloaded Debian orig and Debian patch archives match their official .dsc SHA256
entries; the relevant C files equal upstream tag3.3a. Inspected all three Debian
patches: only compat.h, cmd-set-buffer.c and compat/getpeereid.c change, so the
above functions are unchanged. [Source verification](upstream/debian-source-verification.json)
and [download records](upstream/sources.json). The .dsc PGP signature was not
independently verified; no claim of rebuilding/disassembling the captured binary.
The reported binary/package facts are executor evidence. The matching source
package is sufficient to refute the fixture's unconditional readiness assumption.

## Smallest justified correction

Keep the existing normal-exit0 requirement. In both ordinary exit paths and the
inherited imported exit path, distinguish PTY closure from a final wait result:

| Observation | Required behavior |
| --- | --- |
| Pane alive | Existing wait under its current case budget |
| Pane dead, status and signal blank | Pending/unavailable final result; continue the same bounded wait, never pass |
| Explicit normal status0, no signal | Existing successful-exit assertion may pass |
| Explicit nonzero status | Fail; do not keep polling for a later zero |
| Named terminating signal | Fail with that signal; never coerce it to an exit code0 |
| Malformed/missing query fields or no final result within existing case budget | Fail/retain unavailable evidence |

Preserve structured query fields with newline-only trimming rather than strip;
retain trailing blank signal fields. Do not parse pane_dead_signal only as an
integer: this tmux version returns a symbolic name. Retain raw bounded query
stdout plus PID/birth and phase correlation in diagnostics. No arbitrary new
sleep, larger timeout, helper-exit shortcut or new wait framework is needed.
This changes when an existing final result is asserted, not which final status
is accepted. Ordinary-data regressions should cover early dead/blank -> final0,
nonzero, named signal, malformed fields and exhaustion of the existing bound.

The new correlated failure has native/helper0 and clean=true, plus Core
SystemExit0 before the dead/blank observation. SystemExit is not a kernel wait
result; the actual later final result was not retained. Consequently do not mark
that operation—or historical R7—as normal-exit0, or claim its precise runtime
cause is proven. The source-backed readiness correction is justified without
another speculative native diagnosis. Manager can coordinate affected exact-
source verification after the narrow fixture correction; cycle remains held.

## Limits and reviewer actions

Inspected source/receipts and fetched only public source data. No coding client,
owner state, source/oracle/status assertion edit, task transition, Git staging/
commit, push or hosted dispatch. Original raw files remain unchanged.

An attempted private ordinary Python/tmux control on the host encountered control-
format/dead-target setup errors and supplies **no accepted execution evidence**.
Its script remains as setup-only research. Private servers were removed; one
remaining test child was identified by exact private script argv/UID/birth and
terminated, and cleanup was verified. The conclusion above rests on the exact
matching source package, not those failed setup attempts or a later green run.

## Subsequent precision: no existing finite exit deadline

The references above to an "existing case budget", "bounded wait" and budget
exhaustion were an incorrect assumption about this fixture. Source inspection
confirms Scenario.remaining(maximum) checks the unexpected-request marker and
returns maximum; it does not enforce a deadline. The exit loops are unbounded,
and run_audited_client defaults to timeout=None. Those are material limitations,
not evidence of an existing finite exit allowance.

Manager records the owner's explicit prohibition on adding a timeout in this
correction. Accordingly, **this precision supersedes the earlier budget and
exhaustion wording**: implement only final-status readiness and lossless query
parsing under the actual existing mock-error/cancellation behavior. Blank final
status remains pending; explicit normal0 alone passes; named signal, nonzero,
malformed fields and real existing errors/cancellation retain failure behavior.
Do not introduce a finite deadline/default, a new exhaustion case or a wait
framework. The source-backed pane-dead/status distinction and historical missing
wait-result limitation are unchanged. This does not expand product scope.
