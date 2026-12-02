# TASK-027 three actual startup GET fixture correction

Preparation only under the manager's exact three-route scope. The actual r6
bundle remains unchanged. No Native/model invocation occurred in this correction.
One driver TUI launch is distinct from Native's internal descendant execs.

[Source proposal](observation-r6-bootstrap-proposal.md) and
[independent source assessment](observation-review/r6-startup-assessment.md)
support the following exact API Host GET fixtures:

| Path | Maximum | Fixed response | Query validation |
| --- | --- | --- | --- |
| /api/claude_cli/bootstrap |2|200 additional_model_options empty array |fixed Haiku model; optional bounded entrypoint; no other/duplicate keys |
| /api/claude_code_penguin_mode |7|200 enabled=false, disabled_reason=preference |none |
| /mcp-registry/v0/servers |1|200 servers empty array, metadata empty object |first-page version=latest/limit=100/default visibility only |

Bootstrap Q fields are nullish; the response adds no model entitlement, account
identity or model/default override. Its entrypoint is metadata. op returns
undefined before initialization; [ordinary startup T](static-observation-r6-interactive-entrypoint.json),
206668300, sets cli for an interactive CLI. The fixture allows omission or one
string up to128 characters, per manager clarification; it does not clone the
resolver or require cli. The [model helper](static-observation-r6-query-model.json),
206430450, strips context-window suffixes; the fixed full Haiku model is unchanged.
The main model/payload response oracle remains strict and separate from metadata.

Fast-mode source reads enabled/reason; preference is normal unavailability,
independent of Channels policy. Its30s prefetch window gives a finite7 ceiling
over180s, not an actual-count promise. The registry's empty first page has no
next cursor, remote URL, server privilege or pagination. These mocks add no
client flags/settings/cache or account grant. No other directory/API is served.

Accepted HTTP records now retain parsed paths only, removing queries as rejected
records already do. Known queries are validated without logging their values.
Wrong host/method/path/query, unknown/duplicate keys, changed model, oversized
entrypoint and exhausted route budgets reject. Existing model/body/policy/health/
metrics/event/time bounds stay unchanged. Current ALLOW is source-valid and is
unchanged; the r6 pending banner is not treated as a lasting policy rejection.

[72macOS checks](observation-adjacent-fakes.log) and
[72exact-image Linux checks](observation-adjacent-fake-linux/fakes.log) pass,
including all three positive/budget cases, optional entrypoint with no retained
metadata, query/host/method negatives and prior strict model/consent tests.
[Linux report](observation-adjacent-fake-linux/report.json) records Native0/removal;
Python audit/EOF controls remain. [Ruff](observation-adjacent-lint.log) passes.
Source-only inspection containers were unstarted and removed.

New [manifest](observation-manifest.json) SHA256
`cc6514605b117a1fb5863a838daa81eda7a9e91c5893b394f6e7a82b89738440`
freezes20 inputs, unchanged837f819/wheel80d3c51/95 runtime files and all seven
prior result bundles. Return the [exact preflight](observation-preflight.md) to
the original reviewer before NEW manager single-run scope/fresh r7 destination.
No new Native scope or delivery/history/cleanup/task acceptance is implied.
Direct automatic finalizer remains absent/TASK-027 assigned and incomplete.
