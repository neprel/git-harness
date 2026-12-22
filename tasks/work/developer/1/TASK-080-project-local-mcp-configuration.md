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
Active:079 closed at acceptedf20fb273. Developer/1 assigned approved018 five-client local configuration/nested discovery, agreed8-point estimate settled (original5 retained). Next implement adapter-local setup/preservation and qualify representative real MCP roundtrips within approved isolation/mocks; preserve honest bothOS coverage and escalate concrete unavailable verification routes.
Mind(manager): NORM001 and existing native-oracle/binding/lifecycle research notes reused; capture none (approved scope allocation).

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
