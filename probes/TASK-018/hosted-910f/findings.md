# Hosted 910f result

Exact head: `910fbc9e4d5ced02d1ce07af7ff58ff5f56b3e28`.
CI [46798808742](https://github.com/neprel/git-harness/actions/runs/46798808742)
completed **failure**; PR Release
[46798808734](https://github.com/neprel/git-harness/actions/runs/46798808734)
completed **success**, with native/build/publish deliberately skipped on PR.
Both runs have six successful portable matrix jobs, four foundation jobs and
workflow lint. No manual Release was dispatched for this head.

Native artifact `15565736594`, ZIP SHA256
`2bf9ae77c6125db6a2617be8f4179b76deb0950550676fa6af35e94b58c02fbd`,
verified against GitHub digest. See native-artifact.json and six sanitized reports.
Eleven tests: **8 pass, 3 fail, 0 errors/skips**. Passing: Codex, ordinary Claude,
four OpenCode cases, Pi and Antigravity checkpoint. Failing: Claude Channels,
Antigravity delivery and the global cycle. Duplicate failure-fact entries describe
the same failed tests, not additional tests. Prior EFDF positives/failures remain.

Channels: TimeoutError at channel_controller.py:372, wait caller line508;
final known MCP selection2 (Continue without), provider main/rejections0.
Source sends two Up sequences in one write immediately before waiting for
this-server selection. These facts establish the unchanged selection, not
native parser behavior. Candidate correction: one Up, positive middle-option
readback, second Up, positive this-server readback within the same shared3s budget.
No future-server approval, new key, retry or deadline extension is justified.

Antigravity delivery: assertion controller.py:495 at stage timer, main5/aux1,
responses written5/errors0, one route1/main-limit guard3 refusal at main5/limit5.
Private timer log counts: due2/send1/accepted1. This is consistent with another
periodic request while waiting for rendered reply/fresh Stop; rejected body is
not retained. Last completion facts use watcher floor2 and do not prove timer
completion. Candidate correction: stop the timer after its first accepted send,
then still require its rendered reply, fresh origin-bound Stop/Idle and all
existing owner/history/normal-exit checks. Keep8s interval,5-main/2-aux quotas
and existing deadlines. Source/controls/review must precede new native execution.

Cycle: controller nonzero at test_cross_harness_cycle.py:128; no failure facts
exported. Child report is read only after that assertion. Actual failing native
phase/cause remains unknown. Correct bounded diagnostics before another run;
do not infer a Claude/MCP cause from the other failure.

Private native job log:142220 bytes, SHA256
`aaf818a4b9fbce45aebd82ed14a32d700abbc338296d65767cd178eb4208a0be`.
Only scalar/source-site facts exported; raw log/UI/profiles remain private.
No rerun, push, dispatch, local native launch, tag or publication in this recovery.
TASK-018 remains open; TASK-016 waits. Root LICENSE preserved.

## Source correction checkpoint

`becb34ff` implements the three bounded fixture changes above. Current complete
portable verification:3442PASS/18 native deselected/52 pre-existing SQLite
warnings/103.85s;4551/5348 truebranches85.09723261032161%. Ruff299, requirement
map and workflow lint pass.188 focused controls pass16.99s. An initial focused
run retained an obsolete compound-key mock (187pass/1fail); the mock now models
the separately acknowledged transitions. Its default whole-package coverage
threshold also failed on that subset; subsequent focused checks explicitly
disabled coverage, and the complete current run passed the unchanged real gate.
No native result is implied by these Python checks.

Source-only imageea430942 verifies every tracked works path frombecb,111 installed
runtime files, wheel237d, all five pins/Node/addon and exactly the three failed
nodes collected. Native invocations0. Retained localuv0.9.30 vsCI0.13.0 remains
a qualification. Packaged paths identical9f620; prior29 distribution checks apply.
Original source/controls/image review precedes any finite native execution.
