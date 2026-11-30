# TASK-027 bounded event acknowledgement preflight review

Reviewer/1: PASS exact82abc54, manifest
`ce34bcc4c04d0ed6e822ab2c936bf2f1bc05ab34527002074847e7163e9c2c75`.
All17 input hashes match exact Git; wheel80d3c51/95runtime hashes unchanged.
All four prior failed bundles match independently recorded byte hashes.

The single exact API-host POST/event_logging/v2/batch route returns fixed200{},
maximum16acks per manager scope. This matches the previously independently
verified source success/ack semantics. It does not change account/policy/model
eligibility or client telemetry switches. Host/query/method restrictions,
Content-Length positive/atmost1MiB, transfer-encoding refusal, complete bounded
read/discard and existing2s socket timeout keep the acknowledgement finite.
No event body or auth/query is retained. The cap is a fixture resource bound,
not a prediction of native batch counts. Exhaustion fails with partial evidence.
Unknown routes/models remain rejected; no forwarding or new product changes.

Independent exact frozen works command:
`uv run --locked pytest ../probes/TASK-027/test_observation_preflight.py --no-cov -o addopts='' -q`
returned37passed in3.98s. Tests cover16ack/17th refusal, no model side effects,
secret omission, wrong host/query/method/length, plus prior TLS/current-screen/
import controls. Executor37exact-image Linux cohort/report and Ruff were read;
container removed/Native0. Reviewer Native/model0. Controller/launcher unchanged.

PASS is for proposed fresh observation-native-result-r4 only under NEW manager
single-run scope referring to this exact manifest. One ordinary explicitopt-in
TUI/oneMAIN/atmostoneknownTITLE/zero workers/timers and other prior bounds remain.
No automatic retry or extra native diagnostics. Known direct finalizer absent;
no task/capability/cleanup or actual delivery/history/ordering acceptance.
