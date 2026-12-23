---
type: Lesson
title: Verify default MCP and real tmux at actual lifecycle boundaries
description: Real native switching fixtures must separate discovery, visible ownership and post-exit durability without replacing native defaults.
generated:
  by: developer/1
  at: "2026-12-23T11:08:59.658695+00:00"
x-workspace-sources:
  - {task: TASK-087, revision: 3a4dd5e4b9438575b566c3df94a1870102b40139, path: works/tests/native/mcp_switch.py}
  - {task: TASK-087, path: probes/TASK-087-realistic-mcp-and-native-tmux-switching/FINDINGS.md}
---

In isolated Linux ARM64 Claude2.1.357→Codex0.180.0, the first Claude catalog offered ToolSearch instead of config. Call only genuinely advertised/schema-valid search; require its matching successful Native result, actual config catalog and separate current config result. An emitted search, imported old success or configured server is not a roundtrip. Claude appended exact numeric total_tokens metadata after result JSON; recognizing that anchored wrapper does not permit arbitrary trailing prose.

FEATURE005R5 checkpoints normal managed history after child exit. Requiring full live read before close overconstrained this rich tool chain: last-prompt lagged completed descendants. Keep decoder/branch/cursor/pair guards. Require actual current result, fresh displayed reply and current verified idle, close normally, then exact canonical conversation/linked tools/prefix/provenance and actual receiving context. Never inject a synthetic leaf to qualify Native history.

An attached owned tmux client/privatePTY is a different physical terminal precondition from a detached pane/output-only renderer. Verify current pane/socket/birth/kernelTTY/foreground and successor nonreuse. Codex backend is not visible TUI: match exact producer remote socket argv with optional resume/currentSID, not arbitrary prefixes/PID fallback. The separate native-tmux-query-locale lesson explains UTF-8 query output.

Fixture trust is only the exact disposable project/private Native profile; preserve unrelated/untrusted decisions and generated optional startup/exposure defaults. It is not production auto-trust or prior catalog-absence cause proof. Required-server standalone controls do not substitute for default workflow proof.

Applicability: named Linux and Darwin ARM64 composition passed strict actual tool/history/exit/worker gates in CI51313079679 (public1ad/works=c6). No all-pairs/universal readiness or historical-owner-cause claim. Raw synthetic buffers remain local; Git holds safe findings/controls.
