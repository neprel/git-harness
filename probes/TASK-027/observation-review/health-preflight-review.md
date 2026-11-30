# TASK-027 two-host health preflight review

Reviewer/1: RETURN exacte176c0a/manifestac8ef33d for one fixture matrix defect.
No Native/model execution. Frozen17inputs, unchanged80d3c51 wheel and all three
failed bundle hashes verified. Independent frozen works command
`uv run --locked pytest ../probes/TASK-027/test_observation_preflight.py --no-cov -o addopts='' -q`
returns27passed in2.83s. Existing tests miss the counterexample below.

Independent unstarted exactpin inspection206313300/206314700/206316900 confirms
prod selection, API origin api.anthropic.com and token origin platform.claude.com.
[Source report](reviewer-health-origins-static.json); normal two-fetch function
was independently verified in the previous assessment. Both exact GET mocks,
one-call budgets, private DNS/dual SAN verified TLS and bounded method/path
rejection diagnostics are appropriate. Request/capability/product bounds remain.

## P1 — auth origin accepts an extra legacy HEAD route

observation_fixture.Normal.do_HEAD checks only path, not Host. Verified-TLS
[Independent counterexample](health-host-counterexample.json) sends HEAD / to
platform.claude.com using its actual SAN and Host header: status200, head_count1,
unexpected-request absent. The submitted matrix says the auth origin serves only
its single GET health pair; wrong-host/unknown combinations must reject. The
legacy HEAD handler currently allows this extra successful request instead.

Minimum correction: require the API Host for legacy HEAD, preserving its existing
path and budget. Add the corresponding wrong-host HEAD refusal regression,
refreeze exact inputs and return to original reviewer. Do not add routes, retry
Native or change product behavior. Existing GET matrix/source/TLS assessment
stands; only this exact acceptance gap blocks preflight PASS.

No new manager execution scope yet. Direct finalizer remains known absent;
no task/capability/delivery/history/cleanup acceptance.
