---
id: TASK-074
title: Investigate manual feedback and define automation enhancements
priority: 1
points: 5
worker: manager/1
reviewer: reviewer/1
change: CHANGE-018
specs: ["git-harness"]
depends_on: []
---
# Objective
Turn the owner's 2026-12-22 manual-test findings into classified reproducible issues and a confirmed, minimal feature handoff for specification/task planning. Owner requested investigation → specs/tasks → implementation/verification/release. This task is discovery/planning readiness, not implementation approval for new behavior.

## Scope
Owner source: /Users/neprel/W/Sync/Git/Notes/Work/git-harness/enhs-2026-12-22.md. Investigate installed-vs-released behavior and source paths for Antigravity history writing unsupported, Pi native launch unsupported, Claude deferred delivery/runpy warning, and tmux endpoints lost across adapter changes. Verify existing repeatable watcher --path and --ignore. Define target-relative event paths, inactivity notification, durable trigger definitions/recreation, project-local general MCP access and human-oriented documentation. Reuse existing mechanisms; no new dependency, native owner-profile mutation, paid inference, production coordination migration or live-session experiments.

Manager/1 is the single owner interviewer. Developer/1 contributes bounded runtime/source/isolated reproduction findings; reviewer/1 contributes official MCP/client-local configuration feasibility. Reviewer/2 provided trigger-restoration feasibility; reviewer/1 independently checks the manager-authored discovery/specification packet while reviewer/2 reviews the separate TASK075 fixes. No new-feature implementation or approved-contract edits during discovery.

## Acceptance criteria
- [x] Every reported issue is classified against released1.0.6/current contract, with reproducible evidence or explicit unknowns; user output is not assumed causal proof.
- [x] Existing watcher capabilities and new requirements are distinguished. Each included feature has rules, concrete success/failure examples, data/interface/lifecycle boundaries and affected contracts.
- [x] Material product decisions are answered or explicitly excluded with owner agreement; confirmed discovery handoff is ready for spec-plan, with scope/non-goals and proportional verification/release boundary.
- [x] Independent reviewer/1 verifies the concrete discovery/specification/task packet for final owner approval before new-feature implementation. Owner note and five answered questions confirm discovery scope; dependency/design details are explicit proposed approval content.

## Progress
- Confirmed owner scope/5decisions: recipient-launch-relative paths; generic inactivity ONCE/rearm on matching change; --save (renamed --add) saves+starts with fg/bg choice and later restoration; --remove deletes+stops matching owned worker; MCP run opens a NEW tmux window. No task semantics, no --add alias.
- Research complete: [runtime/installed-source findings](../../../../probes/TASK-074-manual-feedback-discovery/FINDINGS.md), [official MCP/client/SDK feasibility](../../../../probes/TASK-074-manual-feedback-discovery/reviewer-1-mcp.md), [shared run-restoration/identity invariants](../../../../probes/TASK-074-manual-feedback-discovery/reviewer-2-trigger-restoration.md). Source parity confirmed1.0.6; actual owner AG/Pi/deferred causes unretained/UNKNOWN. TASK075 existing-contract corrections independently ACCEPTED/CLOSED exact8fad202d; combined release Native/CI gates remain.
- Draft packet: specs/changes/CHANGE-018-agent-automation-and-mcp, complete6replacements+newFEATURE013+Gherkin addition. Definitions in agent.json separated from identity; restore outside hooks; project-local MCP/stdio/explicit newwindow; proposed officialSDK/noextras dependency disclosed for owner approval. No dependency installation or current-spec application.
- Reserved076–081: watcher5, savedconfiguration8, restore5, MCP8, localclientsetup5, docs/integration5 =36newimplementation points; with074/075 existing10, proposed46total. No feature implementation tasks activated before owner approval. No new PRs/extra per-step grants.
- Submitted to reviewer/1 for independent packet review, then one concrete owner approval for the proposed substantial contract/dependency/task plan. Manager remains sole interviewer; no new questionnaire round planned.
- Mind(manager): NORM001/native-oracle-contract/native-binding-retention reused; role research notes captured by authors, no duplicate manager note. No new reusable fact beyond these sources.

## Review request
Review exact manager-authored draft ddf6436f4e5755f1ea7c51f94f5cb44974529618 (nine proposed files only) and the complete CHANGE018 discovery/specification/task packet, against base2fb27620 and owner note/five answers. Verify necessity/consistency, all current identifiers preserved, examples/CLI/lifecycle/identity separation, SDK dependency authority explicit, project-local coexistence and proportional verification. Findings go to manager1; this is one substantive packet review, not an extra implementation gate. Current specs remain unchanged; new feature implementation waits for final owner approval. TASK075 code review is separate under current contract.

