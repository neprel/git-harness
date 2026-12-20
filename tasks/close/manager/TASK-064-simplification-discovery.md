---
id: TASK-064
title: Establish the scope of local fleet-tool simplification
priority: 1
points: 3
worker: manager/1
reviewer: reviewer/2
change:
specs: ["git-harness/FEATURE-002", "git-harness/FEATURE-003", "git-harness/FEATURE-005", "git-harness/FEATURE-006", "git-harness/FEATURE-007", "git-harness/FEATURE-008", "git-harness/FEATURE-009", "git-harness/FEATURE-010", "git-harness/FEATURE-011", "git-harness/FEATURE-012"]
depends_on: []
---

# Objective

Prepare one confirmed discovery handoff for simplifying Git Harness as a local trusted-environment helper for messaging, timers, watchers and portable multi-harness history. Discovery does not authorize implementation or amend current specifications.

## Scope

Manager coordinates one owner discovery conversation. Reviewer/2 relayed the owner's support for structural simplification and explicit statement: "it is going to be executed locally in trusted environment". Treat this as product context; the reviewer's detailed removal list remains a proposal, not blanket approval of each semantic change. Ask the owner only unresolved material boundaries; do not repeat settled defaults, history portability or native-first/tmux-fallback decisions.

Keep desired existing user functions, five adapter integrations, configurable registration names, portable conversation history, and ordinary correctness/accident-prevention behavior as the initial discovery baseline. Identify actual contract changes, existing evidence, concrete success/failure examples and material unresolved choices before spec-plan. No LOC quota, fixed shared-runner size, mandatory single state file, new route matrix or coverage target is introduced by discovery. Existing applicable approved requirements remain authoritative until changed.

Reviewer proposals to assess, not automatically implement: consolidate ignored local state; simplify activation/ownership checks and process identity; remove redundant hashing/polling; thin lifecycle hooks; resolve ordinary Claude MCP startup and failed-registration/import blocking; use ordinary native TUI delivery where verified; reduce test machinery and private-internal assertions while preserving meaningful behavior coverage and mock-only inference. Docker network isolation equivalence must be verified, not assumed merely from --network none. Preserve Git and upstream evidence; no owner runtime repair or paid/native host experiment.

Account for unapproved CHANGE-016 auto-configuration separately; do not silently apply or overwrite it. Archived changes and current task history remain intact.

## Acceptance criteria
- [x] Owner confirms whether scope includes changing prescribed internals/test methodology or only refactoring within current contracts.
- [x] Handoff identifies intended outcomes, now/later/excluded scope, acceptance examples, applicable existing contracts and precise material choices/unknowns.
- [x] Proposed architecture mechanisms are distinguished from required outcomes; trusted local use does not erase accidental concurrency, stale ownership or history correctness cases.
- [x] Independent reviewer checks readiness and owner confirms handoff before specification planning; no implementation of substantial new scope begins here.

## Execution

2026-12-18 manager received reviewer/2's simplification proposal and relayed trusted-local-environment clarification. Owner scope question pending: preserve CLI/five-harness behavior while revising internal contracts and test methodology in a proposed specification change, or restrict work to current-contract refactoring. No answer inferred from elapsed time or peer message.

## Review request

Reviewer/2 first reviews submitted TASK-060; then independently checks the simplification handoff/change draft for scope and feasibility. Report missing evidence, invented constraints and unnecessary processes. Do not implement or act as a second owner interviewer.

### Discovery handoff — confirmed for planning; exact design remains proposed

Goal and actors: engineers and their local agents use messaging, watchers, timers and portable history across the five existing interactive harnesses. Success means ordinary startup, delivery, exit and a subsequent harness/computer switch work predictably with less internal machinery and without Git Harness disrupting the TUI.

Proposed now: preserve public command capabilities and defaults while replacing implementation-prescriptive ownership/lifecycle requirements where a simpler local mechanism meets the observable behavior. Address ordinary Claude startup/MCP and extended-import blocking as concrete scenarios; preserve uncertainty where actual activity or delivery cannot be established. Simplify affected tests around those behaviors with the existing mock-only/no-paid-inference constraint. Feasibility and exact test-tool changes require review before approval.

Examples for the replacement contracts:

