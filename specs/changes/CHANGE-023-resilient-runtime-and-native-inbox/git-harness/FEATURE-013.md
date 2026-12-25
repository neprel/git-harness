# Project-local MCP access

## R1 - Server and scope

Provide `git-harness mcp` as a stdio MCP server for the same local trusted-user
operations as the CLI. Server startup/discovery does not register or launch a
native client, start a trigger or call a model. Fix the selected default target,
relative-path context and environment at startup; explicit tool targets use the
existing canonical target rules. Config and prime keep their CLI exceptions;
explicit system-wide stop/GC keeps its documented scope rather than acquiring a
new hidden scope. No public environment alias is added.

Use the official Python MCP SDK, proposed `mcp>=2.4,<3` without optional extras,
and its locked required dependencies after owner approval of this change.
Published 2.4.0 is the researched compatible candidate, not a native-client
version gate. Support SDK-backed modern 2026-07-28 and initialization-based
legacy compatibility needed by the current supported clients. Advertise only
implemented versions/capabilities. Unsupported versions get a protocol error,
not a tool invocation. Keep general MCP tools separate from Claude's native Inbox Socket transport; no Channels bridge is required.

stdout contains only MCP protocol frames; diagnostics use stderr. No HTTP
listener, remote service, authentication broker, generic shell tool, durable MCP
Tasks extension or new daemon is required. Native trust/tool approval remains
native policy. The base CLI remains usable without starting an MCP server.

## R2 - Public tools and result fidelity

Expose named tools for the ten operational CLI commands: config, prime, init,
check, message, run, sync, watcher, timer and stop. The mcp server entry itself is
not a recursive tool. Publish typed argument schemas with the same values,
defaults, validation and relevant target/config/history semantics. Do not expose
internal hook/bootstrap flags, arbitrary commands, raw environments or private
runtime editing. `--save`, `--remove` and inactivity behavior use FEATURE-004.

Reuse existing Core operations. Isolated installed-CLI subprocesses are allowed
at this external protocol boundary when they avoid the CLI's global stdin,
stdout, cwd and sys.orig_argv assumptions. Use argv arrays and an explicit child
cwd/input; do not call cli.main on live MCP streams or execute shell strings.
Message input retains exact Unicode/newlines and never consumes the RPC stream.
Triggers still call shared delivery directly, not a new CLI for each event.

Return structured operation results with exit_code, stdout/stderr and parsed
check/sync metadata where available. Keep named errors/exit categories0..6; accepted0 means completed native submission under FEATURE-003, not a correlated receipt or inference completion. Protocol errors and tool
execution errors remain distinct. Never convert unavailable, conflict or
uncertain into success; do not automatically replay a partial/unknown operation; human output stays short and verbose/structured diagnostics carry details. Large output/error handling must not echo private native
history or credentials. Existing public command output/privacy rules apply.

## R3 - Workers, cancellation and disconnect

MCP watcher/timer start operations are bounded background starts returning their
normal initialized worker identity/result, followed by existing check/stop
operations. CLI foreground mode remains supported outside MCP; an explicit
foreground request through MCP is unsupported rather than silently occupying
the RPC stream forever. Saving starts immediately in this background context;
removing uses the same verified stop-and-delete operation as the CLI.

Workers belong to the actual target native selection/resource, not the requesting MCP connection or a duplicated ownership-generation ledger.
Disconnect/EOF alone neither stops another target's workers nor authorizes
replay. Normal target exit/stop continues to stop its owned workers. Cancel only
the server's actual in-flight bounded operation; never kill unrelated processes
or a separately launched native TUI. After possible message/import admission,
lost output or cancellation is uncertain; retain Core recovery state and do not
retry/fallback automatically. No new delivery ledger or recovery registry.

## R4 - Explicit interactive run

For a non-preview run tool call, create a NEW owned tmux window running the
ordinary installed `git-harness run` command with a real terminal and the exact
selected target/harness. The same native discovery/history and advisory continue/cancel workflow runs in that real terminal. Do not invent an MCP-side ownership veto or silently confirm a live-session prompt; the user can attach and answer there. Native refusal remains a real outcome. Never fake attachment or replace history. Never
paste into an existing window, approval prompt or caller's draft. Do not change
the user's global tmux settings or install tmux automatically.

If no suitable server/session exists, the explicitly requested operation may
create its own session for that new window. Return window/session locator and
attach instructions as needed. Missing tmux is a clear operation-specific
unsupported/setup error; other tools still work. Use safe command argv, captured
ownership and the existing native-identity environment handling.

The tool returns launch/registration state, not the eventual native exit status
or task completion. A spawned-but-unconfirmed launch is reported explicitly as
starting/uncertain; do not auto-relaunch. Existing check observes the target.
The tmux-owned managed run continues through normal history/finalization even
when the requesting MCP server exits. Native interactive lifetime has no total
deadline. `run --print` remains bounded/read-only and creates no window.

## R5 - Configuration and verification

FEATURE-006 R8 configures a separate `git-harness-tools` server at each selected
agent folder. Remove only an exactly recognized Git Harness-owned obsolete Channels entry under FEATURE-006/008; preserve customized/unknown entries, unrelated MCP/native settings and workspace/tool trust. Keep the general git-harness-tools server. Do not claim project-local config
eliminates native user-level trust/log/cache state. Verify real nested-folder
discovery for all five current official clients; no silent global registration.

FEATURE-011 R10 defines proportional installed-package, protocol, process,
tmux and actual client roundtrip tests. SDK protocol implementation is reused,
not copied into every adapter. Preserve current CLI/Harness boundaries and the
existing no-paid-inference isolated qualification policy.

## References

- Official SDK: https://github.com/modelcontextprotocol/python-sdk
- MCP versioning/dual-era contract: https://modelcontextprotocol.io/specification/2026-07-28/basic/versioning
- Official per-client configuration evidence is linked in TASK-074 reviewer-1-mcp.md; actual compatibility is established by qualification, not documentation alone.
