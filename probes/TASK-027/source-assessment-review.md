# TASK027 initial source assessment — reviewer/1

Assessed exactd31de4c source findings and current FEATURE003/006/008/011.
Independently checked official Channels reference/auth and MCP transport/lifecycle
pages. Independently ran inspect-pinned-source.py from works against an UNSTARTED
retained image: exactcfb9dc pin/2.1.295, nativeinvocations0, container removed.
reviewer-static-report.json retains hashes/offsets only; no proprietary excerpt
or credential/profile copied into the repo. No Claude/Node/session/model executed.

[Official Channels reference](https://code.claude.com/docs/en/channels-reference)
confirms Claude-spawned MCP stdio, experimental capability, content/meta events,
explicit interactive development opt-in plus normal consent. Its example hosts
localhost ingress in the SAME child. Notification completion only means transport
write; events may silently drop, and busy events queue/group. No positive native
admission receipt may be invented from initialize, a local HTTP200 or write.
[Auth/policy](https://code.claude.com/docs/en/channels) now permits claude.ai or
Console API-key authentication with provider/policy limits; a blanket API-key
prohibition is unsupported. [MCP transport](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports)
and [lifecycle](https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle)
define the JSON-RPC stdio framing/initialization contract without requiring a
particular implementation language. Python stdlib subset is a plausible choice,
not verified compatibility; no dependency/framework addition is implied.

Independently inspected exact binary offsets223392303/227819000/243346850:
rollout default-false plus allow_channels eligibility, protocol/provider/policy/
per-session gates and native MCP-child SID/project injection are present. MCP
config env can overwrite injected values; env alone is no identity authority.
These static facts establish feasibility constraints, not an enabled native mock
route or proof that a connected child is a registered channel. Preserve current
pin distinction from latest public docs. The permitted positive fixed-mock
bootstrap remains UNRESOLVED; no forced rollout, fake cached grant, binary patch,
permission bypass or owner login is authorized. Trace normal public eligibility/
bootstrap call paths source-only before proposing an actual isolated experiment.
Manager should communicate this material constraint to owner; do not substitute
fallback-only success for owner-required Channels-primary completion.

Minimum architecture consistent with existing008: one native-owned MCP stdio
child inside Claude package, selective owned.mcp.json entry, installed invocation,
ordinary native opt-in/consent, bounded same-child local ingress modeled on the
official example. That ingress is an external-to-child bridge, not an invented
native messaging wire or independent daemon. Standard MCP HTTP would lose the
same-child stdio provenance if implemented as an independently running service;
there is no reason to introduce that extra service merely to use another standard.
Concrete ingress location/binding/configuration remains to be specified/reviewed.
Actual parent PID/birth/UID/pin/cwd/profile/SID and existing native metadata must
bind the selected Core target/owner; preserve owned-run original receipt during
endpoint publication and refuse stale child after /clear. No new common API,
activation requirement, store, global census or authentication framework shown.
If later design requires one, report it rather than silently expanding scope.

Keep entire common payload/--from envelope literal in content. Before notification
attempt, definite no-delivery can permit existing verified safe tmux fallback;
after possible write, UNCERTAIN/no retry/fallback is mandatory. Native MCP readiness
alone does not prove native eligibility or safe busy admission. Portable tests can
exercise standard handshake, binding, literal payload, definite no-attempt fallback
and uncertain post-write handling; actual native behavior still needs separately
reviewed permitted fixture/preflight/manager scope. No native/model authorization
or implementation acceptance from this assessment; TASK027 remains source-only,
TASK012/025 acceptance/history untouched.
