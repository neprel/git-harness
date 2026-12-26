---
id: TASK-105
title: Use native resume and preserve shared sessions when views exit
priority: 1
points: 5
estimate_status: agreed
outcome: completed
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
- [x] Continue uses supported selected-client native resume/attach, preserving explicitsession choice and realNative refusals; no automaticfork/newSID/falseattachment.
- [x] Codex shared/remote frontend detach leaves joinedbackend/otherconnections alive; trulyexclusive backend resources are cleaned through supported native lifecycle.
- [x] OpenCode sharedview exit does not issue sessionwide cancel/interrupt; prior1.0.9 rule is explicitly replaced forsharedattachment while explicitNative stop scope remains truthful.
- [x] AG/Pi/Claude modes and unqualified shared/concurrent behavior are stated accurately; independent writers are not silently merged or owner profiles used to bypass test prerequisites.
- [x] Owning lifecyclescenarios/source/docs and meaningful sharedconnection/exit/refusal controls pass; fullrequired nativebothOS routes belong108, with any essential componentNative verification confined toexistingapproved mocks.

## Progress
CLOSED successfully after independent105 acceptance2b419ddc. Final source **400b2c05** consumes the reviewed **65f4523a** shared-lifecycle bundle; OpenCode detach was introduced in **783c061b**. Accepted103/104 source/history and settled5-point scope remain preserved. No Native coding client/model, owner profile, credential, dependency, external CI or publication operation ran.

Codex uses Native-owned daemon start/reuse or the validated selected endpoint, then closes only its remote TUI/client. Fresh creation uses supported zero-turn thread/start with the receiving cwd/config and actual returned SID; requested/saved/imported SID paths do not create a replacement. Native's own effective permission/trust policy remains unchanged. Exact protected endpoint/kernel process/profile/version and named provider environment are checked. Unknown creation is not retried; no shared daemon stop, endpoint removal, conversation deletion, subscriber census or GH daemon is introduced.

The launch-only frontend observation stays in RAM and is separate from the backend action owner. Parent/helper publication uses the original selection and CAS; a delayed startup cannot overwrite a newer selection. MCP confirmation reuses the owning frontend/recipient observation under one remaining Budget. Shared hooks go through guarded ordinary discovery; only validated publication owner_changed is a nonfatal explicit-selection notice. Verified shared End acknowledges observation without reading current owner/history/workers. Other malformed/unverified errors remain failures.

Zero-turn same-SID resume is distinct from fresh replacement. A causal writerFalse/current-root control exposed fresh-first replacement;400 checks the current protected endpoint first in one read-only connection. A present root needs unique exact membership and complete legacy-empty history; paginated/unknown/refused/malformed cases never fall through to fresh. Not-loaded alone is insufficient: fresh still requires supported source/index/sidecar absence, empty canonical basis and inactive writer. Empty planning and finalization run Native IO outside publication locks and recheck descriptor/history pin. No cursor/events/source are manufactured. Nonzero Native exit remains nonzero even when finalization/cleanup also fails.

OpenCode normal managed detach preserves backend work, pending input and other views; explicit Native interruption remains SID-wide. Owning loopback/process controls require zero detach POST and retained busy sessions. Native fixture source keeps receiving/context/prefix/normal-exit oracles, verifies actual frontend separately from preserved backend/another API connection, and distinguishes newly parent-restored worker cleanup from external CLI timers. External cleanup uses exact fixture-created handles; a pre-cleanup closed worker records actual Native status without inferring its cause. Only exact case-created private daemon processes are cleaned after all views. No second rendered TUI or independent-writer synchronization is inferred.

Verification: coherent65 unit/integration **7670 PASS /1 unchanged required TASK106 Pi cold-import FAIL /5 Native deselected**,184.32s; no other failure. Final affected Codex/launch/MCP/Run checks **1457 PASS**,36.27s; global Ruff and affected documentation links PASS. Earlier full-run10 failures were classified: seven obsolete tuple test doubles, invalid-plan status corrected to6, planning mutation now pin-conflict6, and the unchanged Pi dependency. No failing test is skipped, relaxed to pass or represented as full green. The original new-F Pi test/input/strict prefix expectations remain unchanged under ebb9a0ef;106 must resolve them before common final gates.

R1 affected65 and400 source checks found no additional issue; these are scoped discussion, not formal component acceptance. Actual changed-mode Native/bothOS, packages/CI and final qualification remain108. Codex shared callback/current-visible discrimination remains limited to actual Native evidence and explicit GH selection;104's cross-SID guard remains. AG authenticated/shared modes remain distinct from the standalone custom-provider fixture. No profile/feature workaround or silent qualification claim is added.

Mind: reused102 mode/source and104 resource/context decisions; semtools selected binding/helper/runtime-identity notes. Captured the novel view-lifetime/current-empty-root precedence lesson in [native-view-and-empty-resume.md](../../../agents/developer/.notes/native-view-and-empty-resume.md), with pinned source, synthetic evidence and Native108 limits. Shared alias/index and direct committed source parity remain preserved.

## Estimation
Initial manager proposal **5 points** is preserved. Developer/1 proposes **5 points**. Native mode-aware resume and frontend/backend lifetime changes reuse existing adapter APIs after TASK-104 replaces old shared state. The bounded work distinguishes Codex exclusive backend from shared attachment and replaces OpenCode shared-view cancellation with detach while preserving explicit stop scope and truthful AG/Pi/Claude limits. TASK-093 (8) was broader coupled cancellation, startup and status work; TASK-092 (5) is a useful bounded native-launch compatibility comparison. No new daemon, lifetime registry or unqualified authenticated-mode proof is included. Final bothOS qualification belongs to TASK-108.

