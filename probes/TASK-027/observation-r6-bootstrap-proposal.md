# TASK-027 three actual startup GETs and policy contract

Historical source proposal; manager subsequently authorized exact preparation.
See observation-adjacent-preflight-results.md. No Native scope is implied. Actual r6 bundle
is preserved inedab5a1. One TUI was launched by the driver; the syscall trace
also includes native-binary exec attempts in Native's own descendants. Do not
relabel one TUI launch as a census of all internal exec attempts.

## Existing policy body is supported

[Policy schema](static-observation-r6-bootstrap-policy-schema.json),209876700,
requires a restrictions record of allowed Booleans; compliance_taints/defaults
and monitoring_notice match the existing ALLOW. The same report209901300 shows
mJt reading restrictions.allow_channels.allowed directly when present. Existing
positive mock body is correct and stays unchanged. [Banner predicate](static-observation-r6-policy-contract.json),
234501500, reflects cache_miss/route_missing through rm; the last transient frame
does not establish a malformed reply or permanent denial. Do not patch the Native
policy cache, feature flags, real organization or product to make it disappear.

## Minimum proposed exact API GET matrix

[Client response handling](static-observation-r6-adjacent-responses.json) and
[bootstrap schema/parameters](static-observation-r6-response-schemas.json):

| Path | Fixed response | Proposed cap | Normal query |
| --- | --- | --- | --- |
| /api/claude_cli/bootstrap |200 additional_model_options empty array |2|optional bounded entrypoint and fixed Haiku model |
| /api/claude_code_penguin_mode |200 enabled=false, disabled_reason=preference |7|none |
| /mcp-registry/v0/servers |200 servers empty array, metadata empty object |1|first-page version=latest, limit=100, default visibility list |

Bootstrap Q fields are nullish; the empty catalog adds no model entitlement,
organization identity/default or client settings. ot sends only entrypoint and
model. The query validates the fixed model and optional bounded entrypoint metadata,
with no unknown/duplicate keys accepted; entrypoint presence/value is not a gate. Native entrypoint/model query values
were not retained in r6; source supports this proposed normal query validation, not a
recovered request log.

Penguin is fast-mode availability, not Channels policy. The native handler reads
enabled and disabled_reason; preference is an ordinary disabled reason. Its30s
prefetch window supports a finite7-call ceiling over180s, not a promise of actual
calls. No client fast-mode setting or guard is forced by the fixture.

Registry BL builds a first-page query and ends when metadata.nextCursor is absent.
An empty result has no remote server, allowlist entry or continuation. Validate
the source default visibility commercial,gsuite,enterprise,health; do not allow
arbitrary queries/cursors/pagination. Other directory endpoints remain rejected.

All three require the API Host. Accepted event records must store parsed path
only, omitting queries just as rejected diagnostics already do. Other paths,
hosts, methods, query variations and exhausted budgets fail. Existing body,
model, bootstrap and time bounds stay. Normal positive policy/eligibility mocks
are allowed; no real account/internal flag/cache edit or wildcard service.

Manager coordination and original independent source assessment precede the
minimum matrix implementation, synthetic checks, exact refreeze/review and NEW
manager single-run scope. No extra Native/model invocation occurred here.
