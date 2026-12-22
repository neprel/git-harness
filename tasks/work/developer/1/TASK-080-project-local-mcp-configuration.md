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
Local candidate7015b8c24f733ef49fb93b3fdfbd67b93a2903b5 (verification/task-080-local-mcp,20net task-owned paths atop079f20fb273), code frozen pending actual Mac/normal CI facts. Five adapter-local formats bind selected nested/customDIRFILE context and retain separate Channels, unrelated settings/comments/native trust, dry-run/idempotence and installed direct invocation. General MCP's NUL-exclusion escape changed equivalently for observed Go-validator compatibility; rejection behavior remains.
Exact-source portable7037 PASS/27 native deselections/195.71s;5373/6304 branches=85.2316%, total90.44%. Four old test assumptions from the preceding full run were classified TEST and corrected without dropping PTY/trust/hook guards; their owning85 PASS. Affected config/MCP/release356 PASS before those test-only refinements. Ruff372/format/requirements/native acceptance completeness PASS. Fresh offline distribution29/29 PASS at runtime-identical9c1e2280; all115 runtime Python files match final Git/wheel/sdist (no stale runtime artifacts).
Existing-runner isolated Linux MCP nodes5 PASS: Codex0.179.0/Claude2.1.355/OC2.6.7/Pi1.11.0/AG1.6.2, normal native exit0,2fixedmock requests/0rejections/actual structured config dry-run result each. Four results reused across unchanged operation behavior; focused Codex passed after manager-dispositioned observed-envelope TEST correction, with strict JSON/integer exit/exact preview-folder and malformed-envelope controls. No more Native diagnostic attempts. Material findings and fixture distinctions: probes/TASK-080-project-local-mcp/FINDINGS.md. No owner profiles/paid calls or historical-cause claim.
Remaining mandatory actual Mac host proof: existing normal native-linux/native-macos jobs retain every prior lifecycle node and now select one mcp_tools node/client through the existing acceptance map (17 adapter nodes plus unchanged cycle when the full map runs). No workflow/input/job/PR/qualification-branch addition; manager owns normal CI dispatch/integration. Native Mac Codex reuses existing authorized private ps helper. Linux focused selection used existing run_native inside verified confinement with pytest selection; it is not a full Native matrix PASS.080 stays work until required actual facts permit initial normal inbox submission;083/084/085 remain queued and agreed,081 final gates retained.
Mind(developer): reused NORM001, scoped native approval and MCP boundary notes; captured confirmed host Go-regex and Codex wrapper distinctions in shared role note. No new collector/protocol/cleanup framework or optional matrix.

## Review request
Prepared complete20-path source7015b8c2; initial submission remains review/.unassigned after mandatory actual qualification, intended R2. Inspect adapter-local merge/preservation/target binding and actionable invalid/foreign config refusals; installed dual-era server/ten-tool controls remain accepted079, with one equivalent escape compatibility correction. Maintained actual client controls reuse existing mock/provider/owned-process/isolation/reporting and acceptance selection; no ten-by-five matrix. Actual Mac/normal CI result pending manager route, not inferred from Linux/SDK tests. Corrections go directly original reviewer.083 owns post-successful-CI README/docs refresh;081 owns final exact-source integration/build/release.

## Review
Pending.

