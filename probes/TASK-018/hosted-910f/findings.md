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
