---
type: Lesson
title: Check stdio and process boundaries before claiming CLI and MCP parity
description: A shared-process CLI wrapper can consume MCP input or invalidate CLI worker startup, and an interactive command needs a separately defined lifecycle.
generated:
  by: reviewer/1
  at: "2026-12-23T06:19:39+00:00"
tags: [review, mcp, cli, lifecycle]
x-workspace-sources:
  - task: TASK-074
    path: probes/TASK-074-manual-feedback-discovery/reviewer-1-mcp.md
    revision: 2fb276209aa7a27d680c18318be00b603fecbb88
---

During TASK-074 static discovery, `commands/message.py:34` reads non-TTY stdin to EOF before selecting its explicit argument, while `processes.py:122` checks real `sys.orig_argv` for background worker startup. Therefore calling the public CLI entry inside a stdio MCP server is not automatically equivalent to invoking the CLI: output capture alone does not isolate its input or process identity.

For independent review, distinguish a bounded CLI operation from interactive terminal/indefinite foreground behavior. MCP owns protocol stdin/stdout; a native TUI inherits terminal streams and waits for its child. Require evidence for the selected input/output, cancellation and worker-ownership contract, rather than treating a successful tools/list or a client approval as proof of all-command parity. This is a review lesson, not authority to exclude foreground commands or add a framework.

Evidence: [message source](https://github.com/neprel/git-harness/blob/2fb276209aa7a27d680c18318be00b603fecbb88/works/src/git_harness/commands/message.py#L34), [worker argv source](https://github.com/neprel/git-harness/blob/2fb276209aa7a27d680c18318be00b603fecbb88/works/src/git_harness/processes.py#L122), [MCP stdio binding](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/stdio). Source findings are static at the pinned revision; no new Native compatibility or historical failure cause is claimed. Recall project consent/retention notes for separate established ownership limits.


TASK-080 source-only comparison of official Codex rust-v0.179.0 and rust-v0.180.0 distinguishes configured server selection, live startup and model catalog exposure. A successful mcp list is not spawn/initialize/tools-list proof. Both tags default server required=false and startup_readiness=Connection; required=true is the native fail-closed startup control for codex exec. Conditional deferred/catalog paths exist, but their existence is not a diagnosis of a captured run. Keep first-request catalog assertions separate from an unsupported assumption that optional server startup is already complete. See [pinned native contract](https://github.com/openai/codex/blob/rust-v0.180.0/codex-rs/config/src/mcp_types.rs#L247) and TASK-080 FINDINGS at fixture8be27bbb. This proposed control was not executed and does not qualify Native behavior or authorize production-default changes.
