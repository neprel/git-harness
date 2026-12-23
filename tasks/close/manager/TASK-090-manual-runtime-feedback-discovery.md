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
- [x] Each issue has source/runtime evidence, classification (PRODUCT/TEST/ENVIRONMENT/UPSTREAM/SPEC/UNKNOWN as applicable), exact limits and minimum supported correction or material open decision.
- [x] Persistent public identity is separated from native SID/PID/birth/boot/worker-generation guards in a feasible bounded design; old callbacks/workers cannot act on successors.
- [x] Pi failure is traced to an exact structural precondition using private read-only validation; real history remains untouched and no content enters repository evidence.
- [x] OpenCode plan preserves shared server/other sessions, never imports while a writer remains active, and retains uncertainty/actionable recovery on failed shutdown.
- [x] Ignore/AGENTS behavior and Antigravity settings explanation accurately distinguish existing implementation from newly requested changes.
- [x] Concrete source-linked findings, proposed observable requirements/regressions and implementation task plan receive independent static review, then owner scope/approval as required before product edits.

## Progress
CLOSED successful discovery/planning: all six acceptance criteria independently accepted by reviewer/1 at 1f688341; corrected CHANGE-021 packet e7c64ae3 passed static review and owner approved it at d5a4fd43. No remaining findings or debt. Product implementation has not started.

TASK-091–095 exist with pending provisional estimates; developer/1 owns the single estimate proposal batch and reviewer/1 its bounded response. Manager verifies settled estimates and activates dependency-eligible implementation. Existing causal/privacy limits and evidence remain in findings/Review; current specs apply only after required related closures.
Mind: NORM-001 and native binding/result-retention lessons reused; existing task-linked research notes capture causal knowledge, no duplicate capture.

## Estimation
Initial/current manager5 resolved for bounded read-only discovery/planning, comparable TASK074(5,multiple manual issues/contracts/research). No release implementation estimation is inferred; future implementation tasks remain subject to one scoped developer/reviewer task-estimate batch and owner-approved changed intent. No point/hour conversion or retrospective estimate.

Approved [CHANGE-021](../../../specs/changes/CHANGE-021-stable-agent-lifecycle-and-local-configuration/CHANGE.md) contains the reviewed complete replacements, six scenarios and bounded five-task implementation proposal. Static correction PASS and owner approval are complete; implementation estimates/assignments remain separate prerequisites. SID-wide cancellation does not claim invocation-only isolation; observed activity restart/unknown prevents successful finalization. No product changes were made in discovery.

## Review request
Static independent review of manager-produced requirements/plan, supported causal controls and privacy/authority boundaries. No implementation approval, duplicated Native replay or extra questionnaire/gate.

## Review
Reviewer/1 **ACCEPT — discovery/planning only**, 2026-12-23. Reviewed submitted TASK-090 at committed claim checkpoint3144639d754d431131c06684b98debc574550038 against its six criteria; exact approved contract content e7c64ae3554f2a2016c5cb6b8f27f34d7ac4f558, independent static PASS6fe1f785 and owner approval d5a4fd43. All six criteria pass using existing task-linked Findings/Pi/identity/OpenCode contributions and the reviewed packet; no blocker/nonblocking finding remains. Pi launcher and no-content edit predicates are source-supported, owner data remains private/untouched, runtime generations and original-worker safeguards are explicit, OpenCode cancellation/drain preserves other SIDs and uncertainty, and ignore/AGENTS/Antigravity outcomes distinguish existing behavior from approved changes. Initial091–095 planning/DAG and actual pending estimation prerequisite are truthful, not implementation acceptance.

Verification: reused adequate bounded structural/source evidence and prior independent full packet/correction review; checked recorded approval and completed081 dependency. No Native/API/research replay, product changes or new gate. Mind: reused native attribution, retained-writer and original-owner safety lessons; linked findings already capture the material knowledge, no duplicate note. Ready for manager closure; implementation/release deliverables remain unreviewed future work.

## Decisions
Owner explicitly requested investigation/planning of four runtime/identity problems, then added simplifiedignore and MCP-based removal of generatedAGENTSguidance. Preserve all six now-intents; do not replace the primary investigation with the Antigravity explanatory follow-up. Existing manual fixes were user-executed; agent only read metadata/code/API and did not stop processes/change live state.

OwnerOpenCodepolicyconfirmed2026-12-23: "Cancel that session’s unfinished work, then save history"; othernativeSIDs/sharedservice remainuntouched. This settlesnormalmanagedexit intent, notauthoritytoabortanunrelated/newgeneration/historicalretainedwriter. No furtherquestionnaire orrepeatapprovaloftheanswer.

## Closure
Manager accepted independent discovery verdict on 2026-12-23. Outcome: completed; no debt/suggestion disposition required. Owner-approved CHANGE-021 and TASK-091–095 carry implementation/release obligations; this closure claims no product fix or Native qualification.
