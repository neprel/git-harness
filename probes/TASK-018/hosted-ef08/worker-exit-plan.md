# Current corrected criterion

`b961611b` uses the original complete worker path. The new fallback requires a
positive zero-argument unfinished entry for the exact worker PID after the
hook signal, followed strictly by that PID's actual terminal zero status before
hook exit, parent wait and parent exit. A resume row is optional for this
nonreturning syscall. Missing, foreign, nonzero or misordered entry/status fails.
Parent/hook parsers and all functional/runtime guards remain unchanged.
Channels-only `-qq` to `-q` exposes the status; payload/destination/resource guards
remain unchanged. Existing historical source/trace files remain byte-for-byte.
Below is the earlier source proposal, retained to document the corrected resume
criterion. It is superseded by this paragraph and `worker-updated-source-controls.json`.

## Earlier proposal

# Exact worker split-exit proof plan

Preserve historical original trace fixtures byte-for-byte. Keep the existing complete `exit_group(0)` worker path unchanged. If no complete zero-argument worker row exists, require an exact worker PID terminal `+++ exited with 0 +++` row; reuse existing exit_zero over rows no later than that terminal row to require a samePID zero unfinished argument and matching later resume. Use the terminal row timestamp for worker completion in the existing strict ordering. No missing status, foreign PID, nonzero status, unmatched resume or out-of-order completion may pass. This adds recognition of valid split syntax without accepting absence of exit evidence.

Python controls mutate only a local copy of the historical synthetic/content-free trace: valid split+resume+zero terminal; no resume; foreign resume; no terminal; foreign terminal; nonzero terminal; nonzero argument; terminal before resume; worker completion after hook end. The original unchanged complete trace must still pass. Preserve existing kill sender/worker identity and parent/hook checks. Add bounded scalar failure counters for unfinished-zero worker exit, worker resume, exact terminalzero and SIGTERM death; retain existing 2048B schema cap. No raw trace export, exit-status assumption from dead process, product change or new native run.

The hosted worker exit syntax is UNKNOWN, so this is a demonstrated parser correction, not an asserted cause of the ef08 or earlier failures. Exact source/control review and current full verification precede next execution scope choice.
