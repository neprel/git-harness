# Channels normal bootstrap and binding: source-only addendum

A source-supported fixed-mock candidate now exists: serve the native client's
normal rollout and policy responses through a private canonical-host HTTPS
fixture. This is not a demonstrated native pass. The remaining decisions are
the concrete child binding/configuration and lifecycle ordering, then protocol/
fixture verification before any separately authorized native run.

Manager clarified that ordinary fixed-mock server responses are permitted test
fixtures. Internal feature overrides, fabricated disk grants, native patches,
borrowed accounts and permission/TLS-verification bypass remain excluded.

## Pinned normal fetch path

All offsets refer to the same verified cfb9dc/2.1.295 binary and UNSTARTED image
inspection. Reports record zero native invocations and completed removal.

| Normal source behavior | Evidence / offsets | Fixture consequence |
| --- | --- | --- |
| Rollout lookup uses the feature client's processed payload before disk/default values |static-bootstrap-protocol.json,208713000 | Supply a normal HTTP response, not an override or hand-written cache |
| Client uses a fixed canonical API host, a public SDK client key and remote evaluation |static-bootstrap-protocol.json,208700900/208708800 | Pointing only the model URL at an HTTP mock is insufficient |
| Stock remote evaluation sends POST JSON to `/api/eval/<public-client-key>` |static-normal-fetch-contract.json,208624000 | Recognize this exact bootstrap route separately from model requests |
| Initialization requires workspace trust and resolved normal authentication headers before fetching |static-bootstrap-protocol.json,208708800 | Preserve native trust/API-key consent; do not impersonate an OAuth account |
| A response with feature objects carrying `value` or `defaultValue` populates the client's rollout map |static-bootstrap-shapes.json,208706000 | A minimal positive rollout response can carry only the required rollout value |
| Global opt-out disables the client; internal environment/config overrides are separate code paths |static-bootstrap-wiring.json,209075700/209077000 | Do not reuse suppress-all-nonessential-traffic mode, or use internal override variables |
| Policy uses authenticated GET with optional ETag and accepts200/304 |static-policy-http.json,220932413; static-policy-wire.json,220937954 | A fresh fixture should return200 JSON; let the client write its own resulting state |
| Policy path is `/api/claude_code/policy_limits`; endpoint follows the selected normal API origin |static-bootstrap-shapes.json,206720950; static-policy-http.json,220936557 | Serve native policy at the canonical fixture origin, not a fake cached verdict |
| Policy parser accepts a restrictions map of boolean allowed values, compliance taints and optional notices/defaults |static-bootstrap-shapes.json,209876800 | A fixed positive policy body is source-supported; negative/unknown cases must still refuse |

Candidate fixed response data, not production configuration or a cached grant:

```json
{"features":{"tengu_harbor":{"defaultValue":true}}}
```

```json
{"restrictions":{"allow_channels":{"allowed":true}},"compliance_taints":[],"monitoring_notice":null,"defaults":{}}
```

This establishes the response shapes from source, not their end-to-end
authentication/eligibility acceptance. In particular, a connected MCP server or
listener-registration notice is not proof that the later eligibility callback
will deliver input. That callback's actual existing-TUI/model context must be
observed under a separately scoped fixed mock.

## Normal HTTPS fixture candidate

The rollout host is canonical rather than simply the model base URL. Use only a
private network-none Linux container with no host profile/mounts. Resolve the
canonical API hostname to its in-container loopback fixture and serve the normal
TLS routes there. Use dummy API-key credentials and an ephemeral test CA/certificate
with the correct hostname. Preserve certificate/hostname verification; do not
set a TLS-rejection bypass. Existing syscall auditing must still prove every
connection is loopback and every HTTP method/path/body is an expected bounded
bootstrap or fixed model request. Reject unexpected endpoints before any reply.

