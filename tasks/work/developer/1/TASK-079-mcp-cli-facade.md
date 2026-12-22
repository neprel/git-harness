---
id: TASK-079
title: Project-local MCP server and complete CLI tool facade
priority: 1
estimate_status: agreed
points: 8
worker: developer/1
reviewer: reviewer/2
change: CHANGE-018
specs: ["git-harness/FEATURE-013", "git-harness/FEATURE-001#R1", "git-harness/FEATURE-001#R5", "git-harness/SPEC"]
depends_on: ["TASK-078"]
---
# Objective
Expose all ten operational CLI capabilities through an SDK-backed stdio interface with faithful results and explicit new-window interactive launch.

## Scope
Owner authorizes plain mcp>=2.4,<3/required locked transitives, no extras; use official SDK modern+legacy support, no alternate framework. New mcp command follows Command registry and serves protocol-only stdout. Typed tools cover config/prime/init/check/message/run/sync/watcher/timer/stop, no private hooks/bootstrap/raw exec. Reuse Core or isolated installed CLI children at this external boundary only, avoiding RPC stdin/global cwd/sys.orig_argv collisions. Background worker starts are finite; target-owner lifecycle survives MCP EOF. Non-preview run creates a NEW owned tmux window for normal managed CLI; no existing window keys or fake attachment. Preserve current validation, result/exit/uncertainty, cancellation and recovery; no remote listener or durable job ledger.

## Acceptance criteria
- [ ] Installed server discovery/tool schemas and calls support approved modern/legacy clients through official SDK; unsupported protocol/invalid schema never invokes an operation. Normal CLI help/commands do not start a server.
- [ ] All ten operational tools have meaningful generic/Core controls, exact Unicode/multiline stdin isolation, structured result/exit fidelity, separate protocol/execution errors and no secret/transcript leakage or shell evaluation.
- [ ] MCP watcher/timer start detached with initialized identity; CLI foreground remains separate. Disconnect/cancel never grants unrelated worker/native cleanup or permits replay after possible admission.
- [ ] run creates only a new verified owned tmux window/session as needed, preserves exact target/history/active-owner refusals and native lifecycle, returns honest launch rather than completion, and --print creates no window. Missing tmux is a scoped error; other tools work.
- [ ] SDK/lock/package/licenses/entrypoints and affected real-stdio/owned-process/tmux controls pass without paid inference/owner profile mutation; independent review accepts coherent complete API/lifetime boundary (8points).

## Progress
Ready for independent review at 90268cbc2d9ebb1a21679240d9d36f4a589d710c, ref verification/task-079-mcp-facade (15 task-owned paths atop accepted2259cb56). Official plain mcp2.4.0 plus required locked transitives; no extras. Ten typed public tools execute isolated installed CLI children with frozen startup context/private UTF-8 stdin, faithful exit/results, bounded drained output and no raw execution/private hooks. Official SDK serves modern2026-07-28 and legacy stdio; normal CLI remains lazy. Explicit non-preview run creates only verified private owned tmux windows; EOF/cancel preserves target-owned workers and launched sessions. Project configuration080 remains separate.
Full portable ca629b7f:6990 PASS/22 native deselections, 195.60s. Final affected Darwin45 PASS includes the real tmux opt-in node; isolated Linux ARM64 final45 PASS (network-none, init,2CPU/2GiB/256PIDs, empty fixture profiles) includes that same node. Combined full+affected coverage:5288/6208 branches=85.1804%; total90.43%. Earlier affected529 PASS remains scoped to unchanged Core/adapter behavior. Ruff365/format/requirements PASS. Fresh wheel+sdist offline distribution29/29 PASS includes both installed SDK protocol modes; all113 runtime Python files match final Git and both artifacts. No Native coding-client or owner-profile execution.
Classified/resolved local failures: TEST prime guidance omitted two existing required phrases (restored); ENV initial Linux image lacked tmux (prepared existing tool); PRODUCT legacy-locale CLI stdin changed Unicode (RED control, facade-only -X utf8, GREEN); ENV later Docker control omitted init, causing detached stop failure (same controls45 PASS with init). Guards/deadlines and native environment unchanged. Manager approved the real tmux node's native opt-in;081 now explicitly selects that exact node in both prepared native jobs. All generic SDK/protocol/process/tool and missing-tmux scoped-error controls remain portable.
Mind(developer): recalled NORM001 and existing binding/worker/scoped-fixture notes; refreshed compacted task/mind/role rules without conflict. Captured reusable CLI/SDK process, UTF-8 and container-reaper distinctions in agents/developer/.notes/mcp-cli-process-boundary.md. No protocol engine, new workflow or duplicate result packet.

## Review request
Initial complete-boundary review via review/.unassigned, intended reviewer2. Exact source 90268cbc2d9ebb1a21679240d9d36f4a589d710c; preceding full portable ca629b7f plus final affected controls as scoped above. Inspect ten schemas/CLI fidelity, Unicode/private I/O, protocol/domain errors, actual owned cancellation/EOF and new tmux-window identity/normal exit on both OSes, SDK/license/lock and installed packaging. Both protocol-era controls include actual installed CLI operations; the tmux test uses only owned synthetic Python sessions.
Remaining integrated all-five Native/full CI/85% release/build/publication gates belong to081; project-local MCP client configuration belongs to080. No claim of release acceptance or actual MCP menu UI/native-client coverage. Corrections return directly to original reviewer2; no self-review.

