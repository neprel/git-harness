# Claude Channels: source-only findings

The official path reaches the existing interactive TUI through a Claude-spawned
MCP child. No second conversation, headless sender or new common interface is
needed. Native eligibility and a permitted fixed-mock bootstrap remain unresolved;
no implementation or native experiment has started.

## Primary documentation, retrieved 2026-11-30

[Channels reference](https://code.claude.com/docs/en/channels-reference): the
server uses MCP stdio and declares experimental capability `claude/channel`.
It emits `notifications/claude/channel` with string `content` and optional string
metadata. Custom servers require explicit development-channel opt-in and normal
interactive confirmation/MCP consent during the preview. This does not bypass
organization policy. Notifications have no native acknowledgement: completing a
transport write does not establish admission; disabled channels can silently
drop events. Busy notifications queue for a later turn and may be grouped.

[Channels](https://code.claude.com/docs/en/channels): current documentation permits
Anthropic claude.ai or Console API-key authentication, excludes third-party
providers, and describes organization-specific policy requirements. Old secondary
claims that API-key authentication is universally unsupported are not authority.

[CLI reference](https://code.claude.com/docs/en/cli-reference): development channels
are an interactive native flag; non-interactive print mode does not enable them.
No host help/version invocation was used to discover flags.

[MCP transport](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports)
and [lifecycle](https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle):
MCP uses UTF-8 JSON-RPC, newline-delimited stdio frames, initialize/version/capability
negotiation and an initialized notification before normal operation. HTTP is also
standardized. These define the wire contract independently of a particular SDK.

## Exact retained pin, not a latest-version inference

Claude2.1.295 Linux ARM binary SHA256:
`cfb9dc1332fb6f92a683f835823e91b3179a803398ca7852cd2381a3cb1dea3b`.
Read from accepted TASK-012 image456eb1ba. Every inspection creates an UNSTARTED
network-none container, copies/hash-checks the public artifact, reads bytes only,
deletes the temporary artifact and removes the container. No Claude/Node/Bun,
help/version, session, account or model execution. Reports retain offsets/hashes,
not proprietary source. No real profile or credential was read.

| Static observation | Binary offsets / evidence | Implication, not runtime proof |
| --- | --- | --- |
| Native spawn adds current session ID and project directory to a stdio MCP child's environment; explicit MCP env can override them |243346850 onward; static-binding-scan.json | Environment is a locator, never authority alone. Match actual parent PID/birth/UID/executable/cwd/profile and existing native publication |
| Channel gate checks capability, protocol era, provider, rollout, policy and selected per-session entry |227819000 onward; static-gate-scan.json | Connected MCP alone is insufficient; custom server needs explicit native opt-in and ordinary consent |
| Native enqueue is next-priority prompt input, tagged as channel origin, with slash-command/attachment processing skipped |237169600 onward; static-pin-scan.json | Same existing conversation and a plausible busy-queue route; still requires actual mock/queue verification |
| Notification schema validates string content and optional string metadata; metadata identifiers are restricted |227816999 onward; static-module-scan.json | Pass the full common payload unchanged as content; do not reinterpret sender JSON as authentication |
| Legacy SDK lists2025-11-25 and older revisions; modern protocol era is rejected by the channel gate |242627000 onward and227819000 onward | Negotiate a listed legacy revision, not2026-07-28; validate actual handshake before claiming delivery |
| Delivery callback also checks rollout/eligibility; rollout fallback is false |223392303 onward; static-binding-scan.json/static-module-scan.json | Existing TASK-012 mock traffic suppression does not prove an enabled channel |

The last row is a concrete test constraint. Source checks both the rollout flag
`tengu_harbor` and eligibility `allow_channels`. The gate can distinguish policy
denial from missing cached eligibility, while the notification callback still
requires eligibility. Existing TASK-012 fixed-mock scripts disable nonessential
traffic and exercise no channel entitlement bootstrap. A positive isolated route
has NOT been established. Do not force flags, forge a cached grant, patch the
binary, borrow an owner login or disable permissions to manufacture a pass.
Source verification of a normal locally mockable native bootstrap is needed
before any native/model scope. API-key permission alone does not settle rollout.

The existing `metadata.observe` already verifies this pin's interactive CLI
PID/start domain, cwd, SID and idle/busy publication without contacting its
messaging socket. Native stdio-child SID plus this independent parent observation
can support a channel-specific identity check. In-process clear changes the
parent SID; a surviving child must not inherit delivery/cleanup authority. No
ambient SID, initialize clientInfo, local HTTP result or model-produced text is
current-owner proof by itself.

## Minimum candidate design for manager/original-reviewer assessment

1. Keep one channel MCP resource inside the Claude package, spawned by the actual
   TUI under normal MCP configuration and explicit native opt-in. Merge only an
   owned `.mcp.json` entry using existing selective configuration machinery;
   preserve other servers/settings/hooks and native consent. No public Core
   command/option or generic daemon/registry is proposed.
2. Reuse installed invocation, exact-parent/native metadata, existing selected
   target/owner, history context and original-receipt mechanisms. An existing
   owned-run receipt must survive endpoint publication. Ordinary configured
   plain-terminal registration needs the same independently verified native
   parent/SID, not a tmux-derived identity. No replacement session on check/send.
3. MCP stdio is the ONLY native delivery wire. The official reference uses an
   HTTP ingress in that SAME native-owned child to forward external input; a
   bounded local ingress following that pattern is a candidate, not a new native
   socket protocol or independent broker. Its exact owner binding and whether
   standard MCP HTTP is preferable must be settled before implementation.
4. A small Python-standard-library MCP subset could avoid new runtime dependencies
   and a Node/Bun prerequisite. This is a design option for conformance review,
   not implemented or verified compatibility. The tutorial's JS SDK route would
   add dependencies and cannot be introduced without approval. No SDK/framework
   vendoring is proposed; no remote permission-relay or reply tools are needed.
5. Existing `message_payload` already validates --from and serializes its routing
   envelope. Forward that complete Unicode/multiline/slash payload unchanged.
   A verified channel branch in Claude probe can avoid terminal input checks;
   preserve the accepted 120x40 tmux recognizer when no native attempt occurs.
   Current common delivery already tries native first and forbids fallback after
   UNCERTAIN. Return UNCERTAIN after possible notification write; no invented
   acknowledgement, retry or fallback. Busy queue capability stays unclaimed
   until actual native verification.

No shared request/result/registration/history-schema gap is demonstrated. The
material questions are native bootstrap feasibility and the narrow child ingress/
binding/configuration design. Keep TASK-012/TASK-025 fallback/history intact.

## Reproduction and remaining verification

From works/, with the retained image locally available:

```sh
uv run --locked python ../probes/TASK-027/inspect-pinned-source.py --report /tmp/NEW-static-report.json --at 223392303 --at 227819000 --at 243346850 --span 1900
```

The report destination must not exist. Inspection excerpts are transient; only
hashes/offsets are stored. Scan reports in this probe record completed removal
and zero native invocations. Ruff check/format passes for the reproduction script.

Next source-only step: original-reviewer assessment of these findings and a
source-supported permitted mock bootstrap/ingress decision. Then portable MCP
handshake, identity, literal payload, no-attempt fallback and uncertain-no-retry
cases; only after exact preflight and separate manager scope may native Linux
Docker prove actual idle/busy/plain-terminal delivery with fixed local responses.
No implementation/native/model clearance is implied by this report.