The official [network configuration](https://code.claude.com/docs/en/network-config)
documents standard proxies and `NODE_EXTRA_CA_CERTS` for custom CA trust at
startup. The pinned binary also contains that supported CA path (offsets in
static-policy-fetch.json). Its actual native TLS/bootstrap compatibility remains
unverified. No CA was generated, network/account setting changed, server run or
Claude started in this source phase. Any fixture redirection is confined to the
future private test container, never an owner machine or production account.

## Concrete private binding/configuration proposal

- A managed project `.mcp.json` entry launches the installed guarded Python
  resource as Claude's own stdio MCP child. Preserve all unrelated MCP entries,
  settings/hooks and normal native consent; refuse a conflicting user-owned
  entry. Use the actual launch-folder/verified native discovery, not invented
  ancestor inheritance or a new public Core switch. User native opt-in names
  this development channel; no policy/allowlist setting is changed by configure.
- Complete MCP initialize/initialized before waiting for later native readiness;
  do not deadlock startup by demanding publication before native initialization.
  Neither initialize clientInfo nor the injected SID is ownership authority.
  Verify exact direct native parent PID/birth/UID/binary, actual cwd/profile and
  the existing metadata reader's matching interactive SID. Source shows that
  Native MCP env may be overridden by config, so it cannot replace this check.
- Resolve the exact selected file through the existing owned-run handoff when
  present, otherwise normal configured DIR/FILE at the actual parent's launch
  directory. One registration per folder; no registry, callback receipt file,
  new neutral schema, multiple registration scan or universal activation gate.
- For an existing owned Core run, preserve its complete current RuntimeOwner,
  history origin and original foreground-helper receipt while adding the channel
  endpoint. Do not replace its label/helper or move finalization into the MCP
  child. Native parent exit remains its existing helper's cleanup trigger.
- An ordinary configured native parent needs a channel-specific private scope
  bound to the verified parent/SID/target/profile and the exact MCP child endpoint.
  Capture the registration receipt in memory. A change of parent birth/SID,
  endpoint instance or selected owner must refuse before writing. Do not adopt
  a new SID on /clear from a stale child's environment or an incoming request.
- MCP EOF/disconnect can mean reconfiguration, not native exit. Close that
  endpoint; never treat EOF alone as permission to stop a live parent's workers.
  For direct-mode shutdown, a paired native SessionEnd hook may trigger the
  channel child's captured original receipt, with current scope/endpoint checks.
  Unpaired hooks still grant no authority. The exact native hook/transport-close
  ordering and reconnect behavior need verification before implementation can
  claim direct-mode finalization. No newest-descriptor cleanup or new receipt
  store is proposed.
- Use one child, with MCP stdio as the native wire and a bounded localhost HTTP
  ingress in that same process as in the official example. Serialize writes;
  preserve the whole existing --from JSON envelope as content. A Python stdlib
  subset avoids new dependencies, but real protocol compatibility remains to be
  verified. No generic broker, daemon, reply-tool service or permission relay.
- The channel branch probes only that existing child/native parent and can
  avoid tmux for verified channel mode. Before a write, definite absence can
  leave the accepted tmux branch intact. After any possible write return
  UNCERTAIN; no retry/fallback, even after HTTP success. Do not manufacture an
  accepted receipt. Existing common delivery already supports this routing.
- Keep the accepted read context, original-receipt guards and TASK-025 captured
  `Environment.from_environ` handling. One specific history risk needs a fixture:
  native channel enqueue marks input as meta, while the current Claude decoder
  omits persisted isMeta records. The actual channel transcript serialization
  is not yet observed; do not assume a defect or broaden all meta-message import.
  Verify real channel input/reply persistence before any narrow codec correction.

No product code, dependency, common API, auth setting, host profile or native pin
has changed. Accepted TASK-012/TASK-025 remain intact. Source review should settle
this minimal binding/configuration and the permitted TLS fixture plan; portable
MCP/fake-parent/configuration/uncertainty checks follow before implementation or
native preflight as coordinated by manager. Positive runtime eligibility, idle/
busy/plain-terminal delivery, exact sender payload and lifecycle/history remain
unverified acceptance work, not claims made by this addendum.
