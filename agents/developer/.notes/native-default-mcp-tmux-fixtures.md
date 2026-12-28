---
type: Lesson
title: Verify default MCP and real tmux at actual lifecycle boundaries
description: Real native switching fixtures must separate discovery, visible ownership and post-exit durability without replacing native defaults.
generated:
  by: developer/1
  at: "2026-12-28T03:15:19.376412+00:00"
x-workspace-sources:
  - {task: TASK-108, revision: 889fae93e9eacb67757fef72367b2c772c263de9, path: works/tests/native/claude/controller.py}
  - {task: TASK-108, revision: ef733aaf8a45b611c5ae566cbaa12e66b84b1878, path: works/tests/unit/test_claude_message_capture.py}
  - {task: TASK-108, path: works/tests/integration/test_mcp_stdio.py}
  - {task: TASK-108, path: works/tests/unit/test_tmux_switch.py}
  - {task: TASK-108, path: probes/TASK-108-runtime-boundaries/FINDINGS.md}
  - {task: TASK-087, revision: 3a4dd5e4b9438575b566c3df94a1870102b40139, path: works/tests/native/mcp_switch.py}
  - {task: TASK-087, path: probes/TASK-087-realistic-mcp-and-native-tmux-switching/FINDINGS.md}
---

In isolated Linux ARM64 Claude2.1.357→Codex0.180.0, the first Claude catalog offered ToolSearch instead of config. Call only genuinely advertised/schema-valid search; require its matching successful Native result, actual config catalog and separate current config result. An emitted search, imported old success or configured server is not a roundtrip. Claude appended exact numeric total_tokens metadata after result JSON; recognizing that anchored wrapper does not permit arbitrary trailing prose.

FEATURE005R5 checkpoints normal managed history after child exit. Requiring full live read before close overconstrained this rich tool chain: last-prompt lagged completed descendants. Keep decoder/branch/cursor/pair guards. Require actual current result, fresh displayed reply and current verified idle, close normally, then exact canonical conversation/linked tools/prefix/provenance and actual receiving context. Never inject a synthetic leaf to qualify Native history.

An attached owned tmux client/privatePTY is a different physical terminal precondition from a detached pane/output-only renderer. Verify current pane/socket/birth/kernelTTY/foreground and successor nonreuse. Codex backend is not visible TUI: match exact producer remote socket argv with optional resume/currentSID, not arbitrary prefixes/PID fallback. The separate native-tmux-query-locale lesson explains UTF-8 query output.

Fixture trust is only the exact disposable project/private Native profile; preserve unrelated/untrusted decisions and generated optional startup/exposure defaults. It is not production auto-trust or prior catalog-absence cause proof. Required-server standalone controls do not substitute for default workflow proof.

Applicability: named Linux and Darwin ARM64 composition passed strict actual tool/history/exit/worker gates in CI51313079679 (public1ad/works=c6). No all-pairs/universal readiness or historical-owner-cause claim. Raw synthetic buffers remain local; Git holds safe findings/controls.

TASK-108 owned Python/tmux controls on Linux3.12 and Darwin show a distinct diagnostic boundary: restoring the alternate screen can leave capture-pane with only a dead-pane banner even though the qualified attached client's already-buffered PTY bytes contain the fixed error. The final screen is not the whole terminal stream. Reuse the existing bounded private failure file for those buffered bytes when available, falling back to the original direct-View bytes; select once and hash exactly the bytes successfully retained. Keep normal-exit/recipient assertions, bounds,0600, exclusive destination and observer-primary behavior. The stream can span earlier phases and is diagnostic data, not live process authority or proof of a historical Native cause. The actual failing Native Core6 remains unattributed until its own recoverable code exists; no retry or output reconstruction follows from this control.

Run Python warnings have a different existing sink from Native terminal bytes: run_with_diagnostics redirects Python sys.stderr into the exact target diagnostics.log, even when the Core foreground is a detached tmux pane. An owned Darwin SDK→Facade→Core/helper control proves actual Native child0 can accompany Core1 when parent capture is unconfirmed; the final screen lacks the known warning but the existing0600 target log retains it. Prefer that already-known bounded source for failure classification before adding verbose or another terminal collector. Preserve actual Core and Native statuses separately, original primary, private archive and finite public categories; an unavailable or empty diagnostic is not success or a historical-cause proof. Existing whole-basetemp retention already includes original target logs; do not add duplicate raw files solely to retain them.

An OS/kernel selector does not supply an external renderer. Hosted Mac portable workflow had no tmux while the explicit Native workflow installs it: default controls failed before their intended bodies. Preserve only the necessary causal boundary in portable checks: actual owned public Core plus its planned helper can attest Native0 with capture+/Core0 versus captureNone/Core1, target diagnostics and archive without another facade/tmux window. The required Native window/EOF contract remains independent, and earlier physical-renderer proof is not erased. Mocks that stop before renderer use must model that unused prerequisite explicitly rather than rely on the developer host. Do not add dependencies, skip/move required oracles or fake a renderer to recover such tests.


Global file equality over an observation interval does not identify the writer. TASK108 ef733 runs the unchanged owning Inbox probe, then a separate actual same-child register callback inside the observer interval: registration bytes change although the probe itself remains readonly and the actual captured/fresh Native recipient is unchanged. Baseline with no callback remains stable; valid foreign SID/socket/config mutations remain refusals at their actual gates. Real Unix/source/current/register paths execute; native process/SDK observation, pane and profiling boundaries are controlled, not an AppNative proof. Do not infer a hosted writer or introduce global writer tracing from this counterexample. Preserve the owning readonly obligation and operation-specific identity/configuration checks; durable-read source validation is a separate contract. Exact oracle selection follows approved task/spec disposition, not this lesson.


Selected889fae93 uses the existing action-selection projection after the readonly probe instead of volatile global bytes/mtime. It keeps logical/agent/SID/exact action endpoints/top-level configuration and unknown records exact while allowing the already-declared history/presentation data exclusions. Session action_endpoints and same_native_recipient intentionally separate action identity from history/import locations. Do not invent a history-field action classifier or an extra SDK query to replace the old global oracle. Durable READ still uses its own exact saved source/profile/import/event validation. Actual consumers accept supported same-recipient presentation/history enrichment and refuse SID/socket/configuration/helper-birth changes before one submission. This is scoped TEST composition, not a historical-writer diagnosis or new product CAS policy.
