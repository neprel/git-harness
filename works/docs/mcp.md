# MCP operation and lifetime

Start an installed server from the intended agent folder:

```sh
git-harness mcp --target .
```

Configure your client's project-local stdio command and startup directory using
its normal workspace/server/tool approval. Starting or discovering this server
does not initialize a native client, start a trigger or call a model. This general
CLI facade is separate from Claude Channels. The official SDK supplies modern
MCP discovery and compatible legacy initialization; no HTTP listener is started.

Use tools/list for the exact argument schemas. Examples of tool arguments:

```json
{"tool":"message","arguments":{"target":"../reviewer/1","message":"Review this change.\nKeep this newline.\n"}}
{"tool":"timer","arguments":{"every":"1h","name":"hourly","save":true}}
{"tool":"check","arguments":{"json":true}}
{"tool":"timer","arguments":{"remove":"hourly"}}
{"tool":"run","arguments":{"harness":"codex","print_only":true}}
```

These illustrate tool names/arguments, not raw JSON-RPC envelopes. The tools are
config, prime, init, check, message, run, sync, watcher, timer and stop; the server
entry is not a recursive tool. Public arguments retain CLI validation, targets,
named errors and exit meanings. Config/prime use the captured startup directory;
stop's explicit unqualified GC retains the CLI's system-wide scope. No tool accepts
an arbitrary command, environment or internal callback/bootstrap arguments.

Each bounded operation uses a separate installed CLI process with its own stdin,
stdout, stderr and cwd. Message text is passed as exact UTF-8 stdin. Repeatable
CLI options are arrays and durations use CLI strings such as `50ms` or `1h`.
Results preserve CLI exit/output and parsed check/sync JSON where requested.
Each captured output stream retains up to 1 MiB and drains the remainder; a larger
result sets `output_truncated` with an explicit no-blind-retry warning. It preserves
the observed exit code and does not invent parsed metadata from partial JSON.

## Workers and interactive run

Watcher/timer tool calls start in the background and return their initialized
execution identity. Explicit foreground requests are unsupported through MCP;
normal CLI foreground mode remains available. Save starts in that detached mode,
while remove reuses verified stop-before-delete. Check and stop observe/control
the target's workers. MCP EOF alone does not stop them: their owner is the verified
native target. Normal target exit and explicit stop retain normal cleanup.

Non-preview run requires tmux and launches only in a new owned window, never by
pasting into an existing pane. The facade uses a private tmux context with the
captured environment, removing inherited native identity through the existing
adapter declarations. It does not mutate user-global tmux settings. A later run
can create another window in that context; a context may exit when its windows end.
Missing tmux affects interactive run only. Other tools and run preview remain usable.

A returned `registered` result confirms the created pane's associated current
native registration. `starting`/exit 5 means the window exists but registration
has not been confirmed. Neither result claims eventual completion. Use the
returned attach argv and normal check/target diagnostics; do not relaunch blindly.
The ordinary managed CLI inside the window keeps Core's active-owner/history
refusals, trigger restoration and finalization, and continues after MCP EOF.

## Cancellation and errors

Schema/protocol errors do not invoke an operation. CLI failures are structured
tool errors and retain their named diagnostics and original exit codes. Admission
is not inference completion. Cancelling a call stops only the facade's actual
in-flight CLI process group, not detached workers or a separately launched tmux
window. Abrupt connection/process loss cannot promise that an operation was never
admitted. After possible message/import admission or lost output, inspect existing
state/recovery and never retry or fall back automatically. No additional delivery
ledger, native trust bypass or profile copying is introduced.
