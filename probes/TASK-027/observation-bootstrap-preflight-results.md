# TASK-027 coherent settings and optional metrics fixture

Preparation only under the manager's exact settings/metrics matrix scope. No
Native/model execution occurred. Actual r5 settings refusal and all six prior
result bundles remain unchanged; metrics requests are source-known potential
traffic, not observed r5 requests.

## Settings absence

[Normal endpoint/disposition](static-observation-settings-disposition.json) at
223209500..223215500 accepts404 as successful none_configured with empty settings
and no retry. [Poll constant](static-observation-settings-poll.json),223200550,
defines Ye=3600000; [actual poller call](static-observation-settings-poll-interval.json),
223231900, passes Ye to FFn. One exact API GET within180s is a finite ceiling
consistent with ordinary startup/no-retry/hour polling, not a universal census.
The fixture retains404{} but records expected settings_absent rather than a
fatal unexpected marker. No settings payload/checksum/cache/grant is fabricated.

## Adjacent optional metrics

The [independent bounded source assessment](observation-review/metrics-assessment.md)
traces ordinary startup after remote settings settle into telemetry initialization.
[Own initializer](static-observation-metrics-startup-call.json),240383724, adds
the periodic exporter only through native conditions. [Native guard](static-observation-metrics-default-interval.json),
240366600, checks GU/customer/j6e; [exporter guards](static-observation-metrics-guards.json)
also preserve trust, auth, dispatch-host and principal checks. No guard is forced.

[Boolean client](static-observation-metrics-client.json),227978700, reads
metrics_logging_enabled from exact API organizations/metrics_enabled; its memo is
one hour. [rGo and POST handling](static-observation-metrics-guards.json) confirm
API-key/OAuth guards and successful axios POST acknowledgement with no response
schema. Bt clamps the periodic reader to300000..3600000ms per the independent
source assessment; no ordinary period expires within180s, but shutdown flush
can occur. GET0..1/POST0..2 are finite fixture ceilings, not actual-count promises.

| Method | API exact path | Limit | Fixed response |
| --- | --- | --- | --- |
| GET | /api/claude_code/settings |1|404{} normal absence |
| GET | /api/claude_code/organizations/metrics_enabled |0..1|200 Boolean true |
| POST | /api/claude_code/metrics |0..2|200{} opaque acknowledgement |

The metrics Boolean is a local synthetic response, not a claim about an actual
organization. It avoids inventing an opt-out to suppress exports. Both metrics
routes are optional; no Native flag, cache, profile or account is changed to
exercise them. Other gated preference/skills/Grove APIs remain unimplemented.
Wrong host/path/query/method and exhausted budgets fail. POST metrics reuses the
existing positive Content-Length<=1MiB/complete read/discard without event or
metric schema/body/auth retention. Model/health/policy/event/time bounds stay.

## Verification and exact gate

[55macOS checks](observation-bootstrap-fakes.log) and
[55exact-image Linux checks](observation-bootstrap-fake-linux/fakes.log) pass.
They cover normal404 without unexpected marker then exhaustion, both optional
metrics routes and exhaustion, wrong hosts/queries/paths/methods, body/auth
omission and invalid/oversized length for both opaque POST routes. Earlier
43settings-only cohorts remain separate. [Linux report](observation-bootstrap-fake-linux/report.json)
records Native0/removal; Python audit/EOF controls remain. [Ruff](observation-bootstrap-lint.log)
passes. Source-only inspection containers were unstarted and removed.

New [manifest](observation-manifest.json) SHA256
`be6d30b9316fae79be7aee18b38931c398a1dc8ca1765bbb07fa305f43f22d5d`
freezes20 inputs, unchanged837f819/wheel80d3c51/95 runtime files. Return the
[exact preflight](observation-preflight.md) to the original reviewer before NEW
manager single-run scope/fresh observation-native-result-r6. No new Native scope
is implied. Direct finalizer remains absent/TASK-027 assigned and incomplete.
