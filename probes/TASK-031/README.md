# TASK-031 original Darwin worker exit observation

Developer/1,2026-12-07. Test-fixture correction under current FEATURE-011 R6;
no runtime/default, dependency, workflow, public interface or requirement change.
No native client, paid inference, user configuration/state, new thread, CI retry,
push or publication. Original reviewer/1 independently accepts the correction.

## Evidence and scope

CI47788606508 exactaa41e54956ef0446c9155f9dcc140e6acbd9cfb2: eleven jobs succeeded,
Macnative job failed and manager canceled the still-running Linux job. That
cancellation is attributed to manager, not a product failure. Both native jobs'
original logs and the original closed MacClaude result/Linux two-report ZIP are
preserved byte-for-byte; identities are in [verification.json](verification.json).
Mac evidence was reused from the reviewer's local once-fetched cache; no duplicate
remote fetch or new collection framework.

MacClaude:2passed/1failed. channel_controller897 passed actual native exit0;
899 called OriginalTimerExit.observed, whose channel_darwin.py50 asserted
len(events)==1 after kqueue.control(None,1,0). Its maxevents1 read returned empty.
There is no retained eventual original-timer status. Metadata absence was a
post-exit snapshot, not startup-failure evidence. Other Macnative cases passed:
Codex1/OpenCode4/Pi1/Antigravity2/cycle1; total Macnative11passed/1failed.
The existing report already retains exact helper error_file/error_line; no new
failure-frame whitelist or diagnostic schema is needed.

The developer initially mapped the adjacent controller899 to native-exit assertion
897 and incorrectly reported a nonzero native exit through native messages.
Exact numbered source plus helper error_file/line disproved that reading; the
claim was explicitly withdrawn to manager/reviewer. The established native exit
is0. No correction is based on the withdrawn claim.

## Controlled reproduction and correction

The prior ordinary-Darwin-Python test released/reaped its child before querying
kqueue, so it never exercised delayed exit. It now subscribes to the same live
PID/birth, starts observed() in one ordinary test thread, and keeps the child
blocked on its stdin until the observer reaches its actual kernel-read boundary.
For the old zero-wait call, that read finishes empty before the child is released.
For the corrected blocking call, the child is released only after observation
starts. There are no sleeps, elapsed-time assertions, extra timeout, native client
or fixture watchdog. The child always releases in finally; ordinary child0 is
accepted and child7 must still fail the exact zero-status assertion.

Against the old helper, **11failed/12passed**:9fake contract cases confirm the
old zero-wait argument, and both real delayed-child controls fail because the
empty poll occurs before child completion. [Red output](delayed-exit-red.log).
The passing child7 expected-error path also requires the specific zero-status
refusal rather than the old missing-event assertion.

Minimal helper change: await the existing subscription with
`kqueue.control(None,1,None)`. PID/birth registration checks, exact event count,
PID/filter, noEV_ERROR, NOTE_EXIT, NOTE_EXITSTATUS, exit0 and before-fixture-cleanup
proof remain unchanged. No newer worker lookup, signalling, forced success or
poll/backoff mechanism. The overall CI job watchdog still handles a genuinely
missing lifecycle event. The existing automatic-history/no-op and normal native
exit/lifecycle assertions were not changed.

The fake queue still refuses an unexpectedly empty return, wrong PID/filter,
error flag, missing NOTE_EXIT/NOTE_EXITSTATUS, nonzero exit and signal. Subscription
remains nonblocking and exact-PID/birth; only exit observation waits for its event.

Verification from works/:

```sh
uv run --locked ruff check tests/unit/test_claude_darwin_native_fixture.py tests/native/claude/channel_darwin.py
uv run --locked ruff format --check tests/unit/test_claude_darwin_native_fixture.py tests/native/claude/channel_darwin.py
uv run --locked pytest --no-cov -q tests/unit/test_claude_darwin_native_fixture.py tests/unit/test_claude_channel.py tests/unit/test_claude_channel_failure_capture.py tests/unit/test_claude_core_stderr_capture.py
```

**140passed in11.36s**, exit0; Ruff/format and git diff --check pass. This includes
both actual Darwin delayed-exit controls and all existing closed lifecycle/history
negative assertions. It is focused verification, not a new full-suite/native gate.

## Separate Linux disposition

New Linuxjob146524955177: Codex1passed30.88s (09:20:00), Claude3passed72.87s
(09:21:14); third container, OpenCode, printed successful isolation at09:21:15.173.
No test completion followed before manager cancellation09:45:03.953 (~23m49s),
jobcancelled09:45:07. Only Codex/Claude reports were uploaded (artifact16046419874,
1092bytes); both exit0/0failures/errors/skips. The first selected OpenCode case is
root-family; its inner stage/stack is not retained. Pi,Antigravity and cycle were
not reached. This differs from prior477756, which passed OpenCode/Pi before its
first Antigravity case had no result. Neither observation proves a shared cause.

No Linux fixture/runtime change, guessed timing fix, native replay or second CI
run has been made. The Linux cause remains unknown and is separately coordinated
by manager. All earlier failures, canceled runs and TASK-030 acceptance remain.

Root LICENSE remains SHA256
fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341;
owner/peer edits and unrelated files are preserved.