This is the single approved CHANGE-023 batch proposal. It adds no scope and grants no implementation or Native authority. Reviewer/1 has one agreement/counter response; manager verifies the settled full batch before activation. Mind: recalled TASK-102 source/mode limits, NORM-001 and the completed comparables; no new knowledge capture is needed for estimation.

Reviewer/1 agrees **5 points**, 2026-12-25, in the single six-task CHANGE-023 response. Agree5: after104 this is bounded Native resume/detach and backend-lifetime adaptation;0938 included broader startup/status/cancellation coupling. Keep unsupported modes truthful and escalate a materially new method gap rather than adding a registry. Initial manager/developer proposal and scope history above remain. This settles estimation only; manager verifies the committed batch before activation, with no implementation, Native or product acceptance implied.

## Review request
Initial owning component review requested for final runtime **400b2c05c4cf03faa4df8445fdaef5ed544f13e3**, including unchanged reviewed65f4523a and OpenCode783c061b scope. Review Native-owned backend lifetime, exact requested-SID/fresh separation, current empty-root precedence, frontend/backend association, callback refusal/End behavior, exact worker scope and preserved status/config/history guards. Source and fixture alignment do not claim actual Native mode execution.

Evidence is scoped:65 full unit/integration7670P plus ONE unchanged required106 Pi failure/5 Native deselected; final affected1457P, global Ruff and document links. Reuse prior affected assessments only for unchanged paths. The dependent fresh-F Pi input/test and strict suffix/prefix/projection checks remain intact;106 owns its correction, with no skip/waiver/full-green claim.105 does not include106 cold/periodic algorithm or107 common presentation.108 retains required actual Native/bothOS/packages/CI/final gates and unqualified shared-visible modes. No acceptance or release/publication is asserted by this submission.

Mind capture/source limits are recorded above; real shared index and owner files remain preserved. Task administration commit is distinct from tested product source. No extra Native/test/package freshness replay is requested by this handoff.

Manager2026-12-26 assigns initial105 review to reviewer/1 at exact400b2c05, preserving the scoped coherent65 and final affected1457 evidence. Reuse existing affected assessments; no Native/freshness replay is requested. The unchanged required106 Pi failure and actual108 mode/bothOS/final gates remain open, not waived.

## Review
ACCEPT — reviewer/1, 2026-12-26. Independently reviewed exact component **400b2c05c4cf03faa4df8445fdaef5ed544f13e3** against approved CHANGE-023 and TASK105 scope, reusing the completed affected-source discussions. All five owning criteria pass. No remaining blocking or nonblocking component finding.

Verified Native-owned Codex backend start/reuse and exact requested-SID attachment; fresh creation is limited to the explicitly selected fresh workflow, uses the actual returned zero-turn SID and receiving configuration, and never retries an unknown result. Actual remote frontend association remains separate from backend ownership and stays in RAM. Closing a view does not stop the joined daemon, remove its endpoint or borrow other workers. Parent/helper publication and MCP confirmation retain recipient, ancestry and selection checks. Complete current empty-root evidence takes precedence over fresh replacement; unknown/paginated evidence refuses, while the separate cold fresh exception retains source/index absence, canonical-empty and inactive-writer checks. Planning/finalization Native IO runs outside mutation locks with final pin/descriptor checks.

OpenCode detach now preserves shared execution/pending work and does not issue session-wide interruption; explicit Native interrupt remains separate. Claude/Pi independent-writer limits and Antigravity standalone/authenticated-shared distinctions are stated without invented synchronization or credentials. The reported Codex status defect is resolved at **3c3c42d6**: cleanup/history failure cannot replace a normalized nonzero Native status. Existing callback takeover, strict wire/error uncertainty, source/prefix, exact worker and unrelated configuration guarantees remain.

Evidence reused within scope: coherent **65f4523a** unit/integration **7670 PASS / 1 unchanged required TASK106 Pi failure / 5 Native deselected**; final affected **1457 PASS**, global Ruff and affected-document links. This is not full-green or actual Native proof. The original fresh-F Pi cold-import test/input/assertions remain required in TASK106 under **ebb9a0ef**. Source-aligned Native fixtures distinguish backend/other API connection survival from a second rendered TUI, and parent-restored worker cleanup from independently created external timers. Their changed actual execution, shared-visible modes, bothOS, packages/CI/privacy and final gates remain TASK108; periodic/cold history remains TASK106 and presentation remains TASK107.

No reviewer test freshness replay, Native operation or product edit was performed. Mind: reused native mode/lifetime, immutable read-source/current-selection and exact resource lessons, including the submitted developer note; no additional reusable capture is needed. Acceptance is component-only; manager closure and later task gates remain separate.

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


## Manager closure
Closed successfully2026-12-26 after independent2b419ddc ACCEPT/all five105 owning criteria/zero remaining component findings at exact400b2c05. The reviewed native-owned backend lifecycle, exact SID attachment, same-SID empty-root precedence, frontend/backend separation, shared detach and exact resource/status guards satisfy component scope. Reused65 coherent7670P/1 explicitly required106PiF/5 Native deselected and final1457/Ruff/docs evidence; no actual Native execution, full-green or release claim. No debt or extra gate created.

TASK106 remains active underd120ad96, including the unchanged new-F Pi cold-import case; TASK107 and108 remain queued by dependencies. Actual changed-mode Native/shared-visible behavior, bothOS, package/coverage/privacy/final gates remain required in108 and are not accepted here. No further105 work absent a concrete finding. Preserve accepted source/evidence, user/history/config, Native policy and real shared index. Mind: reused Native view lifetime and empty-resume note; no new duplicate capture needed.
