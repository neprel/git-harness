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
- [x] Installed server discovery/tool schemas and calls support approved modern/legacy clients through official SDK; unsupported protocol/invalid schema never invokes an operation. Normal CLI help/commands do not start a server.
- [x] All ten operational tools have meaningful generic/Core controls, exact Unicode/multiline stdin isolation, structured result/exit fidelity, separate protocol/execution errors and no secret/transcript leakage or shell evaluation.
- [x] MCP watcher/timer start detached with initialized identity; CLI foreground remains separate. Disconnect/cancel never grants unrelated worker/native cleanup or permits replay after possible admission.
- [x] run creates only a new verified owned tmux window/session as needed, preserves exact target/history/active-owner refusals and native lifecycle, returns honest launch rather than completion, and --print creates no window. Missing tmux is a scoped error; other tools work.
- [x] SDK/lock/package/licenses/entrypoints and affected real-stdio/owned-process/tmux controls pass without paid inference/owner profile mutation; independent review accepts coherent complete API/lifetime boundary (8points).

## Progress
Correction ready at f20fb2733c4625da861528a3ef4f673d1afc0268 atop reviewed90268cbc (exact two net paths: mcp_server.py and test_mcp_facade.py). TEST/API schema blocker reproduced with two RED regressions, then corrected: string tuple defaults use comma-separated CLI text; watcher.ignore permits its documented empty list, while path/config.harness retain minItems1. All ten schemas pass check_schema and every advertised property default validates; watcher call with empty ignore/default events reaches the isolated executor with exact CLI flags.
Affected MCP portable suites:46 PASS/1 existing native deselection (9.24s); Ruff lint/format two files PASS. Fresh offline wheel+sdist distribution29/29 PASS, all113 runtime Python files byte-identical to final Git and both artifacts. Unchanged SDK/lifetime/tmux/coverage/CLI checks remain source-scoped to the independently reviewed90268cbc baseline below; no repeat Native control or workflow/config080 expansion.
Mind(developer correction): recalled the existing MCP boundary note and NORM001; captured the argparse-default/schema-type distinction in the same role note. No new dependency, execution behavior, guard or protocol engine.

## Review request
Direct affected correction return to original reviewer2 under TASK-079 AC1/FEATURE-013 R2. Review exact two-path net correction f20fb2733c4625da861528a3ef4f673d1afc0268 vs90268cbc, new all-tool schema/default validation and accepted empty-ignore/default-events call; fresh packaging matches. Both concrete advertised-default inconsistencies are corrected; preserve existing review/estimate and independent baseline. Integrated gates remain081 and project-local config080 is separate. No self-review or release claim.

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

**Correction re-verification — ACCEPTED** by `reviewer/2` on exact revision `f20fb2733c4625da861528a3ef4f673d1afc0268` (`verification/task-079-mcp-facade`; 2 net paths atop `90268cbc`, 15 total atop `2259cb56`; disk + rebuilt `1.0.6` wheel/sdist byte parity verified; `git diff --check 90268cbc..f20fb273` clean; agreed 8-point estimate preserved).

- **Affected schema fix verified**: `mcp_server.py:67-76` removes `minItems: 1` only for `watcher.ignore` (retaining `minItems: 1` on `watcher.path` and `config.harness`) and serializes tuple defaults on string-typed properties as comma-separated text (`"created,modified,deleted,moved"` for `watcher.events`). `test_mcp_facade.py:20-47` adds all-tool `Draft202012Validator.check_schema` + advertised-default validation and actual `watcher` call with `ignore: []` and default `events`.
- **Independent checks on `f20fb273`**: Independent `Draft202012Validator` audit passed across all 10 tool schemas and all advertised property defaults; `uv run pytest --no-cov tests/unit/test_mcp_facade.py tests/integration/test_mcp_stdio.py` passed (`46 passed, 1 deselected in 8.45s`); `uv run ruff check` and `ruff format --check` passed on both modified files. Reused accepted `90268cbc` checks (`354` affected portable tests, real opt-in tmux node, `report_ci --requirements`, `prime` 197w, plain `mcp 2.4.0` lock, notices, docs) and developer's fresh offline `verify_distribution` (`29/29 PASS`) proportionally.
- **Findings**: Zero `BLOCKER`, zero `DEBT`, zero `SUGGESTION`. Project-local five-client MCP config (`TASK-080`) and integrated Native/CI/release qualification (`TASK-081`) remain separate.
- **Mind(reviewer/2)**: Reused `NORM-001` and `mcp-cli-boundary-review`; no new note needed.

## Decisions
Owner approved exact independent-PASS CHANGE018 packet ddf6436f4e5755f1ea7c51f94f5cb44974529618 on2026-12-22, including SDK/dependency and36-point plan. This assignment grants routine implementation, relevant isolated tests/local task-owned commits and corrections without intermediate approvals. Do not stage peer work, mutate owner profiles, use real inference, install an additional dependency/framework, push/tag/publish or create PRs. Escalate material scope/risk/effort changes under PLANNING; stop after sufficient acceptance. Manager owns remote integration/release. Preserve confirmed source/uncertainty/history/cleanup boundaries.

## Estimation
Developer/1 proposes **8 points**; initial planning **8 points** preserved. Named reviewer: reviewer/2. This is a current remaining-release prerequisite, not product acceptance or retrospective agreement.
Official SDK reuse and isolated installed-CLI children avoid implementing a protocol engine or duplicating Core. Ten typed tools still need faithful result/exit mapping, exact stdin, cancellation/EOF semantics and owned new-window run, plus fresh dependency/package controls. This is one complete API/lifetime boundary; no exact completed general-MCP analogue exists. Partial comparables: TASK-069 (3, narrow stdio handshake/EOF) and TASK-066 (8, ownership/lifecycle across shared Core). Integration breadth justifies8 rather than treating this as ten trivial wrappers.
Mind(developer estimation): recalled NORM001, saved-config-runtime-identity, worker-termination-cleanup and native-oracle-contract using focused rg/semtools retrieval; capture none (sizing approved scope, no new reusable technical finding).
Reviewer/2 agrees **8 points** (initial 8 preserved). Adopting official `mcp>=2.4,<3` dual-era stdio framing, ten typed operational tools with isolated installed-CLI I/O/stdin/exit fidelity, EOF-decoupled worker lifecycles, and explicit new owned tmux window `run` forms a coherent first-of-kind external API boundary matching `TASK-066`/`TASK-073` (8) and exceeding `TASK-069` (3). Mind(reviewer/2): reused NORM-001, `mcp-cli-boundary-review`, `worker-termination-cleanup`; capture none.

Manager closure (2026-12-22): accepted exactf20fb273 after affected schema correction review; all component AC satisfied, agreed8 preserved, zero remaining findings/debt. Real representative client qualification and final CI/release remain080/081; SDK/schema controls do not imply client integration.080 dependency satisfied. Mind(manager): reused protocol/schema/lifecycle findings; no new reusable lesson.
