---
id: TASK-090
title: Diagnose manual runtime feedback and prepare bounded corrective scope
priority: 1
points: 5
estimate_status: resolved
worker: manager/1
reviewer: reviewer/1
specs: ["git-harness/FEATURE-002", "git-harness/FEATURE-003", "git-harness/FEATURE-005", "git-harness/FEATURE-006"]
depends_on: ["TASK-081"]
---
# Objective
Investigate six owner-observed/confirmed issues and produce a concrete minimal correction/verification plan, with contract changes separately approved before implementation.

## Confirmed owner intent
1. Managed Pi launcher must work through ordinary git-harness run without user PATH/environment workaround.
2. OpenCode normal managed exit must not leave the target blocked by its background execution; investigate safe exact-session lifecycle handling without stopping shared unrelated work.
3. Public agent.json agent_id must persist across ordinary starts/switches; separate it from ephemeral runtime ownership and preserve stale-owner/worker/callback safety.
4. Investigate exact Pi resume HistoryConflict (v3 header/tree envelope malformed), preserve actual history, and plan causal compatibility/correctness repair.
5. Default generated ignore block is ONLY .harness/ (no leading slash, no .git-harness-config-*), covering all descendants including descriptor/saved configuration/history/runtime. Preserve unrelated user rules; account for existing customDIR/directFILE layouts explicitly.
6. Stop automatically inserting the git-harness communication block into AGENTS.md because general MCP tools now provide agent access. Plan narrowly owned legacy-block cleanup without changing user-authored instructions; CLI/help remains available.
Also explain generated .agents/git-harness-antigravity-settings.json and its interaction with native settings, status/Stop/MCP configuration. No new Antigravity behavior is implicitly authorized by that explanatory question.

## Scope and bounds
READ-ONLY diagnosis/source/runtime observation and planning only; no code/config/history/registration changes, client launches, model/provider requests, process interruption, new dependencies or owner-profile mutations. Existing owner metadata/history may be inspected privately IN MEMORY only for exact selected session/structural validation, never copied into probes/Git/testfixtures or broadly enumerated. Public findings contain sanitized structural causes/source locations and uncertainty, not usernames/privatepaths/IDs/transcripts/credentials. Synthetic independent Python-only controls may establish decoder/lifecycle facts, not mutate user data or weaken validation.

Manager owns identity/ignore/guidance requirement reconciliation and interviewer role; developer1 bounded Pi wrapper+history read-only feasibility; reviewer1 bounded OpenCode lifecycle/read-only check consistency. Contributions are research, not implementation assignments or acceptance. Produce minimal now/excluded scope and task/dependency/estimate proposal after source facts; task-estimate batch before release implementation. Existing-contract restorations need no artificial feature expansion; stablepublicidentity/ignore/guidance intent requires a reviewed approved contract delta where existing contracts differ. No new framework/centralregistry/arbitrary wrapperexecution/global-service shutdown or blind malformed-history tolerance.

## Acceptance criteria
- [ ] Each issue has source/runtime evidence, classification (PRODUCT/TEST/ENVIRONMENT/UPSTREAM/SPEC/UNKNOWN as applicable), exact limits and minimum supported correction or material open decision.
- [ ] Persistent public identity is separated from native SID/PID/birth/boot/worker-generation guards in a feasible bounded design; old callbacks/workers cannot act on successors.
- [ ] Pi failure is traced to an exact structural precondition using private read-only validation; real history remains untouched and no content enters repository evidence.
- [ ] OpenCode plan preserves shared server/other sessions, never imports while a writer remains active, and retains uncertainty/actionable recovery on failed shutdown.
- [ ] Ignore/AGENTS behavior and Antigravity settings explanation accurately distinguish existing implementation from newly requested changes.
- [ ] Concrete source-linked findings, proposed observable requirements/regressions and implementation task plan receive independent static review, then owner scope/approval as required before product edits.

## Progress
Read-only discovery and approved corrective packet complete. CHANGE-021 full replacements at e7c64ae3 independently passed reviewer/1 static correction review (6fe1f785); owner approved on 2026-12-23. All six intents and exact Pi context-edit/wrapper, OpenCode SID-wide quit, persistent identity/private generation, ignore/AGENTS and Antigravity explanation boundaries are recorded in the linked packet/findings. No product or live owner-state changes.

TASK-091–095 created with pending provisional 8/5/5/3/5 points; one developer/reviewer batch precedes implementation. Next: reviewer/1 completes normal TASK-090 acceptance on existing static evidence/owner approval; manager closes discovery and verifies the settled implementation estimates before assigning work. No new Native/research replay or owner questionnaire.
Mind: recalled NORM-001/native binding and result-retention lessons; causal knowledge is already captured in linked task findings/role notes, no duplicate capture.

## Estimation
Initial/current manager5 resolved for bounded read-only discovery/planning, comparable TASK074(5,multiple manual issues/contracts/research). No release implementation estimation is inferred; future implementation tasks remain subject to one scoped developer/reviewer task-estimate batch and owner-approved changed intent. No point/hour conversion or retrospective estimate.

Draft [CHANGE-021](../../../../specs/changes/CHANGE-021-stable-agent-lifecycle-and-local-configuration/CHANGE.md) now contains complete proposed contract replacements, six scenarios and a bounded five-task implementation proposal (initial 26 points, not agreed). Independent static review is next. Owner cancellation is explicitly SID-wide pending work; generation proof does not establish invocation-only isolation. Activity restart/unknown around export prevents successful finalization. No product changes or implementation authority.

## Review request
Static independent review of manager-produced requirements/plan, supported causal controls and privacy/authority boundaries. No implementation approval, duplicated Native replay or extra questionnaire/gate.

## Review
Independent CHANGE-021 static PASS recorded at 6fe1f785; owner approval recorded at d5a4fd43. Await normal TASK-090 discovery acceptance; no implementation verdict implied.

## Decisions
Owner explicitly requested investigation/planning of four runtime/identity problems, then added simplifiedignore and MCP-based removal of generatedAGENTSguidance. Preserve all six now-intents; do not replace the primary investigation with the Antigravity explanatory follow-up. Existing manual fixes were user-executed; agent only read metadata/code/API and did not stop processes/change live state.

OwnerOpenCodepolicyconfirmed2026-12-23: "Cancel that session’s unfinished work, then save history"; othernativeSIDs/sharedservice remainuntouched. This settlesnormalmanagedexit intent, notauthoritytoabortanunrelated/newgeneration/historicalretainedwriter. No furtherquestionnaire orrepeatapprovaloftheanswer.
