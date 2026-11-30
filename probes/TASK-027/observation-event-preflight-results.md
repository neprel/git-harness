# TASK-027 bounded normal event acknowledgement preflight

Manager authorized preparation only after [source proposal](observation-event-proposal.md)
and [independent source assessment](observation-review/telemetry-assessment.md).
The route was actually observed in r3; its failed bundle remains unchanged.

The fixture now handles only POST api.anthropic.com/api/event_logging/v2/batch,
maximum16 fixed HTTP200{} acknowledgements. Source offsets209050500/209062700/
209066700 show default endpoint, axios success handling and optional accepted_count
fallback to actual batch count; an empty JSON object is a supported response.
This is not a login/policy exemption or event-ingest schema implementation.

Each request requires a positive Content-Length no larger than1MiB, no transfer
encoding and a complete bounded read. Opaque body bytes are discarded, never
parsed or retained. Records contain only fixed kind/method/exact path/time.
Wrong host/query/method, invalid length or exhausted budget stops the fixture.
All model, health, rollout/policy and time bounds remain unchanged; no forwarding,
traffic-disable setting, product/dependency/capability change or automatic retry.

[37macOS checks](observation-event-fakes.log) and
[37exact-image Linux checks](observation-event-fake-linux/fakes.log) pass. New
checks cover16success/17th refusal, zero model side effects, body/auth omission,
wrong host/query/method and zero/negative/invalid/oversized Content-Length.
[Linux report](observation-event-fake-linux/report.json) records Native0/removal;
real Python audit/EOF controls remain. [Ruff](observation-event-lint.log) passes.
Source-inspection containers were unstarted and removed. Native/model invocations
during this preparation0; all four prior bundles are preserved.

New [manifest](observation-manifest.json) SHA256
`ce34bcc4c04d0ed6e822ab2c936bf2f1bc05ab34527002074847e7163e9c2c75`
freezes17 inputs; accepted837f819/wheel80d3c51/95 runtime hashes unchanged.
[Preflight](observation-preflight.md) is returned to the original reviewer before
any NEW manager single-run scope/fresh observation-native-result-r4. No such
execution has occurred. Direct finalizer remains absent/TASK-027 incomplete.
