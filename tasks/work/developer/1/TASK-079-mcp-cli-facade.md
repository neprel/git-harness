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
Current source ec772df09e35da57caa41001778cc731409452b4, ref verification/task-079-mcp-facade (14 task-owned paths atop accepted2259cb56). Authorized plain official mcp2.4.0 and required locked transitives installed, no extras. SDK dual-era stdio runner serves ten schema-validated public CLI tools with isolated installed subprocess I/O; interactive run creates only private owned tmux windows, with captured environment/native identity cleanup and starting-vs-registered outcomes. Config080 remains separate.
Darwin affected529 PASS and final MCP boundary43 PASS include both real SDK protocol modes, private Unicode stdin, exact exits, schema/version refusal before execution, bounded output, cancellation/EOF worker lifetime and real owned tmux normal exit after EOF. Fresh offline distribution29/29 PASS includes installed-wheel/sdist modern+legacy discovery/prime; full portable/coverage gate running (one failure not yet attributed until final output). Ruff365/format/requirements previousPASS; final checks pending source qualification.
Linux approved isolated SDK image provisioned locked dependencies; runtime network-none controls269 PASS plus1 ENVIRONMENT prerequisite failure: existing Python-only control image has no tmux. No Native coding-client execution. Next install the already-approved tmux tool using existing foundation setup and rerun the dependent control. Verification-route question: normal portable jobs do not uniformly prepare this optional external tool; propose existing native opt-in marker for the actual tmux node and explicit081 execution in existing prepared native jobs, retaining all generic stdio/process/tool checks in portable. No marker/workflow change made pending manager disposition.
Mind(developer): recalled NORM001, saved-config-runtime-identity, worker-termination-cleanup and scoped native-fixture approval; official SDK/PyPI and installed2.4 source confirm constructor callbacks/dual-era serving. Capture evaluation pending final lifetime/compatibility result, no new protocol implementation or source snapshot.

## Review request
Initial submission to review/.unassigned with exact task-owned revision, affected checks and minimal evidence; manager routes reviewer2. Corrections return directly to original reviewer2. Final integrated gates remain in081, not repeated component-wide inventories.

## Review
Pending.

## Decisions
Owner approved exact independent-PASS CHANGE018 packet ddf6436f4e5755f1ea7c51f94f5cb44974529618 on2026-12-22, including SDK/dependency and36-point plan. This assignment grants routine implementation, relevant isolated tests/local task-owned commits and corrections without intermediate approvals. Do not stage peer work, mutate owner profiles, use real inference, install an additional dependency/framework, push/tag/publish or create PRs. Escalate material scope/risk/effort changes under PLANNING; stop after sufficient acceptance. Manager owns remote integration/release. Preserve confirmed source/uncertainty/history/cleanup boundaries.

## Estimation
Developer/1 proposes **8 points**; initial planning **8 points** preserved. Named reviewer: reviewer/2. This is a current remaining-release prerequisite, not product acceptance or retrospective agreement.
Official SDK reuse and isolated installed-CLI children avoid implementing a protocol engine or duplicating Core. Ten typed tools still need faithful result/exit mapping, exact stdin, cancellation/EOF semantics and owned new-window run, plus fresh dependency/package controls. This is one complete API/lifetime boundary; no exact completed general-MCP analogue exists. Partial comparables: TASK-069 (3, narrow stdio handshake/EOF) and TASK-066 (8, ownership/lifecycle across shared Core). Integration breadth justifies8 rather than treating this as ten trivial wrappers.
Mind(developer estimation): recalled NORM001, saved-config-runtime-identity, worker-termination-cleanup and native-oracle-contract using focused rg/semtools retrieval; capture none (sizing approved scope, no new reusable technical finding).
Reviewer/2 agrees **8 points** (initial 8 preserved). Adopting official `mcp>=2.4,<3` dual-era stdio framing, ten typed operational tools with isolated installed-CLI I/O/stdin/exit fidelity, EOF-decoupled worker lifecycles, and explicit new owned tmux window `run` forms a coherent first-of-kind external API boundary matching `TASK-066`/`TASK-073` (8) and exceeding `TASK-069` (3). Mind(reviewer/2): reused NORM-001, `mcp-cli-boundary-review`, `worker-termination-cleanup`; capture none.