## CI observation
Reviewer/1 verified normal [CI51074517829](https://github.com/neprel/git-harness/actions/runs/51074517829): push/main, exact7015b8c24f733ef49fb93b3fdfbd67b93a2903b5, nine jobs. Completed: lint and all three Ubuntu portable jobs PASS; macOS3.12 PASS ([original job](https://github.com/neprel/git-harness/actions/runs/51074517829/job/157703369518):7037 passed/27 deselected, fresh wheel+sdist offline29/29). Ubuntu3.13 original log reports7023 passed/41 deselected. One run-specific observer continues; both Native/MCP cohorts and macOS3.11/3.13 remain unqualified. Preserve the recorded push protection warning; this is implementation qualification, not release acceptance or final stability credit. Mind(reviewer/1): reused QUALITY/native-oracle-contract, scoped Native approval and MCP boundary notes; capture pending actual findings, no new proof artifact.

Completed exception, 14:07:12Z: [Mac3.11 job157703369405](https://github.com/neprel/git-harness/actions/runs/51074517829/job/157703369405) and [Mac3.13 job157703369484](https://github.com/neprel/git-harness/actions/runs/51074517829/job/157703369484) are cancelled before acquisition: runner_name empty, steps empty. Both original check annotations report "The job was not acquired by Runner of type hosted even after multiple attempts" plus macOS arm64 capacity constraints. Classification ENVIRONMENT/hosted-runner capacity; no checkout/install/tests/coverage were executed, no product failure or passed gate implied. Existing observer continues both active Native jobs; retry/disposition belongs to manager, no self-retry.

## Decisions
Owner approved exact independent-PASS CHANGE018 packet ddf6436f4e5755f1ea7c51f94f5cb44974529618 on2026-12-22, including SDK/dependency and36-point plan. This assignment grants routine implementation, relevant isolated tests/local task-owned commits and corrections without intermediate approvals. Do not stage peer work, mutate owner profiles, use real inference, install an additional dependency/framework, push/tag/publish or create PRs. Escalate material scope/risk/effort changes under PLANNING; stop after sufficient acceptance. Manager owns remote integration/release. Preserve confirmed source/uncertainty/history/cleanup boundaries.
2026-12-22 estimation revision: revised from initial 5 to 8 points (`developer/1` proposed, `reviewer/2` agreed) because AC 1 and AC 4 require both five distinct project-local config merges and actual nested-folder discovery plus deterministic MCP roundtrips across all five latest native clients.

## Estimation
Developer/1 proposes **8 points**; initial planning **5 points** preserved. Named reviewer: reviewer/2. This is a current remaining-release prerequisite, not product acceptance or retrospective agreement.
Five adapter-specific project-local formats must preserve user settings/Channels/trust while locating the selected nested agent, and actual native-host roundtrips must verify discovery on the required OS scope. Source-only config tests cannot resolve that compatibility uncertainty. Comparables: TASK-065 (3, selective configuration/preview without actual new server discovery) and TASK-068 (8, multi-client source/mode/OS native qualification). Propose8 instead of planning5 because native discovery and host integration, not just file edits, are acceptance requirements; reuse079 generic tool controls rather than ten-by-five tests.
Mind(developer estimation): recalled NORM001, saved-config-runtime-identity, worker-termination-cleanup and native-oracle-contract using focused rg/semtools retrieval; capture none (sizing approved scope, no new reusable technical finding).
Reviewer/2 agrees **8 points** (revised from initial 5, preserved above). Five adapter-specific local config formats (including TOML/JSONC and Claude Channels preservation) combined with verified nested discovery and real deterministic MCP roundtrips in all five latest native hosts carries multi-client integration uncertainty matching `TASK-068` (8), well beyond config-only `TASK-065` (3). Mind(reviewer/2): reused NORM-001, `mcp-cli-boundary-review`, `native-oracle-contract`; capture none.

Manager PLANNING disposition (2026-12-22): continue with the evidenced minimum TEST correction: recognize only the observed Codex Wall time/Output envelope, retaining strict structured JSON result/path/exit assertions and rejecting malformed/foreign/unrelated text. Add deterministic RED/GREEN parser controls, then run one affected Codex owning case through existing isolation. No product/runtime/transport/consent/schema guard changes or generic JSON-substring acceptance. Reuse adequate four-client Linux results. After coherent local checks/package readiness, identify exact source and existing prepared Mac qualification route; manager owns any external CI dispatch on existing branch/workflow (no new PR/job/branch machinery). Mac obligations remain; if this bounded correction produces a new concrete failure, classify it and escalate with evidence rather than repeating unchanged diagnosis. Assignment remains agreed8, no scope change.

Manager implementation-CI route (2026-12-22): source7015b8c24f733ef49fb93b3fdfbd67b93a2903b5 has only86 works/ paths vs remote2fb, exact live works parity and unchanged normal CI workflow; remote onlymain. Use normal non-force fast-forward source→main push to trigger existing9-job implementation CI for required Mac/all-five evidence, no new branch/PR/job.079 and prior tasks accepted;080 remains work pending actual qualification and independent review. This is not finalrelease/main-stability credit or permission to publish; docs083/cleanup084/privacy085/final081 remain required. Unrelated framework/LICENSE/index changes stay local.

Actual normal push succeeded remote main7015b8c2; CI51074517829 push/main queued on exact7015b8c24f733ef49fb93b3fdfbd67b93a2903b5. Server emitted "Bypassed rule violations ...9 of9 required status checks are expected" despite no force/admin option; preserve this warning, do not claim protection or gates waived. All9 actual outcomes remain required, run is implementation qualification only. Original: https://github.com/neprel/git-harness/actions/runs/51074517829 . Reviewer1 owns one observer; developer source stays frozen until actual finding.
