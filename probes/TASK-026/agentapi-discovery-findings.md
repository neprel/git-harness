# Ordinary CLI agentapi discovery and lifecycle — bounded source checkpoint

Source checkpointdeb77bb.

Source-only, Native0/no host or capsule client invocation. Existing verified pin
1.5.20 ELF SHA30fad8ef4f3c725f52933c111aaea17c601b9a775873369a6c08ed472cd36b64.
The previously executed agentapi --help already proves command availability in
this CLI, not an accessible ordinary-TUI service or recipient admission.

## Exact command discovery path

inspect_agentapi.go compiles standard-library Go inspection code, reads ELF as
DATA, verifies artifact SHA and the previously assessed moduledata.text relocation
0x75920c0, then resolves pclntab names/PCs. agentapi-source-metadata.json retains
function names/file-line/address ranges and exact external call targets. No native
command or proprietary function source is copied. Reproduce from repositoryroot:

```
go run probes/TASK-026/inspect_agentapi.go /tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity
```

HandleAgentAPI0xaca05e0..0xaca0e20, main.go:101, reads
ANTIGRAVITY_LS_ADDRESS atliteral0x67c3ff3/22 and CSRF_TOKEN at0x67c4009/22 via
os.Getenv0x76995c0. At0xaca07c4..07c8 it tests LS length and branches over its
missing-address error path only when nonempty. Missing path printJSONResponse at
0xaca0844 then os.Exit(1) at0xaca084c. gRPC DialContext target0x7b8b680 is reached
later on the nonempty-address path. [Sparse proof](agentapi-discovery-proof.json)
retains100bytes at3specific windows and hashes, not a full private disassembly.
Local private assembler output is not committed. Source does NOT establish that
nonempty CSRF is mandatory; it proves that the command reads it. Current probe
refuses to synthesize missing endpoint/token context.

Thus this exact command's ordinary body has NO automatic fallback discovery when
LS_ADDRESS is absent. It cannot discover the CLI merely from a conversationUUID
in that branch. This does NOT prove a local service is impossible or that the
parent has no other verified discovery mechanism. No embedded/default port,
secret extraction, listener guessing or native API invocation was attempted.

## Ordinary backend and lifetime evidence limit

Bounded metadata includes ordinary cli/backend.NewServerBackend (server.go:291)
and ServerBackend.Close (server.go:599), plus direct call targets from only those
two bodies. Close invokes async.Group.Close/summary-store Close and backend
cleanup methods; neither its symbol name nor call list proves an exposed API
endpoint, parent-exit callback, or that Close equals registered owner death.
Construction has indirect/native client calls whose receiving-service binding is
not established by this checkpoint. No in-process/server absence is inferred
from missing symbol substrings or lack of a direct net.Listen call.

Existing semantic-result audit only shows private DNS and local model-mock
connections, not verified ownership of an agentapi listener. strace numeric IDs
may be threads; do not relabel them as standalone native processes. No observed
port is adopted as an API endpoint.

Current [official hooks](https://antigravity.google/docs/hooks) read2026-11-30
list SessionStart, Pre/PostToolUse, Pre/PostInvocation and Stop; no SessionEnd is
listed there. Stop denotes loop termination. This aligns with actual verified
SessionStart+Stop and absent LS/CSRF in both hooks, not normal parent exit proof.
No cleanup callback/admission capability is implemented from those observations.

## Next source and continuation boundary

The command needs source-verified native service/address association. Next bounded
source question is ordinary NewServerBackend client/service factory wiring and
whether it exposes or intentionally omits an external existing-TUI endpoint;
then exact recipient and lifecycle linkage. Do not start a new service or App,
replace the target conversation, or infer that App sidecar context is CLI context.
If no supported discovery seam is found, report that concrete limitation before
choosing a workflow change. History candidate/native resume verification remains
independent; no public capability is enabled by source-only metadata.
