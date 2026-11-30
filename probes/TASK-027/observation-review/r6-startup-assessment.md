# TASK-027 three startup clients and policy assessment

Reviewer/1 independently inspects the same unstarted2.1.295 pin, Native0/removal.
[Three clients](reviewer-r6-response-clients.json),
[bootstrap schema/fast-mode disposition](reviewer-r6-policy-parser.json),
[policy fetch parsing](reviewer-r6-policy-fetch.json),
[actual policy shape](reviewer-r6-policy-shape.json). These are source findings,
not successful actual eligibility or real account assertions.

## Normal minimum responses

Bootstrap223004100/223007900: first-party normal authenticated GET at
/api/claude_cli/bootstrap,5s timeout, params entrypoint/model and native User-Agent.
Q schema fields are all nullish/optional, so fixed200{} is a valid minimal reply.
It adds no model catalog/access/account or grants. Exact query checks should
follow the fresh ordinary entrypoint and explicitly selected model source;
do not invent query values from the stripped diagnostic path. Keep finitecap.

Fast mode208834500/208836800: normal API GET/api/claude_code_penguin_mode,
10s timeout, native eligibility/auth and prefetch-window30s guard. Consumer reads
enabled and optional disabled_reason. A normal Boolean result is sufficient;
for this non-fast-mode scenario a fixed enabled:false/disabled_reason:preference
is valid, or a coordinated positive Boolean fixture is also ordinary. Do not
claim either is a real organization status or alter native flags/cache directly.
No full fast-mode API/schema is needed.

Registry209005200: default legacy client uses GET/mcp-registry/v0/servers with
version=latest,limit=100,visibility source-default list and optional cursor.
200{servers:[],metadata:{}} terminates after one page with no nextCursor. Exact
query matrix should retain the source-defined startup parameters and reject
unrelated routes/query keys. Native feature switch can select alternate BFF path;
do not force it or implement that unobserved API. No MCP server is granted by
an empty registry list; explicit development-server/consent remains unchanged.

These three known source clients can be prepared together as normal fixed local
responses, each with finite cap, existing body/read/time limits and wrong-host/
path/method/query/exhaustion fakes. No wildcard or production backend/emulator.

## Current policy response needs no speculative change

Native parser pJt209894262 calls xe shape209877477: restrictions mapping string
keys to Boolean allowed; compliance_taints array; nullable monitoring_notice;
defaults mapping. Current ALLOW body matches, with allow_channels.allowed:true,
empty taints/defaults, notice:null. Native fetch220938700 parses that body and
reports success; normal positive local policy/eligibility mocks are authorized.
No runtime cache patch/internal flag or actual account claim is needed.

Channel banner234501500 computes jM once through useState, using rm(allow_channels)
cache_miss/route_missing at that time. A waiting banner in the last frame does
not by itself establish final live policy rejection or malformed response. Native
onCacheMiss deny/guard semantics stay intact. Actual r6 only proves two local
policy requests and interrupted consent transition, not final published binding
or channel delivery. Keep the positive body unless new source/evidence requires
a minimal correction; do not infer a need to weaken guards from the banner.

Exactcoherentmatrix/fakes/refreeze/originalreview and NEW managerONEscope before
Native. OneTUI/oneMAIN/atmostoneTITLE/zero-worker bounds and known finalizer gap
remain. No actual delivery/history/task/capability/cleanup acceptance.
