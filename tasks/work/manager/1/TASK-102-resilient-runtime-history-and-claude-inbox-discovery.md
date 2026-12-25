---
id: TASK-102
title: Investigate resilient launch and history with native Claude inbox messaging
priority: 1
points: 5
estimate_status: resolved
worker: manager/1
reviewer: reviewer/1
specs: ["git-harness/FEATURE-001", "git-harness/FEATURE-002", "git-harness/FEATURE-003", "git-harness/FEATURE-005", "git-harness/FEATURE-008"]
depends_on: ["TASK-100", "TASK-101"]
---
# Objective
Investigate owner's 2026-12-25 reliability redesign and produce the simplest evidence-backed proposal and affected contract/task plan. Discovery only; no implementation approval inferred.

## Confirmed owner decisions
- Investigate Claude cross-session Inbox Socket (CLAUDE_CODE_MESSAGING_SOCKET), exported to hooks/children and visible as Peer address. Prefer reliable native messaging over experimental Channels dependencies. Existing other four native integrations work; no terminal emulation or unrelated replacement.
- Launch must survive reboot, killed processes and closed terminals/tmux. Read latest harness from .harness/agent.json; if absent create/setup and ask which harness. Explicit --harness chooses requested client regardless of prior client, synchronizing supported history. Investigate requested bare git-harness and git-harness --harness H forms as well as existing run command.
- A genuinely running session in this folder should produce a warning and continue/cancel choice; owner may stop it or choose to proceed. Stale/unverifiable private runtime proofs must not permanently block ordinary launch. Investigate removal or substantial simplification of .agent.json.runtime and history/.index.json.runtime. Do not retain current mechanisms merely because current tests encode them.
- Common .harness/history must stay current despite missed start/end hooks. Investigate incremental synchronization every 1 or 5 seconds during managed operation, plus catch-up on next invocation after failure/reboot; determine costs and simplest lifecycle. Latest persisted supported native messages/replies must survive; no promise to recover native bytes never written before power loss.
- Default results must be short: Message sent, Timer initialized, and clear short errors. No exposed transport/receipt/owner jargon. Determine exact truthful submission/failure boundaries and preserve useful existing verbose diagnostics; do not equate sent with model completion.

## Scope and authority
Read-only source/docs and narrowly selected current assistant metadata only; synthetic in-memory/local disposable Python controls allowed. No product edits, owner configuration/history/runtime-file mutation, native sessions/model calls/messages/socket writes/process interruption, new dependency/service/framework, published release modification or public private-data artifacts. Live/native research requires a concrete separately dispositioned isolated method. Do not apply previous-boot IDs to current proofs or erase history bindings as recovery.

Manager owns canonical task/aggregate and owner communication. Developer/1 researches documented/native Claude inbox protocol, discovery/lifecycle/ack/permission limits and minimum adapter migration, writing ONLY probes/TASK-102-resilient-runtime-discovery/claude-inbox.md. Reviewer/1 researches runtime/transaction directories, reboot/exit admission and scheduled history simplification, writing ONLY probes/TASK-102-resilient-runtime-discovery/runtime-history.md. Separate contributions; original reviewer can later review independent portions, avoid self-review of own proposed implementation. Existing sessions/manual coordination only.

## Acceptance criteria
- [x] Official Claude interface/current source establishes actual socket framing, discovery, responses/hold/refuse/auth/platform/version limits or precise missing evidence; compare Channels and preserve native policy without invented confirmation.
- [x] Trace each private runtime directory's actual purpose and realistic failure/reboot paths; propose deletion/simplification with required observable behavior and data preservation, not another recovery registry.
- [x] Concrete simple launch behavior covers remembered/explicit/no-harness, real concurrent-session warning/continue/cancel, stale state, reboot/kill/tmux loss, and noninteractive behavior requiring a scoped owner decision only if material.
- [x] Scheduled history proposal covers interval/cost, selected source, partial records/stable prefix, missed end hooks, subsequent startup catch-up, concurrent clients, idempotence and existing-history compatibility with minimal state/processes.
- [x] Concise common success/error examples reflect native submission outcomes; affected human/machine interfaces and affected approved contracts identified. Findings distinguish actual owner evidence, source/synthetic proof, hypothesis and unknown.
- [ ] Minimal coherent design/decomposition and proportional verification receive independent review and owner scope confirmation before implementation; no extra approval loops, private data copies or current-state changes.