- Open a configured TUI, send a question, receive its response, exit, then start another supported harness in the same target. Registration identifies the actual current harness; stale helper state alone does not permanently wedge the target. A genuinely active conflicting session still prevents duplicate startup.
- In ordinary Claude mode without Channels opt-in, setup must not advertise a functioning native push channel that cannot start. The change must choose and verify a simple disabled/standby/configuration behavior; native consent is preserved. Verified tmux remains the existing fallback, with paste followed by separately verified Enter and no retry after uncertain admission.
- Stop on computer A, commit/push the portable history, pull on B and continue with the selected harness/model. Local process identities and native paths remain local; conversation is retained without automatic Git operations or silent fresh starts.
- A watcher/timer targets the current session; exit or explicit stop cleans the original owned workers. A stale callback must not stop a newer session's workers. No new daemon or background history observer is implied.

Applicable material conflicts: FEATURE-003 R5 prescribes exact activation enrollment; FEATURE-002 prescribes registration/native-origin and uncertain-owner rules; FEATURE-005 prescribes local history bindings/import recovery; FEATURE-008 R1 explicitly requires sealed ownerless-import evidence; FEATURE-009 integrates OpenCode activation. Removing those mechanisms requires revised contracts, not merely deleting tests. FEATURE-007/010/012 and FEATURE-011 must be checked for affected lifecycle and native-verification obligations. This list identifies impact, not a commitment to rewrite all files.

Later/excluded from this discovery grant: new harnesses, new public commands, paid inference, host native-client experiments, automatic commits or live cross-computer synchronization, package migrations, LOC budgets and automatic permission/trust changes. CHANGE-016 auto-config remains a separate unresolved specification candidate; exact sequencing must be recorded before touching shared files.

Planning scope was subsequently confirmed by the owner's direct instruction to define full-release specifications and tasks. The exact replacement lifecycle/state semantics and mock/native verification design are now proposed in CHANGE-017 for independent feasibility/requirements review and final owner approval. No implementation approval is inferred.

## Review

### Reviewer/2 independent final task review — ACCEPT (2026-12-18)

Reviewer: `reviewer/2`. Approved specification payload: exact 15-file `CHANGE-017` R1 packet `85c52ffabbfef69ee6296a075fbbc877a5698f00af13d787cbec9f4659b7dfde` at base `d878d73e3ba81fba1e460197a84485fad8de2651`. Evidence: [change-017-review.json](../../../probes/TASK-064-simplification-discovery/reviewer-2/change-017-review.json), [change-017-r1-review.json](../../../probes/TASK-064-simplification-discovery/reviewer-2/change-017-r1-review.json), [task-064-final-verification.json](../../../probes/TASK-064-simplification-discovery/reviewer-2/task-064-final-verification.json).

**Verified planning, approval, and activation records (PASS):**
- Owner approval (`"i approve"`) recorded in [owner-approval.json](../../../probes/TASK-064-simplification-discovery/owner-approval.json); all 15 approved R1 bytes preserved verbatim in `approved-r1-85c52ffa`.
- Live `CHANGE-017`: all 14 non-`CHANGE.md` replacement/scenario/base-artifact files are byte-identical to `85c52ffa`; `CHANGE.md` changed only `status: draft` -> `status: approved` plus the appended owner approval and activation record. Zero requirement drift; `specs/current/` untouched.
- `CHANGE-016` archived as superseded without application in `specs/archive/CHANGE-016-run-auto-configuration/` with all 4 reviewed files and history intact; removed from `specs/changes/`.
- 13-task DAG verified acyclic with exact 59 points (3 closed in `TASK-060`, 56 remaining) and zero metadata mismatches: `TASK-056` routed to `tasks/review/reviewer/1/`; `TASK-061` reconciled (`change: CHANGE-017`, 5 pts, `depends_on: []`) and assigned to `tasks/work/developer/1/`; `TASK-062`–`063` reconciled in place in `tasks/work/developer/.unassigned/`; canonical `TASK-065`–`071` created in `tasks/work/developer/.unassigned/` preserving exact F1–F4, N1, and N3 acceptance criteria.
- Planning and activation review only; no product implementation, current-spec application, or native qualification claimed.

