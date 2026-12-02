# TASK-027 source-only event acknowledgement proposal

Historical preparation proposal; the manager subsequently authorized its exact
preparation scope. See observation-event-preflight-results.md for implementation
and checks. This file does not authorize Native execution.
Actual r3 recorded POST /api/event_logging/v2/batch404 before Core/model work;
the original bundle is preserved in6712f01.

Exact retained pin2.1.295/cfb9dc13 source inspected without starting the image:

- [Endpoint/client](static-observation-event-client.json),209050500: defaults to
  https://api.anthropic.com plus /api/event_logging/v2/batch. Native batching may
  issue separate posts during onboarding, turn processing and shutdown.
- [Send path](static-observation-event-send.json),209062700: axios POST; a
  successful response calls logSuccess and B0 with response data/event count.
- [Response handling](static-observation-event-ack.json),209066700: B0 uses a
  validated optional accepted_count, bounded by actual count; when absent it
  uses the actual event count. Thus fixed HTTP200 with an empty JSON object is
  supported. No full event-ingest response schema is needed.

Propose one exact mock: POST api.anthropic.com/api/event_logging/v2/batch,
maximum16 local acknowledgements, fixed200{}. This finite cap allows separate
onboarding/turn/shutdown batches; it is a test ceiling, not a measured native
request count. Keep the existing one-MAIN/one-TITLE, other bootstrap and time
bounds unchanged. Wrong host/path/query, exhausted budget or unknown protocol
still rejects. Each request must have Content-Length1..1MiB and a complete body;
read and discard bytes without recording/parsing the event schema, credentials
or event data. Retain only kind/method/exact path/time/counter, no body/auth/query.

No forwarding, account/grant, telemetry/privacy switch, internal override,
product change or new dependency. Preserve all four existing result bundles.
Manager coordination is required before this matrix correction is implemented;
synthetic boundary checks, refrozen exact inputs and original reviewer assessment
must precede any new manager single-run authorization. No extra Native/model
invocation occurred during this source assessment.
