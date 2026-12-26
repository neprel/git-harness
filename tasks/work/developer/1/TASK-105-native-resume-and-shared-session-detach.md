---
id: TASK-105
title: Use native resume and preserve shared sessions when views exit
priority: 1
points: 5
estimate_status: agreed
worker: developer/1
reviewer: reviewer/1
change: CHANGE-023
specs: ["git-harness", "git-harness/FEATURE-002", "git-harness/FEATURE-003", "git-harness/FEATURE-007", "git-harness/FEATURE-008", "git-harness/FEATURE-009", "git-harness/FEATURE-010", "git-harness/FEATURE-012"]
depends_on: ["TASK-104"]
---
# Objective
Use native resume and preserve shared sessions when views exit.

## Scope
Implement Native mode-aware resume/attach after advisory Continue and adapter-specific frontend/backend cleanup. Do not force newSID/fork, bypass native writer rejection or invent synchronized independent contexts. Reconcile Codex per-launch ownedbackend versus joined/shared backend, OpenCode prior SID-wide managed-quit cancellation and AG standalone/shared mode. Sharedfrontend close must not cancel a conversation or stop backend/otherviews. Preserve explicit Native stop scope and stop only exclusivelycreated unused resources. No new lifetime registry, backend census or ownercredentials.

Approved full023 artifact revision e3c70b8e/PASSfc566720; owner approval b000de1e. Use proposed change contracts during execution, recordedbase for unaffected clauses; current specs apply only after readinessclosure. Preserve logical identity, existinghistory/userconfig/index and acceptedhistoricalevidence. No productwork until managerverifies ONE scopedimplementationestimatebatch and activateseligibleassignment.

## Acceptance criteria
- [ ] Continue uses supported selected-client native resume/attach, preserving explicitsession choice and realNative refusals; no automaticfork/newSID/falseattachment.
- [ ] Codex shared/remote frontend detach leaves joinedbackend/otherconnections alive; trulyexclusive backend resources are cleaned through supported native lifecycle.
- [ ] OpenCode sharedview exit does not issue sessionwide cancel/interrupt; prior1.0.9 rule is explicitly replaced forsharedattachment while explicitNative stop scope remains truthful.
- [ ] AG/Pi/Claude modes and unqualified shared/concurrent behavior are stated accurately; independent writers are not silently merged or owner profiles used to bypass test prerequisites.
- [ ] Owning lifecyclescenarios/source/docs and meaningful sharedconnection/exit/refusal controls pass; fullrequired nativebothOS routes belong108, with any essential componentNative verification confined toexistingapproved mocks.

## Progress
ACTIVE after104 closure70e9a89e. OpenCode slice **783c061b** replaces normal managed-view SID cancellation with bounded read-only ended-frontend/descriptor/backend/origin validation. It rechecks selection after origin IO and around checkpointing; shared busy work, other views and pending input are not interrupted. Explicit Native interruption remains separately SID-wide. Actual owned Python peer/view and loopback API controls cover preservation, before/read/commit selection changes, backend/profile errors and no borrowed workers. Owning exit/launch/API/witness **189 PASS**; exit/readiness **81 PASS** overlap, Ruff and changed-document links PASS. R1 affected source assessment found no additional issue, not component acceptance. The existing Native case oracle now requires both held SIDs active after view0 before fixture-only interruption of both; its execution remains108.

Codex lifecycle has a material supported-method boundary before code changes. Existing launch.run creates a private backend, publishes its socket and unconditionally stops it after its TUI. A validated selected server can support remote resume without stopping a joined backend, but creation alone does not establish exclusive lifetime after publication. Existing loaded/thread APIs expose selected roots, not subscriber counts. No census, private lifetime registry or new detached GH observer is proposed.