**Verdict: ACCEPT** — transitioning `TASK-064` to `tasks/done/manager/TASK-064-simplification-discovery.md` for `manager/1` closure.

## Decisions

### Proposed complete release scope and initial estimate — 2026-12-18

Owner asked for the complete upcoming release scope and an estimate. The following is a planning proposal, not approved replacement contracts, implementation assignments or a change to existing task points. Include current correction work within these packages rather than adding the existing19 points again.

| Work package | Initial points | Existing task allocation included |
|---|---:|---|
| Confirm simplification scope; review/approve affected specifications and coordinate auto-config | 6 | TASK-064:3 and TASK-056:3 |
| Reliable selective config and automatic selected-harness setup on run | 6 | TASK-060:3 plus initial3 for auto-config implementation |
| Simplify local ownership, registration, process observation and worker cleanup | 13 | TASK-061:5 plus initial8 for remaining cross-adapter/core changes |
| Reliable portable history and inactive extended-import recovery | 8 | New implementation scope; preserve conversation/cursor correctness |
| Verify ordinary-TUI delivery/registration and resolve startup/Working regressions across existing adapters | 8 | New implementation/verification scope; simplest actual supported native paths, existing fallback |
| Thin lifecycle hooks, ordinary Claude MCP behavior and quiet target-local diagnostics | 5 | TASK-062:2 plus initial3 for remaining lifecycle/MCP changes |
| Simplify affected tests and qualify meaningful portable/native mock-backed behavior | 8 | TASK-063:3 plus initial5; exact runner/isolation design subject to approval |
| Integrate, document actual behavior, run release CI and prepare publication | 5 | New final integration/release scope |
| Total | 59 | Includes all19 currently open points once |

Initial uncertainty range45–75 points for the same proposed scope, pending feasibility and concrete task decomposition. This is not a contingency task or an estimate revision to any existing record. Five-adapter behavior, native-first messaging/tmux fallback, watcher/timer/stop cleanup, default portable history and automatic selected-harness config are intended release outcomes. No new harness, command, live synchronization, compatibility pin, package-history migration or mandatory LOC/state-file/runner-size target.

Release acceptance proposal: current harness registration follows successful launches/switches; ordinary Claude does not show a broken Git Harness MCP connection merely because Channels is not selected; normal exits and inactive extended imports allow the next harness to continue with context; actual native delivery/fallback is verified in supported TUI modes; watchers/timers and stop/GC retain ordinary correctness; portable tests and existing-platform CI pass with local mock inference only. Codex Working/ordinary queue and the owner's original failed metadata predicate remain unverified research outcomes and cannot be relabeled fixed by the TASK-059 closure. Contract/feasibility review must determine the exact supported behavior and proof before release.

Historical estimate limitation:13 completed tasks/90points with committed work-to-close timestamps give2.476elapsed-task-hours/point. No actual effort hours are recorded; intervals include waiting and overlap, and changes were sometimes committed in batches. Multiplying59points gives approximately146 aggregate task-elapsed hours (45–75 gives111–186), not a reliable calendar ETA or staff-hour budget. Do not infer a release date from that conversion. Scope approval/decomposition and observed delivery throughput are needed for a defensible calendar forecast.

TASK-060 continues. TASK-061–063 remain queued with assignments/history preserved; manager will reconcile overlap against confirmed simplification scope before activating them. No cancellation, supersession or task deletion is implied. TASK-059 closed bounded research remains informative evidence, not proof ordinary native queue works or original failures are fixed. No new native build or experiment is authorized by this task.

2026-12-18 reviewer/2 confirmed review readiness and identified missing applicable contracts. Manager inspected and included FEATURE-002 registration/native-origin/lifecycle, FEATURE-009 OpenCode activation, FEATURE-010 Pi lifecycle and FEATURE-012 Antigravity lifecycle/verification in discovery metadata. Inclusion requires impact assessment if that area changes; it does not authorize a rewrite of every listed feature. Owner scope answer remains pending.


### Owner planning instruction — 2026-12-18

