# Selected bounded Channels startup — implementation submission

Developer/1, TASK-028, 2026-12-03. Manager explicitly selected and authorized
implementation after proposal821341a5; a further proposal round is superseded.
This is a local finite implementation policy, not a new public requirement or
a claim about the last hosted failure. Original source review is next.

Only runtime change: `channel_server.serve` gives normal wire.ready an explicit
2*DEFAULT30 overall cap, then gives capture/publication one fresh DEFAULT15.
The original absolute deadline plus DEFAULT clamps total logical startup to45.
Readiness is checked against its cap after the wait returns, so a late resumed
worker cannot bypass expiry. If EOF/cancellation already set stopped, it returns
before constructing Ingress or capturing the parent. Retried capture/publication
consume one decreasing budget; they never refresh it.

The readiness cap is an explicit chosen limit, NOT a derivation covering every
consume-legal handshake. The independently reproduced initialize14/output8/
initialized32 sequence remains valid to consume but refused by service at30.
That limitation is tested and retained. No75-second/worst-case inflation or new
scheduler.45 is a logical operation cap, not an exact scheduling/teardown SLA.

`channel_wire` bytes, main, transport input/output/partial-frame budgets,
initialization ordering, shutdown/join, ownership, actual opt-in/Native checks,
publication retries, HTTP serving, cleanup authority and all other modules remain
unchanged. EOF never authorizes parent cleanup. Before actual initialized there
are no Ingress/parent/capture/publication queries. No Native input, parent parser,
helper, dependency, profile, version pin, workflow or fixture change.

Trace: FEATURE-008 R1 normal Channels opt-in and actual session verification,
R2 fail-closed uncertainty/MCP child lifecycle; existing DEFAULT finite operation
budget. Manager's selected explicit30+15/TOTAL45 local policy retains all these
requirements. The source mismatch964a9576 supports separating publication from
handshake consumption; neither it nor45-second test onboarding proves a Native
consent delay or the hosted failure's cause. Native capture/refusal timing from
the last actual remains unavailable.

Verification from works/:

- `uv run --locked pytest -o addopts= -q tests/unit/test_claude_channel_startup_budget.py tests/unit/test_claude_channel.py tests/unit/test_claude_timeout_projection.py`:137 PASS,2.95s.
- `uv run --locked pytest`:4448 PASS,18 Native deselected,61 warnings,125.36s,90.90% coverage.
- Ruff check and format check of both changed/new Python files PASS.
- `uv run --locked python scripts/check_native_acceptance.py`: complete true.
- `uv run --locked python scripts/lint_workflows.py`: PASS, exit0.
- `uv run --locked python ../probes/TASK-028/check_claude_channel_startup_source.py`: [whole-server AST and unchanged wire/source boundaries](claude-channel-startup-source.json) PASS. Reverse only the selected initial budget, absolute cap, cancellation/ready expiry checks and fresh clamped publication budget: complete original server AST restored. No other runtime/workflow/native fixture/support change against821341a5.

The19 new cases cover actual valid initialized at0/14/20/29, metadata delay,
no query before ready, late ready30/31/32/100, scheduling oversleep, distinct
capture/publication retry exhaustion, EOF/cancellation racing ready, absolute45
clamp after worker pause, actual consume with delayed bounded initialize output,
and actual main's EOF/initialized-EOF/invalid/failed exits plus unchanged join.
The main tests control thread scheduling and transports, while executing actual
main and cancelled serve; existing real-pipe/ingress tests retain transport and
publication coverage. No Native or real process/socket query in these new cases.
Initial four new main tests hit pytest's synthetic stdout lacking fileno; their
descriptor fixture was corrected. This was a test fixture error, not a runtime
change or acceptance failure. Final focused/full results above include them.

`uv build` produced fresh wheel/sdist. All111 runtime source files match the
wheel exactly: [digests and package check result](claude-channel-startup-distribution.json).
The first direct verifier invocation refused the shared dist directory because
it also contains historical0.1.0 artifacts. They remain untouched. The unchanged
verifier is run in a disposable works snapshot containing exact fresh1.0.0
artifacts and exact tests/script/pyproject: all29 checks PASS. No owner configuration is used.
Fresh wheel67427badbc25e2c56625e9bb5be2ed63a087288d7787648d70133daba3d27362;
sdist52754378373496c1b7d8b17b5631768fee59d8141989285e57b2cc0b1d22b156.
For reproduction, build in a fresh checkout/snapshot, or copy the exact current
verifier/pyproject/tests and these two artifacts into a disposable works/ tree
before running the unchanged verifier from that works/ directory.

Timeout projection0bb31ff1 remains independently SOURCE ACCEPTED098e91e5;
current source includes that accepted test-only addition,18 numeric/34 boolean
stdout schema. Its acceptance does not reconstruct the old command/cause.
The earlier in-memory proposal probe and its initial ordinary listener/mock
incident remain recorded in821341a5; neither is a Native result. Historical
startup/proposal probes target their recorded immutable revisions, not this
new implementation. No old actual collector is rerun.

Submit this coherent source to original reviewer/1 before manager may select
ONE actual Mac Claude3 validation. No developer push, dispatch, local Native,
new hosted run, actual compatibility or task acceptance. Last actual three FAIL
and four accepted component passes remain; TASK-028 WORK/TASK-016 held/shared
cycle gated on actual Claude. Root LICENSEfac6/owner and peer changes preserved.