Pinned0.180.0 source at cc8ab2ea provides [Native daemon lifecycle commands](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/cli/src/main.rs#L618) and distinguishes [embedded/local-daemon/remote launch](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/tui/src/lib.rs#L1045). The [daemon eligibility policy](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/tui/src/daemon_startup.rs#L65) includes profile/loader and provider restrictions; a wholesale ordinary-launch replacement is not yet established as compatible with the qualified custom-provider route. The [exit dispatcher](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/tui/src/app/event_dispatch.rs#L4925) calls shutdown_current_thread and describes unsubscribe IO; [typed unsubscribe and connection close](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/tui/src/app_server_session.rs#L2605) narrow its interpretation, but the exact called method body is not yet established. Do not infer SID-wide cancellation from its name. Proposed minimum for manager disposition is Native-owned fresh backend lifecycle plus explicit remote join, preserving actual policy/refusal and existing current-recipient/source/resource guards. No Codex flags/runtime edit or Native experiment is made.

The recorded shared-backend callback/current-visible discriminator remains absent in currently inspected hooks/APIs; same PID/socket is not frontend identity. This mandatory mode boundary and fresh-backend lifecycle were escalated to manager before inventing a heuristic or reducing support. Independent adapter mode documentation/checks continue. TASK106 cold/periodic algorithms and107 common presentation remain unactivated; actual bothOS/final modes belong108.

Mind: recalled TASK102 mode distinctions and semtools results from selected binding/worker/oracle notes; historical receipt/lease mechanisms do not authorize023. Full validated contexts and exact resource cleanup still apply. No new shared note is needed for this unsettled Native-method question. No Native coding client/model, owner profile, credentials, dependency, external CI or publication operation ran. Real shared index and direct committed source parity remain preserved.

## Estimation
Initial manager proposal **5 points** is preserved. Developer/1 proposes **5 points**. Native mode-aware resume and frontend/backend lifetime changes reuse existing adapter APIs after TASK-104 replaces old shared state. The bounded work distinguishes Codex exclusive backend from shared attachment and replaces OpenCode shared-view cancellation with detach while preserving explicit stop scope and truthful AG/Pi/Claude limits. TASK-093 (8) was broader coupled cancellation, startup and status work; TASK-092 (5) is a useful bounded native-launch compatibility comparison. No new daemon, lifetime registry or unqualified authenticated-mode proof is included. Final bothOS qualification belongs to TASK-108.

This is the single approved CHANGE-023 batch proposal. It adds no scope and grants no implementation or Native authority. Reviewer/1 has one agreement/counter response; manager verifies the settled full batch before activation. Mind: recalled TASK-102 source/mode limits, NORM-001 and the completed comparables; no new knowledge capture is needed for estimation.

Reviewer/1 agrees **5 points**, 2026-12-25, in the single six-task CHANGE-023 response. Agree5: after104 this is bounded Native resume/detach and backend-lifetime adaptation;0938 included broader startup/status/cancellation coupling. Keep unsupported modes truthful and escalate a materially new method gap rather than adding a registry. Initial manager/developer proposal and scope history above remain. This settles estimation only; manager verifies the committed batch before activation, with no implementation, Native or product acceptance implied.

## Review request
Pending component/integration submission through normal firstreviewinbox; component acceptance doesnot imply finalNative/release qualification.

## Review
Pending.

## Decisions
Ownerapprovedexact023packet; task-estimate/activation remains separate. No duplicateproof/receipt/substituteframework or silentrequirement/gate waiver.


## Manager activation
Proceed with the smallest Native mode-aware resume/attach and shared-view detach correction. Preserve104 current-action target/recipient guards, completed-submission semantics and exact creator-worker cleanup. Distinguish actual frontend from backend: shared app-server PID/socket alone is not current-view selection. Reconcile the recorded Codex shared cross-SID/clear and AG same-endpoint mode limits through existing Native information; state any unsupported mode honestly and escalate a mandatory unresolved behavior, never silently remove approved scope or invent a frontend proof registry. No unconditional fork/newSID or bypass of Native writer refusal.

Replace OpenCode SID-wide managed-quit cancellation only as approved for shared attachment; retain truthful explicit Native stop scope and exclusively owned resource cleanup. Do not stop a joined backend or another view. Use existing adapters/APIs and necessary owning lifecycle/process/socket controls; actual bothOS/final qualification remains108. Existing approved isolated mock methods apply; no owner session/profile, real credential, paid inference, new dependency, broad process/backend census, CI push or publication. Material unsupported Native method/contract/effort changes escalate before expansion; routine concrete corrections need no per-file grants.

Preserve committed104/103 evidence and the real shared index, use actual filesystem bytes/explicit trees for source parity, and commit meaningful source/task handoffs. Initial submission goes to normalreviewinbox; original reviewer handles direct corrections. No106 periodic/cold algorithm or107 presentation implementation is activated here. Mind: recall102 pinned concurrency findings,104 shared backend and exact resource decisions; capture only a genuinely reusable new fact.


### Codex Native lifetime route disposition
Manager2026-12-26 dispositions the concrete105 lifecycle gap. A newly created private backend can later acquire another view; creation alone and loaded-thread inventory do not prove exclusive use at cleanup. Do not preserve the old unconditional postpublication stop, add a subscriber census/registry, or claim indefinite orphan preservation as successful lifecycle management. A validated existing selected backend may be joined through supported remote resume and detached without stopping that backend. Exact exclusively created startup-failure resources before publication may still be cleaned.

Proceed with a bounded assessment of the already pinned0.180 Native daemon/remote path and the actual shutdown_current_thread implementation/call chain. Establish its selected HOME/profile, loader/OSS/gateway/policy compatibility and real detach semantics using existing source and owning controls; do not replace the qualified private route wholesale based only on CLI availability or an unsubscribe comment. If the existing Native-owned lifetime path supports the required inputs, implement the smallest adapter use under this assignment without another routine method grant. No Git Harness daemon, new dependency, broad source hunt, alternate Native version or owner profile is authorized. Actual Native qualification remains108 under approved isolation/mocks.

If those specific inputs or detach behavior cannot be supported, stop only the affected path and report the concrete missing capability/affected required mode for scope disposition; do not silently force a different profile/model/backend or bypass Native refusal. Shared cross-SID/current-visible identity remains limited to actual Native evidence: retain explicit GH selection and the104 takeover guard rather than inventing a discriminator. State supported versus unqualified modes honestly; unsupported automatic view tracking is not established by backend existence. Continue independent105 work, including the reviewed OpenCode detach correction.


### Explicit fresh Codex bootstrap
Manager2026-12-26 permits the smallest supported Native thread/start bootstrap ONLY when the typed launch workflow has already chosen a genuinely fresh conversation with no requested/saved/imported SID. A shared-backend SessionStart callback cannot identify which terminal created a root; keep104's cross-SID guard and do not infer identity from loaded-root counts or list differences. Establish the pinned API's zero-turn creation/configuration semantics first, then create through the actual receiving Native backend, retain its real returned SID in parent RAM and attach the TUI to that exact SID. This is explicit fresh creation, not automatic fork/newSID on Continue or resume.

Preserve selected cwd/HOME/profile/config/model/gateway/policy inputs through the supported Native request; no hidden default substitution, prompt/model turn, invented ID, registry or new public selector. Existing requested/saved/imported SID paths attach without creating another thread. Validate exact backend endpoint/process/profile/version and strict correlated creation response; an unknown/partial creation result must not cause blind duplicate creation or fallback. TUI failure does not authorize deleting an existing conversation or stopping a shared daemon.

Proceed within105 after the bounded pinned-source fit and owning RPC/launch/config/refusal controls; no additional routine grant is needed. If required configuration or zero-turn semantics are unsupported, report that exact limitation before changing behavior. No Native experiment, new framework/daemon, broad source hunt or106 history algorithm is authorized by this clarification; actual Native qualification remains108.