## Review
RETURNED by `reviewer/2` on exact revision `90268cbc2d9ebb1a21679240d9d36f4a589d710c` (`verification/task-079-mcp-facade`, 15 paths atop `2259cb56`, live byte parity verified, `git diff --check` clean, agreed 8-point estimate preserved).

Independent checks on `90268cbc`: `354` affected portable tests (`test_mcp_facade`, `test_mcp_stdio`, `test_interfaces`, `test_cli`, `test_ci_release`, `16.77s`) + real opt-in tmux node (`test_explicit_run_owns_new_windows_and_continues_after_mcp_eof`, `1.46s`), Ruff lint/format (365 files), `report_ci --requirements`, `prime` word count (`197 <= 200`), locked plain `mcp 2.4.0` (no extras), and wheel/sdist byte parity on all 4 modified source files all PASS. Dual-era SDK framing, isolated `-X utf8` CLI execution, output draining/truncation, process-group cancellation, EOF-decoupled worker lifetime, private owned tmux windows, notices, and docs are sound. One concrete `BLOCKER` requires minimal correction before acceptance:

1. **BLOCKER — Self-contradictory published JSON Schema defaults in `watcher` tool (`mcp_server.py:57-73`; AC 1, `FEATURE-013 R2`)**:
   - Reproduced via `Draft202012Validator(prop_schema).is_valid(prop_schema["default"])` across `Facade.interfaces`:
     - `watcher.events` declares `"type": "string"` (`"comma-separated event types"`), yet publishes `"default": ["created", "modified", "deleted", "moved"]` (an array, violating its own `"type": "string"`).
     - `watcher.ignore` declares `"type": "array", "minItems": 1`, yet publishes `"default": []` (empty list, violating its own `"minItems": 1`).
   - Passing either advertised default fails `Facade.call()` with `INVALID_PARAMS`, and strict host tool-schema validators reject schemas whose `default` violates `type`/`minItems`.
   - **Minimum correction**: Format tuple defaults for string-typed properties as comma-separated strings (`"created,modified,deleted,moved"` for `watcher.events`), and omit `"minItems": 1` on `watcher.ignore` (empty list is the documented `FEATURE-001 R6` default; `arguments()` already emits no `--ignore` flags for `[]`; retain `"minItems": 1` for `path` and `config.harness`). Add a unit assertion in `test_mcp_facade.py` verifying `Draft202012Validator.check_schema(schema)` and `Draft202012Validator(prop_schema).is_valid(prop_schema["default"])` across all ten tools, plus calling `watcher` with `ignore: []` and the advertised default `events`.

Return directly to `tasks/review/reviewer/2/` after fixing this schema defect and running affected MCP checks (no need to repeat unaffected Core suites).
- **Mind(reviewer/2)**: Recalled `NORM-001`, `mcp-cli-boundary-review`, `registration-digest-and-run-boundaries`, `worker-termination-cleanup`; no new note needed yet (evaluate at acceptance).

## Decisions
Owner approved exact independent-PASS CHANGE018 packet ddf6436f4e5755f1ea7c51f94f5cb44974529618 on2026-12-22, including SDK/dependency and36-point plan. This assignment grants routine implementation, relevant isolated tests/local task-owned commits and corrections without intermediate approvals. Do not stage peer work, mutate owner profiles, use real inference, install an additional dependency/framework, push/tag/publish or create PRs. Escalate material scope/risk/effort changes under PLANNING; stop after sufficient acceptance. Manager owns remote integration/release. Preserve confirmed source/uncertainty/history/cleanup boundaries.

## Estimation
Developer/1 proposes **8 points**; initial planning **8 points** preserved. Named reviewer: reviewer/2. This is a current remaining-release prerequisite, not product acceptance or retrospective agreement.
Official SDK reuse and isolated installed-CLI children avoid implementing a protocol engine or duplicating Core. Ten typed tools still need faithful result/exit mapping, exact stdin, cancellation/EOF semantics and owned new-window run, plus fresh dependency/package controls. This is one complete API/lifetime boundary; no exact completed general-MCP analogue exists. Partial comparables: TASK-069 (3, narrow stdio handshake/EOF) and TASK-066 (8, ownership/lifecycle across shared Core). Integration breadth justifies8 rather than treating this as ten trivial wrappers.
Mind(developer estimation): recalled NORM001, saved-config-runtime-identity, worker-termination-cleanup and native-oracle-contract using focused rg/semtools retrieval; capture none (sizing approved scope, no new reusable technical finding).
Reviewer/2 agrees **8 points** (initial 8 preserved). Adopting official `mcp>=2.4,<3` dual-era stdio framing, ten typed operational tools with isolated installed-CLI I/O/stdin/exit fidelity, EOF-decoupled worker lifecycles, and explicit new owned tmux window `run` forms a coherent first-of-kind external API boundary matching `TASK-066`/`TASK-073` (8) and exceeding `TASK-069` (3). Mind(reviewer/2): reused NORM-001, `mcp-cli-boundary-review`, `worker-termination-cleanup`; capture none.
