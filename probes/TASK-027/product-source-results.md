# TASK-027 Claude Channels product source checkpoint

Source commit `802ee42`; developer/1, 2026-11-30. This is a source/portable
checkpoint for original reviewer assessment, not TASK-027 completion or native
support acceptance. Manager source scope is recorded in the assigned task.

## Result and exact validation

| Check | Result | Evidence |
| --- | --- | --- |
| macOS15.7.5 ARM / Python3.13 portable suite | 2714 passed;9 native tests excluded;4 existing forkpty deprecation warnings | [full](product-full-optin.log) |
| Product branch coverage | 3823/4486 =85.22068658047259%; combined measure90.58% | [coverage](product-coverage-optin.json) |
| Focused product/Core/lifecycle/history/config/package-source regressions | 180 passed | [focused](product-focused-optin.log) |
| Ruff lint/format | pass;241 files formatted | [lint](product-lint.log) |
| Standard distribution verifier | 29 checks pass | [distribution](product-package-optin/distribution.log) |
| Clean installed wheel | 180 portable regressions pass;8 unregistered unit-marker warnings from isolated `-c /dev/null` | [wheel](product-package-optin/clean-wheel-2.log) |
| Source/wheel/sdist Python and TypeScript bytes | all95 files equal | [manifest and hashes](product-package-optin/package-report.json) |
| Requirement map | `scripts/report_ci.py --requirements` passes | updated `works/docs/testing.md` |

Artifacts: `works/dist/task027-optin/`.
Wheel SHA256 `727975273e75853d8361614898bedb266516f052ddb9066b00ea15747f76977d`;
sdist SHA256 `d56f85ee1c193db42d98ae14504a89f8ccc54f80a2aba5e21817839957a098e8`.
No publish, push or tag. Root owner AGENTS.md/LICENSE are excluded from the commit.

Reproduce from `works/` with the existing uv environment:

```sh
uv run pytest
uv run coverage json -o ../probes/TASK-027/reproduced-coverage.json
uv run ruff check src tests scripts
uv run ruff format --check src tests scripts
uv run python scripts/report_ci.py --requirements
```

Build/package reproduction is in [product-package-optin-check.py](product-package-optin-check.py)
and [build log](product-build-optin.log). It stages the unchanged distribution
verifier in a temporary works directory, uses a clean installed wheel and checks
exact runtime bytes. Its output directory must be new before replay; do not
overwrite retained evidence. All commands are Python/product tests, not Claude.

## Implemented source boundary

- Claude-only `channel_wire.py` provides bounded strict JSON-RPC NDJSON,
  initialize/initialized legacy negotiation, ping/unknown requests, serialized
  nonblocking stdout writes and startup/partial-frame deadlines. A failed write
  poisons further channel output. No transport reply claims native admission.
- `channel_binding.py` reads the actual direct parent's PID/birth/UID/cwd and
  environment, explicit development-channel selection and pinned native metadata.
  Child config environment cannot choose the parent profile/target. Revalidation
  refuses changed parent/SID/profile/selection. Native observations are real
  product calls; portable tests replace their OS/native boundaries explicitly.
- `channel_server.py` is one MCP-owned child with one serialized bounded loopback
  ingress. Its endpoint carries child birth and instance identity. Publication
  uses existing Core registration and the existing `url` field. An owned run
  must already have its helper registration; endpoint publication preserves its
  exact owner/history context and original foreground receipt. Ordinary explicit
  native mode can register only its captured parent/SID/target. HTTP never causes
  another native launch. Startup waits boundedly for native PID publication.
- `channel.py` verifies parent, child, current selected owner and endpoint, then
  uses the local ingress. Before-write refusals permit existing fallback. Possible
  write, partial write, response loss, malformed response or post-dispatch error
  stays UNCERTAIN without retry/fallback. HTTP includes total IO deadlines.
  Busy queueing is refused; readiness is not eligibility or native admission.
- Existing managed adapter routes to Channels first when its child is verified.
  Old owned tmux probing/recognition stays intact. The existing helper, hooks,
  history codec and captured Environment behavior are unchanged.
- Selective `.mcp.json` installation uses the existing installed-version/origin/
  digest guard, preserves other entries, upgrades an owned command, refuses user
  conflicts and supports dry-run/idempotence. No consent/policy/TLS setting is
  installed. No capability declaration, common API/schema or dependency changed.

The two Pi test-infrastructure assertions now expect95 runtime files instead of
91 because the four Claude modules join the current package. No Pi runtime code
or native behavior changed; exact per-file hashes remain checked.

## Preserved failures and remaining boundaries

[Initial full run](product-full-initial.log) had2686 passes and one stale91-file
test failure. [Corrected functional run](product-full-final.log) passed2690 but
its separate true-branch count was only84.704830% (combined coverage alone was
insufficient); [coverage](product-coverage-before-negatives.json) is preserved.
Added requirement-relevant malformed endpoint/MCP, stale scope, unsupported mode,
pre-write, partial-write and lost-response cases. [Next run](product-full-verified.log)
passes2708/85.196780% branches. Actual-parent opt-in refusal then required the
final2714/85.220687% cohort and new artifacts. Earlier focused/build/package logs
and artifacts remain separate. Early unit fixture import/positional-owner errors
were corrected before the full checks; no product result was inferred from them.

No Claude, native SDK, model, account or host native profile was executed or
changed. The installed-child test ends before initialized, so it exercises the
guard/stdio handshake without parent capture. Source inspector reports read the
same exact binary only in UNSTARTED containers; all reports confirm removal and
zero native invocations. No proprietary source or fixture keys are checked in.

Automatic owned-run opt-in is still pending the concrete selection decision:
the source-verified ancestor project merge ends at original cwd, but local and
managed entries can override a same-named project server. An owned cwd entry is
not enough to infer effective selection. Native-source reports include
`static-mcp-project-reader.json`, `static-project-root-functions.json`,
`static-mcp-scope-imports.json` and `static-mcp-local-config-readers.json`.
The task records the exact issue. Manager subsequently deferred automatic flag
work: unconditional Core-run enablement is not required. Stop that exploration;
do not clone native policy/config resolution or inject explicit config. Focus
the existing user-launched, explicitly enabled configured TUI. Core-run keeps
its accepted argv/fallback and has no automatic Channels enablement claim.

Direct native SessionEnd/MCP EOF pairing/order, actual rollout/policy eligibility,
native busy behavior, native compatibility/delivery and persisted `isMeta`
transcript behavior remain unproved. EOF closes only the child ingress; it does
not clean live-parent workers or adopt another receipt. No codec change or whole
mode capability claim is made. Original source review precedes separately reviewed
native preflight and a new manager execution scope. TASK-018 remains open.