## Progress
Active discovery from owner decisions. Official cross-session docs confirm local messaging is available with flag fetching off on supported versions, unlike Channels; exact wire protocol/response semantics still require evidence. Prior manual telemetry setting blocked Channels; clearing .harness did not address account feature availability. Reboot observation: selected old records from earlier boot, Pi activity reports unknown; precise inner failure not yet isolated. No state edit recommended or performed. Current Claude/Antigravity owner manual native delivery successes remain scoped observations.
Source research complete: [runtime/history](../../../../probes/TASK-102-resilient-runtime-discovery/runtime-history.md) at83231215 and [Claude inbox](../../../../probes/TASK-102-resilient-runtime-discovery/claude-inbox.md) atee1c334a. Inbox message envelope/response remains unverified; no protocol acknowledgement requirement is inferred. Next: one bounded isolated consumer observation, then aggregate/contract proposal. Journal removal needs replacement crash-safe saving, NOT necessarily a conversation-format change; no storage-format migration is selected. Mind: recalled manager native-api-before-terminal-workarounds, NORM001, existing TASK096/101; new socket option should replace fragility, not expand UI mechanisms. Capture useful new findings at conclusion.

## Estimation
Manager resolves initial5 for discovery/planning, comparable TASK0965 and0905. This is not release implementation estimation. Material unbounded research escalates/splits; later implementation batch must settle before code. Accepted prior work and elapsed failures are excluded.

## Review request
Pending concrete findings/proposal; discovery acceptance is separate from implementation approval.

## Review

### Manager synthesis source/scope check — reviewer/1, 2026-12-25
**PASS as a discovery proposal; no concrete BLOCKER identified.** Reviewed manager synthesis92bfbaf4 against confirmed owner decisions, the scoped source findings and the privately observed6328642d consumer outcome. This is aggregate proposal review, not implementation acceptance, independent re-review of my own research, task completion or owner scope confirmation. AC6 remains pending owner confirmation/affected packet; no task move or additional Native authority.

The synthesis preserves the requested simple direct Claude path without Channels, broker/dependency or other-client rewrite; remembered/explicit/new-target launch, real-live advisory continue/cancel and new selection;5s managed-parent synchronization/catch-up with parent-death limits; short default submission results and useful verbose diagnostics. Journal removal requires replacement crash-safe saving, not mandatory portable-format migration. Necessary source/import/loss data and old history remain preserved without promoting historical activation records into launch vetoes. Existing files/couplings still require implementation design and proportional qualification; no hypothetical failure requires retaining every current proof.

Actual evidence is stated within bounds: one socket submission, EOF0, exact probe in Native-decorated provider context; mock refusal/forced cleanup means no reply, normal consumer exit or persisted pair claim. Completed supported transport submission is the owner's proposed short-output boundary; it must not be described as application acknowledgement, policy acceptance or model completion. Known errors/partial writes remain distinct and must not trigger automatic retry. Third-party references illustrate framing/finite scope, not vendor protocol guarantees or authority to borrow target credentials.

Material behavior choices are concrete proposals for owner confirmation: live-continue uses a fresh Native SID from saved canonical context without stopping/sharing the old writer; the new selection governs future actions; unavailable catch-up offers a disclosed saved snapshot; noninteractive missing-harness/live-conflict paths fail promptly. Independent source growth is preserved/reported, not silently merged. No additional questionnaire or exploratory Native replay is needed for this synthesis check. Future packet must express machine-field/exit changes explicitly and preserve focused receiving/persistence/restart qualification. Mind: reused NORM001, scoped native outcome/source and corrected journal distinction; no new knowledge capture beyond the existing contributions.

## Decisions
Owner's four decisions are confirmed intent, with 1/5-second schedule and socket as investigated mechanisms rather than already proven implementation. No generic startup approval needed for bounded discovery. Preserve original evidence and live assistant state; do not repeat manual messages or change telemetry to test.

### Bounded native-consumer disposition
Manager2026-12-25 authorizes the exact two-foreground research procedure in developer ee1c334a: existing zero-turn Native-owned preparation then ONE plain2.1.358 consumer on the same disposable profile/cwd, Channels absent, external same-user controller/no borrowed token, one issue-reported candidate line, bounded private response/request retained before classification. Existing confinement/mock/audit/normal-exit and unknown-shape STOP remain. No owner state, real credentials, paid inference, product implementation, global configuration change, new dependency/image pull/build/runtime substitution or extra candidate/retry. Developer may author one small research-local procedure reusing existing fixture methods and Python-only owning controls; obtain independent affected-source check before execution. Native outcome and socket response are distinct observations, not full product qualification.

