---
id: TASK-079
title: Project-local MCP server and complete CLI tool facade
priority: 1
estimate_status: pending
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
Queued; begin only after dependencies close and manager/worker activation under the existing assignment rules.
Mind(manager): NORM001 and existing native-oracle/binding/lifecycle research notes reused; capture none (approved scope allocation).

## Review request
Initial submission to review/.unassigned with exact task-owned revision, affected checks and minimal evidence; manager routes reviewer2. Corrections return directly to original reviewer2. Final integrated gates remain in081, not repeated component-wide inventories.

## Review
Pending.

## Decisions
Owner approved exact independent-PASS CHANGE018 packet ddf6436f4e5755f1ea7c51f94f5cb44974529618 on2026-12-22, including SDK/dependency and36-point plan. This assignment grants routine implementation, relevant isolated tests/local task-owned commits and corrections without intermediate approvals. Do not stage peer work, mutate owner profiles, use real inference, install an additional dependency/framework, push/tag/publish or create PRs. Escalate material scope/risk/effort changes under PLANNING; stop after sufficient acceptance. Manager owns remote integration/release. Preserve confirmed source/uncertainty/history/cleanup boundaries.

## Estimation
Pending developer/reviewer batch under owner-required task-estimate policy. Initial planning points retained above; current active077 work preserved at safe checkpoint. No claim of historical estimation agreement.
