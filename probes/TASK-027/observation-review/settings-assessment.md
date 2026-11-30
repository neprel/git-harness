# TASK-027 ordinary absent-settings fixture assessment

Reviewer/1 independently inspects pinned2.1.295 without starting the image.
[Settings client](reviewer-settings-client.json),
[normal response/disposition](reviewer-settings-response.json) retain hash/offset
metadata/removal/Native0. Reproduce source spans223201900,223209700,223212300.

Endpoint is normal API origin/api/claude_code/settings. validateStatus accepts
200/204/304/404;204/404 directly yield success/emptysettings/none_configured,
and ct returns successful results without error retry. Thus preserving a fixed
404{} on this exact GET, recording a known-negative route counter rather than
unexpected-request, is sufficient. It avoids manufacturing remote policy,
checksum/cache or entitlement. No full settings response schema or Core automatic
opt-in/config resolver is needed. Unknown routes still fail. Include exact API
Host/path and query/method/budget negatives in the frozen correction.

The source includes prefetch and background loading, so a fixture cap is a finite
observation limit rather than a universal native count. Bound it within existing
180s (a few requests are sufficient preparation scope), record each actual call
and fail on exhaustion. Source success does not warrant automatic case retry.
Exact chosen cap and source-supported polling/reload timing belong in preflight.

## Adjacent startup path scan

[Adjacent paths](reviewer-startup-adjacent-paths.json) and
[metrics response](reviewer-adjacent-metrics-ack.json) were inspected together:
- API GET/organizations/metrics_enabled checks boolean metrics_logging_enabled.
  Trust/auth/principal guards apply. Metrics exporter may POST/api/claude_code/metrics
  after that check; successful axios result suffices, no body schema is read.
- Notification preferences GET/api/claude_code/notification/preferences has a
  native auth guard; skills GET/api/claude_code/skills has a rollout gate.
- Account Grove settings are separately gated; no reason to emulate that API.

These are source-known potential requests, not observed r5 traffic or mandatory
new mocks. Do not create broad enterprise/account endpoints or force flags to
exercise them. If coordination elects to batch a minimal metrics pair, specify
normal response semantics and finite budgets first; do not invent a telemetry
opt-out merely to suppress requests. Existing policy/eval/health/event fixtures
already cover their observed traffic. Current scope can remain the one known
absent-settings response while preparation records adjacent findings explicitly.

No native execution/new matrix acceptance here. Exactreview/refreeze/NEWmanager
single scope before further Native. Actualr5 development transition/readiness is
still unproved; direct finalizer/task/capability/cleanup acceptance remains open.
