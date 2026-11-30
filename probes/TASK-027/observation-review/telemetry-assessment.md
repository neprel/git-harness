# TASK-027 minimum local telemetry acknowledgement assessment

Reviewer/1 independently inspected pinned2.1.295 bytes without starting its
container. Reports retain offsets/hash/removal/Native0, not binary source:
[endpoint/exporter](reviewer-telemetry-semantics.json),
[POST/success handling](reviewer-telemetry-response-static.json),
[ack interpretation](reviewer-telemetry-ack-static.json).
Reproduce with inspect-pinned-source.py from works: --at209050700,
--at209063100, --at209068500 (span2600/3000/1600 respectively).

The ordinary exporter defaults to API origin plus /api/event_logging/v2/batch,
POSTs its event batch, and logs successful responses. Its acknowledgement reader
accepts an optional nonnegative accepted_count; absent or invalid shape falls
back to the submitted event count. A fixed local200 JSON{} is therefore adequate
normal success. No login, policy or model entitlement response is involved.
Do not force401/authrefresh or modify client telemetry/rollout switches.

The actual r3 method/path is recorded, unlike r2. A single exact API Host +POST
path fixture entry with fixed200{} is source-supported. Keep existing HTTP body
limit and bounded reads. No full telemetry schema or body/header retention is
needed for this disposable synthetic observation; count method/path only.
Other hosts/paths and unknown model calls remain refused. No proxy forwarding.

A small finite cap (for example four successful batches across startup/turn/exit)
is acceptable as an observation resource bound, not a claim that Native emits
exactly that many. Exceeding it must fail with partial evidence, without automatic
retry. Exact cap and negative wrong-host/path/exhaustion tests belong in the
corrected frozen preflight. Existing oneTUI/oneMAIN/atmostoneTITLE/zero-worker
limits remain. New reviewer preflight and separate manager single scope precede
any further Native. No product change or whole-task/cleanup acceptance; direct
automatic finalizer remains known absent.
