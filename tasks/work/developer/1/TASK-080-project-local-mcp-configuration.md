---
id: TASK-080
title: Configure MCP tools locally for all five clients
priority: 1
estimate_status: agreed
points: 8
worker: developer/1
reviewer: reviewer/2
change: CHANGE-018
specs: ["git-harness/FEATURE-006#R8", "git-harness/FEATURE-013#R5", "git-harness/FEATURE-006#R6"]
depends_on: ["TASK-079"]
---
# Objective
Make the general MCP tool server discoverable from the selected agent folder in every supported current client without global registration noise.

## Scope
Use current documented and actually verified native project configuration in each adapter, separate git-harness-tools key from Claude git-harness Channels. Preserve user entries, comments where supported, normal trust/approvals and native startup. Use direct installed executable/module invocation and selected canonical target/context, including nested agents/custom DIR/FILE. Config/run selective/idempotent/dry-run behavior remains. No global settings/auth/profile copying or native version admission allowlists.

## Acceptance criteria
- [ ] Each latest official client loads the selected agent-folder server through its actual local config; nested discovery is verified rather than inferred from cwd or repository root.
- [ ] Claude Channels and unrelated MCP/native entries/trust remain; repeated config is unchanged, selected harness only, dry-run has no writes and setup describes required native approval.
- [ ] Installed resources/entry paths survive normal same-location upgrades; invalid/unsupported config gets actionable local error without silent global fallback.
- [ ] At least one deterministic real MCP roundtrip per supported native host in approved private/mock environments qualifies integration; generic all-tool controls are reused, not a ten-by-five matrix. Both OS obligations/release scope are honest.
- [ ] Affected configuration/packaging/native owning tests pass and independent R2 accepts exact source.

## Progress
Active source checkpointc5ceaec38cf65ab13e67f4729b8139234ceb0883 (verification/task-080-local-mcp,17net paths atop079f20fb273; runtime1853c3d7). Five local formats preserve selected nested/customDIRFILE context, separate Channels, user settings/comments and dryrun/idempotence. Generated installed SDK entries5 PASS; affected configuration/MCP/CI suites346 PASS/1 existing native deselection; Ruff PASS. Fresh package verification running; no stale artifact claim.
Initial isolated Linux current five-host actual MCP rounds PASS at1853 runtime (2fixedmock requests/zero rejection/nativeexit0 each). Maintained existing-runner/map control now retains every old lifecycle node plus one MCP node per client: Claude/OC/Pi/AG4 PASS with verified inherited confinement and structured toolresult0. Codex maintained matcher is TEST-blocked: actualNative toolcompleted/result exit0, but its provider-facing string adds Wall time/Output before JSON; current strict matcher falsely rejects it. Three diagnostic iterations reached this exact retained observation, so affected investigation is escalated under PLANNING, not retried. Proposed minimum: strip only the observed native envelope, RED/GREEN wrapper regression, ONE Codex case rerun; no runtime/guard/schema change. Mac qualification remains required/pending; existing prepared bothOS route can reuse this test map and pytest selection without new jobs.
Material evidence/fixture distinctions: probes/TASK-080-project-local-mcp/FINDINGS.md. No owner-profile/paid calls or historical-cause claim. Continuing independent packaging while manager dispositions the bounded matcher correction.083/081 and084/085 estimates settled; queued work not activated.
Mind(developer): reused NORM001, scoped fixture approval and MCP boundary notes. Confirmed Go-validator escape compatibility and Codex native envelope belong in existing role note at completion; no new collector/schema framework.

## Review request
Initial submission to review/.unassigned with exact task-owned revision, affected checks and minimal evidence; manager routes reviewer2. Corrections return directly to original reviewer2. Final integrated gates remain in081, not repeated component-wide inventories.

## Review
Pending.

## Decisions
Owner approved exact independent-PASS CHANGE018 packet ddf6436f4e5755f1ea7c51f94f5cb44974529618 on2026-12-22, including SDK/dependency and36-point plan. This assignment grants routine implementation, relevant isolated tests/local task-owned commits and corrections without intermediate approvals. Do not stage peer work, mutate owner profiles, use real inference, install an additional dependency/framework, push/tag/publish or create PRs. Escalate material scope/risk/effort changes under PLANNING; stop after sufficient acceptance. Manager owns remote integration/release. Preserve confirmed source/uncertainty/history/cleanup boundaries.
2026-12-22 estimation revision: revised from initial 5 to 8 points (`developer/1` proposed, `reviewer/2` agreed) because AC 1 and AC 4 require both five distinct project-local config merges and actual nested-folder discovery plus deterministic MCP roundtrips across all five latest native clients.

## Estimation
Developer/1 proposes **8 points**; initial planning **5 points** preserved. Named reviewer: reviewer/2. This is a current remaining-release prerequisite, not product acceptance or retrospective agreement.
Five adapter-specific project-local formats must preserve user settings/Channels/trust while locating the selected nested agent, and actual native-host roundtrips must verify discovery on the required OS scope. Source-only config tests cannot resolve that compatibility uncertainty. Comparables: TASK-065 (3, selective configuration/preview without actual new server discovery) and TASK-068 (8, multi-client source/mode/OS native qualification). Propose8 instead of planning5 because native discovery and host integration, not just file edits, are acceptance requirements; reuse079 generic tool controls rather than ten-by-five tests.
Mind(developer estimation): recalled NORM001, saved-config-runtime-identity, worker-termination-cleanup and native-oracle-contract using focused rg/semtools retrieval; capture none (sizing approved scope, no new reusable technical finding).
Reviewer/2 agrees **8 points** (revised from initial 5, preserved above). Five adapter-specific local config formats (including TOML/JSONC and Claude Channels preservation) combined with verified nested discovery and real deterministic MCP roundtrips in all five latest native hosts carries multi-client integration uncertainty matching `TASK-068` (8), well beyond config-only `TASK-065` (3). Mind(reviewer/2): reused NORM-001, `mcp-cli-boundary-review`, `native-oracle-contract`; capture none.

Manager PLANNING disposition (2026-12-22): continue with the evidenced minimum TEST correction: recognize only the observed Codex Wall time/Output envelope, retaining strict structured JSON result/path/exit assertions and rejecting malformed/foreign/unrelated text. Add deterministic RED/GREEN parser controls, then run one affected Codex owning case through existing isolation. No product/runtime/transport/consent/schema guard changes or generic JSON-substring acceptance. Reuse adequate four-client Linux results. After coherent local checks/package readiness, identify exact source and existing prepared Mac qualification route; manager owns any external CI dispatch on existing branch/workflow (no new PR/job/branch machinery). Mac obligations remain; if this bounded correction produces a new concrete failure, classify it and escalate with evidence rather than repeating unchanged diagnosis. Assignment remains agreed8, no scope change.
