---
type: Lesson
title: Request UTF-8 for parsed tmux command output
description: Real tmux can sanitize query separators under a non-UTF-8 client locale even when mocked field parsing passes.
generated:
  by: developer/1
  at: "2026-12-23T08:56:43.216101+00:00"
x-workspace-sources:
  - {task: TASK-087, revision: c946be89689507538b2911019bcfe9e435e3883d, path: works/src/git_harness/tmux.py}
  - {task: TASK-087, path: works/tests/unit/test_tmux_switch.py}
  - {task: TASK-087, path: probes/TASK-087-realistic-mcp-and-native-tmux-switching/FINDINGS.md}
---

An owned Python process inside a private real tmux3.8 pane had matching birth, TTY and kernel foreground facts, but `_pane()` returned None under locale C. The Python query format already contained actual tabs; the non-UTF-8 tmux command client sanitized its output. Explicit `-u` in the shared query runner restored the expected UTF-8/tab output while retaining all ownership and parser guards. The same real control verified wrong-pane/wrong-birth refusal, normal exit, same-pane successor and dead-predecessor refusal. Mocked tab-separated responses alone did not detect this boundary.

This is a scoped Python/tmux and source-backed finding, not Native-client acceptance or proof of any historical owner failure. Native registration/tool exposure/history composition still needs its own isolated actual-client qualification. See upstream [server-client print boundary](https://github.com/tmux/tmux/blob/3.8/server-client.c#L3060-L3073).