Owner: "lets define specs and tasks for full release scope" after the proposed59-point release breakdown. Manager treats this as confirmation to prepare specifications and task definitions for that proposed functional scope, including changed internal contracts/test methodology for trusted local use. It is not final approval of replacement specification bytes or implementation. Earlier scope question is resolved for planning; no further assumption of silence is involved. Coordinate the reviewed auto-config intent from CHANGE-016 within proposed CHANGE-017 without deleting or rewriting its history. Exact architecture/verification choices remain reviewable proposals. Manager is the single interviewer/planner; reviewer/2 independently verifies the full draft after TASK-060.


### Complete full-release draft prepared — 2026-12-18

CHANGE-017-local-tool-simplification now contains complete SPEC/11-feature replacements,12 Gherkin scenarios and base-artifact hashes at d878d73e. Task definitions/acceptance/dependencies reserve TASK-065–071 alongside existing TASK-056/060–064; no new canonical implementation task is activated before final specification approval. DAG has13 nodes/59points, including accepted closed TASK-060(3), leaving56 proposed points. Existing task estimates/history are unchanged. Structural checks confirm all stable R identifiers, base bytes/new-file absence, local links, unique proposed IDs and acyclic resolving dependencies. Semantic/native feasibility and final scope approval remain independent review/owner responsibilities. Exact draft hashes and bounded validation record: probes/TASK-064-simplification-discovery/draft-verification.json. Current specs/runtime were not changed by planning.


2026-12-18 reviewer/2 returned draft6ce1bafc with F1–F4 before approval. Preserved original15 draft files/manifest under probe/returned-draft-6ce1bafc, without modifying original reviewer evidence. CorrectionR1 addresses conditional Codex ordinary-mode feasibility/retained proven-route contingency, explicit065 setup-output and069 warning-dedup ownership, four missing016 scenarios (16total), and same-process different-SID fresh-label cleanup; incorporates inert MCP capability/leading-flag and formal056closure notes. New exact15-file packet 85c52ffabbfef69ee6296a075fbbc877a5698f00af13d787cbec9f4659b7dfde; verification in probes/TASK-064-simplification-discovery/correction-r1-verification.json. All base bytes/R IDs/DAG/point totals checked. Independent re-review and final owner approval pending; no source implementation.


### Independent requirement review PASS — 2026-12-18

Reviewer/2 independently PASSed exact CHANGE-017 R1 packet85c52ffabbfef69ee6296a075fbbc877a5698f00af13d787cbec9f4659b7dfde; all F1–F4/N1/N3 closed without scope drift. Evidence: probes/TASK-064-simplification-discovery/reviewer-2/change-017-r1-review.json. Manager rehashed all15 current draft artifacts against the accepted manifest before presenting to owner. Current specification/runtime bytes remain unchanged by planning. Full proposed scope59points includes closed060(3), remaining56. Final owner approval of this exact specification/task plan is pending; new tasks remain definitions/reserved IDs, not active assignments. No implementation, native test or release permission is inferred from reviewer PASS.


### Manager/1 worker submission for formal task review — 2026-12-18

Owner: "i approve" in reply to exact reviewed017R1 specification/task plan. Approval: probes/TASK-064-simplification-discovery/owner-approval.json; immutable accepted payload in approved-r1-85c52ffa and requirement review in reviewer-2/change-017-r1-review.json.

Full-release discovery, complete approved replacement artifacts, sixteen acceptance scenarios, canonical task allocations/reconciliation and resolving13-node59-point DAG are complete. Reviewer2 requirements PASS and owner approval are recorded with exact pre-annotation85c52ffa payload. TASK0603points is already closed. Review the final planning/activation records and preserved016 outcome; no new native or product qualification is claimed.

Worker planning deliverable is complete; checkboxes reflect worker evidence, not self-review. Independent reviewer records the task verdict and moves to done/manager if accepted; manager closes only after that acceptance. Original approvals/findings retained.


### Manager closure — 2026-12-18

Close TASK-064 after independent reviewer/2 final ACCEPT. Exact owner-approved017R1 specification payload, coordinated016 archive, canonical task allocations and dependency/estimate reconciliation are accepted as the planning deliverable. Source implementation and native acceptance remain their own tasks; current specifications are not applied early. Original points3, approval records, returned draft and review history retained. Full approved scope59points;060 and064 are closed (6points),53remaining until other tasks formally close.