Environment prerequisite: current docker context is orbstack and installed /Applications/OrbStack.app exists; manager may start that existing runtime normally and inspect only exact approved task100-native:076b9fe6 image. If daemon/image/manifest prerequisite cannot be verified, stop dependent Native research, no alternate host route/new install. Start is infrastructure reuse, not authority to alter owner sessions.

Output interpretation for proposed contract: owner chose short results. Message sent means a completed supported native submission, not model completion; known submission errors remain short errors, partial/unknown write is not silently retried. Absence of an extra receipt must not by itself impose the old verbose uncertainty wording or force invention of a receipt mechanism. Exact upstream wire and silent policy rejection remain findings to disclose in protocol documentation/verbose diagnostics, not a new required broker.

### Current discovery outcome
Manager [synthesis/proposed scope](../../../../probes/TASK-102-resilient-runtime-discovery/FINDINGS.md) records source findings plus ONE actual inbox observation. Exact sent probe reached the fixed provider request with Channels absent/flags off; old strict bare-payload mock rejected Native peer decoration. No reply/normal consumer exit/persisted pair/ack claimed; no extra experiment is needed to establish the basic path. Scope targets simple direct send, advisory launch,5s managed sync/catch-up and short output. Storage-format migration is NOT selected or required by journal removal. AC1–5 discovery evidence prepared; AC6 independent aggregate review/owner scope confirmation pending. No product implementation or additional Native authorized.

### Owner-confirmed discovery handoff — 2026-12-25
Owner confirmed: choosing Continue makes the NEW session the sole target for messages and common-history synchronization; the older native conversation remains untouched. Owner also explicitly agreed to remove duplicated Git Harness ownership machinery, NOT move the same records into another file. These settle the material scope choices in manager synthesis92bfbaf4/PASS3822e48d. No further scope-confirmation hop is required before spec-plan; complete proposed contracts, independent static review, exact packet approval and implementation estimation remain separate.

The new design must not keep owners.json/activation generations/launch-exit receipts under a renamed ledger. Stable agent identity/selected native IDs and necessary durable conversation/read-origin metadata are distinct from duplicated live-owner proof. Native discovery and in-process state replace prior-exit proof for admission. Atomic save/short OS publication serialization and actual timer/watcher resource tracking remain implementation mechanisms, not vetoes on starting a chosen client. Existing history remains intact. Native partial observation and fixedmock limits remain explicit.
Next: manager author complete draft CHANGE-023 and scoped task DAG, reusing the independent research/synthesis checks. No product implementation authorized; no owner-state edits or further Native discovery experiments.

### Owner-requested Native concurrency baseline — 2026-12-25
Owner directs investigation of how each harness behaves when the SAME native conversation ID is opened from multiple terminals in the SAME folder, to determine Git Harness behavior. This differs from multiple independent sessions sharing cwd and from multiple views attached to a shared backend. Hold the proposed unconditional fresh-SID-on-Continue rule until this comparison is complete; latest Git Harness selection as sole message/common-history target and removal of duplicated ownership machinery remain confirmed.

Bounded source/docs comparison for all five supported clients: attach/resume/refuse/fork behavior, idle/busy simultaneous input, shared backend versus independent writers, transcript updates/branch selection, one view exiting, last view/server death/reboot, and version/mode limits. Distinguish official contract, exact inspected source, issue report and unknown; do not infer supported multi-writer behavior from a folder match or successful second launch. No product edits/actual duplicate launch/model calls/owner-session experiments or broad new test matrix. Missing Native evidence requires a concrete proposed isolated method before execution. Developer/1 owns claude-codex-concurrency.md; reviewer/1 owns pi-opencode-antigravity-concurrency.md in existing probe folder. Manager aggregates one compact matrix/recommendation, no duplicate planning database. Native findings may refine resume/attach/fork choices; they do not mandate reproducing upstream data-loss bugs.

This bounded additional discovery retains initial5; a material empirical/method expansion escalates before execution, no elapsed re-estimate. Existing source and inbox findings remain valid, but the final launch policy is not ready for full packet approval yet.