## Review
2026-12-22 reviewer/1 — PASS, no BLOCKER/DEBT findings. Independently reviewed the manager-authored nine-file draft ddf6436f4e5755f1ea7c51f94f5cb44974529618 against base2fb276209aa7a27d680c18318be00b603fecbb88, owner scope/five answers and the three linked discovery findings. Existing requirement identifiers and unaffected contracts are preserved. CLI forms/examples, recipient-relative paths, once/rearm inactivity, saved configuration versus runtime identity, verified stop/remove and post-registration restoration are consistent. MCP separates protocol streams, interactive tmux run and target-owned workers; local five-client setup preserves Channels/trust. SDK/dependency costs are explicit proposed approval content. Reserved076–081 total36 points with coherent8-point boundaries and proportional affected/native/release verification. No implementation, installation or owner approval is inferred from this verdict; final substantial packet approval remains with the owner through manager/1. Static specification/discovery review only; TASK075 and future implementation/Native qualification are outside this verdict. No product edits or redundant tests.

Mind(reviewer/1 review): recalled NORM001, QUALITY, native-oracle-contract, native-binding-retention and shared role MCP/registration-digest boundary notes; reused prior official research within scope. Capture evaluated: none, this review confirms already recorded boundary lessons without a new reusable fact.

## Decisions
2026-12-22 owner: do it, referring to the enhancement note and investigation/specs/tasks/implementation/verification/release sequence. New substantial feature contracts still require the existing owner specification approval; no generic per-step gates. No new PRs remains owner direction. Watcher path base explicitly confirmed as agent launch directory. Preserve unaffected behavior, actual ownership/safe tmux fallback, uncertainty/no-blind-retry, history integrity and cleanup. Do not create a promised backlog from unselected ideas.

Owner clarification (2026-12-22): inactivity applies to arbitrary watched files/patterns, not task status or workflow interpretation; ONE reminder per quiet period, rearmed by matching filesystem change.

Owner confirmed (2026-12-22): watcher/timer --add saves the definition AND starts immediately using existing foreground/background choice; subsequent git-harness run restores it. Stop pauses runtime workers while definitions remain for restoration, as stated in the owner travel/restart use case. Exact --remove and MCP interactive semantics still require concrete planning.

Owner confirmed (2026-12-22): MCP run may start the interactive agent in a NEW tmux window; TUI and MCP streams remain separate. Remove-definition runtime semantics question pending. Reviewer/2 assigned bounded read-only readiness research: saved-trigger restoration via existing managed-run registration confirmation without blocking native hooks/endpoint startup; inspect base2fb27620, coordinate source citations with active075, no product edits.

Technical MCP choice proposed, not authorized: official plain mcp==2.4.0 (no extras) published wheel supports modern+legacy stdio; SDK declares13direct base dependencies before transitive resolution, no stdio-only extra. This is a material dependency addition to name explicitly in final owner specification approval; no installation/product change is authorized by discovery alone. Read-only official evidence in reviewer-1-mcp.md. Fifth interview question (--remove definition+stop versus definition only) pending; no additional discovery questionnaire round without owner agreement.

Reviewer/2 restoration research complete: probes/TASK-074-manual-feedback-discovery/reviewer-2-trigger-restoration.md. Existing Core launch receipt confirmation can restore detached workers outside hooks; saved-definition edits must be excluded from runtime identity/equality while preserving all existing identity/endpoint guards. Owner proposal retains agent.json configuration; specification will require safe separation, no sibling registry needed unless a concrete conflict is escalated. New run only (not every direct-native hook/reload); fresh quiet/schedule clocks, no offline backlog. CLI current native exit semantics and untouched invalid/unknown workers remain required.

Owner confirmed (2026-12-22): --remove deletes the saved definition AND stops only its matching verified owned worker. Owner renames proposed --add to --save, without changing save-and-start/restore behavior. No new compatibility alias. All five interview choices are answered. Initial review assigned reviewer1 because reviewer2 is reviewing TASK075; no correction-loop reassignment or self-review.

Manager closure (2026-12-22): completed after independent reviewer1 PASS exact draft ddf6436f4e5755f1ea7c51f94f5cb44974529618, no blocker/debt. Owner note and five explicit answers confirm discovery scope; packet has full proposed contracts/examples and reserved36-point implementation plan. CHANGE018 remains draft and its new features/MCP dependency require final owner approval; no implementation authority is inferred from discovery closure. TASK075 current-contract corrections independently closed exact8fad202d. No additional tasks/backlog or process artifacts.

Owner approval recorded (2026-12-22): approve independently PASSed exactCHANGE018 packet ddf6436f, including plain officialMCP SDK/required locked dependencies and36-point plan. Canonical076–081 allocated;076 assigned, later tasks queued by dependencies. This resolves the historical approval-pending state; no new-feature work began before approval. Current-spec application still waits for all required closures.
