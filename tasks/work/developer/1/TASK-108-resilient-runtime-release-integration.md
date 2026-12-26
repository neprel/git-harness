---
id: TASK-108
title: Reconcile history-runtime simplicity and Claude Inbox release
priority: 1
points: 8
estimate_status: pending
worker: developer/1
reviewer: reviewer/1
change: CHANGE-023
specs: ["git-harness", "git-harness/FEATURE-001", "git-harness/FEATURE-002", "git-harness/FEATURE-003", "git-harness/FEATURE-004", "git-harness/FEATURE-005", "git-harness/FEATURE-006", "git-harness/FEATURE-007", "git-harness/FEATURE-008", "git-harness/FEATURE-009", "git-harness/FEATURE-010", "git-harness/FEATURE-011", "git-harness/FEATURE-012", "git-harness/FEATURE-013"]
depends_on: ["TASK-103", "TASK-104", "TASK-105", "TASK-106", "TASK-107", "TASK-109"]
---
# Objective
Integrate and qualify resilient native runtime patch release readiness.

## Scope
The owner narrowed this release to history synchronization and Claude native messaging. Compare the candidate with published1.0.9 source5d080849, retain those two outcomes/only required dependencies, and restore working non-Claude launch/discovery/messaging/lifecycle disturbed by the broader refactor. Accepted historical verdicts remain; current delivery inclusion is separate.

History: managed5s sync/startup catch-up, stable complete Native records, existing events/losses/import projection and crash recovery. Claude: native Inbox with normal policy, receiving/reply/complete USER history, general MCP/settings preservation. Runtime-family/duplicated ownership removal remains REQUIRED. Exclude unrelated daemon/thread creation/shared-detach/new CLI-output expansion; any resource adjustment must be a minimum dependency preserving existing behavior. Latest-client tests use actual capabilities, never version pins.

Current work is read-only reconciliation. Propose concrete keep/restore/minimal dependencies; manager reconciles FULL artifacts and ONE affected remaining estimate before implementation/revert/Native. No new deps/workflows/matrix/owner profiles/paid inference. Manager retains external CI/build/spec/tag/PyPI/cleanup.

## Acceptance criteria
- [ ] Coherent candidate delivers history/runtime simplification and Claude Inbox: both generated runtime families/duplicate ownership machinery removed, necessary history/recovery data retained minimally, working non-Claude behavior preserved and old release/user state immutable.
- [ ] Claude Inbox submission/receiving/reply/fresh/resume/clear/imported/busy and complete USER/history qualify under normal policy/approved isolation; general MCP remains.
- [ ] Managed periodic/startup/final history covers active/cold/missed-exit suffixes, branch/import/loss/idempotence/atomic recovery without redesigning other messaging/lifetimes.
- [ ] Existing portable/four cells85%branch/Native regressions/fresh29 packages-parity-licenses/privacy pass without extra matrix or version gates.
- [ ] Existing seven-job/three-final-SHA-green/build-only/independent-readiness gates pass at finalsource; earlier results reused only for unchanged scope.
- [ ] Narrowed reviewed change application/archive and manager-owned publication/provenance/cleanup remain unchecked until actual delivery.

## Progress
OWNER STOP: developer/reviewer stopped. Manager-only spec/task review requested; no worker restart, product edits/reverts, tests or Native execution. Current product checkpoint remains d8a9bc63; published baseline5d080849/v1.0.9. Initial/prior/incorrect-scope estimates remain historical; current estimate pending after844c89af.

Owner goals: Claude Inbox; remove both generated runtime families/unnecessary unstable constraints; poll Native history sources every5s without UI freeze, no persistent per-source checkpoint store, chronological merge. Existing full packet's checkpoint/strict-divergence requirements conflict and must be revised.

Actual completed prior scopes:103 Inbox and109 USER decoder accepted;106 five-second serialized loop/cold readers accepted under previous checkpoint design; wider candidate localClaude3/AG2 pass. Runtime-family removal still incomplete (session/history/origins generate them), new timestamp collector/merge not implemented and large-source performance unverified. Unrelated105/client runtime changes need behavior-preserving reconciliation. No final readiness/release credit.

Next is a concise revised spec/task plan from manager review, preserving existing content/Native IDs and identifying minimum storage/dedup/recovery needs without recreating runtime trees. No blanket reset or future-client redesign. Review findings/source pointers are in CHANGE023; no new proof inventory or worker assignment.

Mind: scope correction and behavior-versus-bookkeeping lesson reused. Owner's new history direction is recorded as requirement, with timestamp uniqueness/WAL concerns kept as small technical recommendations rather than a new framework.

## Estimation
Initial manager proposal **8 points** is preserved. Developer/1 proposes **8 points**. Consume accepted TASK-103–107 and align their changed-property Native fixtures with the existing bothOS suites and seven-job release route. TASK-100 (8) and TASK-095 (8) are completed comparisons for coupled Native/lifecycle/history integration, fresh offline packages, source/privacy checks and exact-source readiness. This includes meaningful fixture adaptation and actual new-mode qualification but excludes reimplementing the component algorithms, repeated freshness proofs, unbounded diagnostics or a new matrix. A newly exposed material product/method gap requires disposition before expansion; the estimate does not waive any final gate.

This is the single approved CHANGE-023 batch proposal. It adds no scope and grants no implementation or Native authority. Reviewer/1 has one agreement/counter response; manager verifies the settled full batch before activation. Mind: recalled TASK-102 source/mode limits, NORM-001 and the completed comparables; no new knowledge capture is needed for estimation.

Reviewer/1 agrees **8 points**, 2026-12-25, in the single six-task CHANGE-023 response. Agree8: changed-property fixture integration, bothOS Native qualification and the established package/privacy/exact-source readiness route are comparable to100/095. Component algorithms and elapsed CI/acquisition time are excluded; material new gaps require disposition. Initial manager/developer proposal and scope history above remain. This settles estimation only; manager verifies the committed batch before activation, with no implementation, Native or product acceptance implied.

Affected batch after TASK-109 creation95c457be: developer/1 proposes **8 points** for remaining TASK-108 integration, preserving initial8 and the earlier agreed8 history. Consume accepted103–107 plus future109; retain existing fixture receiving/history/normal-exit, bothOS/modes, portable85%, fresh29, privacy and manager-owned exact-source delivery gates. TASK-100/TASK-095 (8 each) remain completed integration comparables. TASK-109 owns the newly split Inbox codec/lineage algorithm and its controls; no accepted component or elapsed diagnostic/CI work is re-estimated. This ONE109/108 proposal settles prerequisites only;108 is paused pending109 closure and manager activation.


Reviewer/1 agrees **8 points** for remaining108 in this ONE affected109/108 response, retaining initial8 and prior agreement. TASK-100/TASK-095 (8 each) remain proportional for changed Native fixtures, bothOS qualification and the established package/privacy/exact-source gates. TASK-109 owns codec/lineage algorithms; accepted component work and elapsed diagnostics/CI are excluded. All existing final gates remain. Estimation is not readiness acceptance or authority to resume the paused Claude route; manager verifies settled records and dependencies.

Owner-narrowed remaining scope e1739895: developer/1 proposes **8 points**, preserving initial8 and all prior settled history. Start from accepted Inbox1bfd93d2/common+non-Claude baseline5d080849; reconcile only selected parent5s/startup/cold history and109 cursor continuity, with minimal original-source/selection and canonical-context read seams. Restore excluded owner-removal/daemon/thread/detach/Pi-address/general-output architecture. Completed106 (8) is the history orchestration/read-compatibility comparison;100 (8) covers integration, bothOS/package/privacy/exact-source gates. This estimate includes the bounded baseline reconciliation and required qualification, not re-estimation of accepted103–109 algorithms, elapsed failures or repairs to excluded architecture. Concrete grouped source boundaries and verification are in the current [reconciliation plan](../../../../probes/TASK-108-runtime-boundaries/FINDINGS.md#current-owner-narrowed-reconciliation-plan). One affected reviewer response settles/counters this remaining task; no product/revert/Native authority follows from this proposal.


Reviewer/1 agrees **8 points** in the ONE owner-narrowed remaining-scope response, 2026-12-26. Read-only scope assessment of proposal **c38bbec3** found no blocking dependency issue: anchor1bfd93d2 keeps103 Inbox on the released common/non-Claude architecture, and the five selected shared seams are tied to history scheduling, validated cold reads,109 lineage/import continuity, original-source final catch-up or explicit saved-context choice. Baseline action/lifecycle safeguards and corresponding tests return; no wider daemon/detach/owner-removal or action-discovery redesign is included. These are implementation boundaries to verify against the narrowed packet, not acceptance of unimplemented behavior.

Completed TASK-106 (8) and TASK-100 (8) are proportional for bounded history re-integration/read compatibility plus existing Native/package/privacy/exact-source qualification. Initial8 and previous agreements remain historical. This estimates remaining adaptation and integration only; accepted algorithms, elapsed diagnostics and repairs to excluded architecture are not re-estimated. No extra matrix or proof gate is added; all required final gates and truthful source-scoped evidence remain. Manager must reconcile the full narrowed artifacts and verify this committed prerequisite before implementation/revert/Native activation. Mind: reused NORM-001,101/106 continuity decisions and the recorded owner scope correction; no duplicate capture.


Scope correction after the crossed reviewer response **34553d16**: owner reaffirmation **a5b1052e** keeps removal of the agent-runtime/index-runtime families and redundant owner/generation/receipt machinery. The preceding response relied on the now-superseded c38 baseline-record restoration assumption, so it does **not** settle this corrected scope or authorize implementation. Preserve its history and the initial/prior points; estimate_status is pending until the developer revises the concrete dependency plan/proposal. Reviewer/1 will give the bounded affected response to that revised scope; no new numerical vote is made here. Preserve non-Claude behavior, not the excluded bookkeeping, with necessary data/crash recovery retained purposefully. Product/revert/Native work remains held.

## Review request
Pending component/integration submission through normal firstreviewinbox; component acceptance doesnot imply finalNative/release qualification.

## Review
Pending.

## Decisions
Ownerapprovedexact023packet; task-estimate/activation remains separate. No duplicateproof/receipt/substituteframework or silentrequirement/gate waiver.


## Manager activation and delivery separation
Prepare the coherent next available1.0.x candidate, verifying version availability first. Preserve immutable1.0.9, current dependencies/workflows/protection and accepted component evidence. Reconcile existing Native fixtures with real Inbox/submission, selected-source periodic/cold recovery and Native-owned shared backend lifetime. Keep receiving/provider/reply/persisted-history/normal-exit and exact-resource proofs separate from completed CLI submission; no old Channels/generation oracle or successful socket write alone substitutes for them. Maintain truthful mode limits and all approved required gates.

Necessary changed-case local Linux Native verification is authorized ONLY through existing approved Docker isolation, canonical fixed model mocks, official prepared latest-client recipe, bounded watchdogs and private failure retention. No owner mounts/profiles, real credentials, paid inference, network-policy weakening, substitute provider, extra matrix/framework or unbounded replay. Pin coherent source/fresh installed package bytes before a case; retain decisive already-computed selected request/history/schema facts through existing failure-private routes before controlled cleanup when needed. Do not copy whole profiles or create redundant receipt inventories. A failure requires concrete classification and minimum owning correction/controls before justified changed-source verification; unchanged retry and material method/product gaps follow PLANNING intervention.

Run necessary portable/coverage/lint/docs and fresh offline wheel/sdist checks. Prepare a concise exact-source handoff with outcomes, actual limits, source/package parity and bounded changed-material privacy assessment. Stop extra Native/freshness work after adequate preparation; no self push/dispatch/watch/tag/publication/spec application. Manager owns external bothOS/seven-job route, three exact-final-SHA greens, build-only identity/artifacts and release delivery; reviewer owns independent verdict. No AC/future-delivery credit before actual evidence.

Routine fixture/source corrections within this approved scope need no per-file/case grant; new protocol/authority/format/dependency/method or material effort changes escalate before expansion. Preserve all accepted103-107 source and required new-F Pi regression, owner files, history and real shared index. Commit meaningful source/task handoffs; source and administrative revisions stay distinct. Mind: reuse102 Inbox evidence limits,104 exact context/target/resource decisions,105 Native lifetime/empty-root and106 owning discovery/module lessons; retain only useful novel failures, not routine logs in Git.


### Bounded actual Claude busy Inbox coverage
Manager2026-12-26 approves the concrete adaptation of the SAME existing direct-TUI node to preserve008/011 actual idle/busy receiving coverage after retirement of the obsolete busy-refusal oracle. Keep one Native foreground, Channels absent, disposable feature/telemetry-off setup and unchanged isolation. Send the existing first PAYLOAD, hold its finite mocked main reply, positively observe the actual current Native BUSY state, then submit the existing RESUME_PAYLOAD exactly once. Require the completed submission0/short success independently of later receiving. Release the first fixed reply, then require the existing strict second-main prior pair plus exact new literal before returning RESUME_FIXED.

Reuse the ordinary finite allowance: exactly two required main receiving calls, optional unique existing validated titles, total at most four. This raises only this existing direct node's prior two-request allowance; no new node/matrix/Native process, real inference, policy override or generic quota opening. Unknown context/duplicate/malformed requests remain refused and privately retained before classification. If Native holds/refuses/drops the second message, or no receiving context follows, record that actual result and stop; do not retry or generalize policy acceptance.

Require normal exit0, explicit direct-session checkpoint with exact four events/prefix/provenance and repeat idempotence. Retain current-recipient no-write negatives and owning queue/partial/error controls. No promise about other inbound policies or shared modes follows. Use causal source/fixture controls and direct reviewer source assessment before the necessary changed-case execution already authorized by108. This is bounded fixture integration within the agreed task, not a new component algorithm or gate waiver.


### Ordinary Claude diagnostic approach after three failures
Manager2026-12-26 dispositions PLANNING intervention after the three progressive ordinary-case failures (prep fresh frame, fixture pane association, then external timer record). Pause this Native route; independent OpenCode completed-submission correction may continue. Latest receiving MAIN/fixed rendered reply and fresh Native/Core normal0 are scoped positives, not strict durable-pair proof: the timer assertion ran first and selected source bytes were lost during inner cleanup. Actual timer PID ended, but exact retained worker record/substatus is unknown; do not infer a product cleanup cause or parent ownership.

Prepare ONE coherent fixture bundle before another ordinary run: perform strict captured-original postnormal0 pair/prefix/provenance validation before orthogonal external-worker assertions; retain the existing selected-source/basis on a qualifying postexit failure through the established bounded private retainer. Capture only the already selected exact fixture-created timer UUID/process-birth/record status before its assertion/cleanup, using existing private failure output, not a new registry/collector or whole profile. Preserve primary errors and separate any fixture cleanup result from product behavior.

Reviewer source assessment must distinguish the external CLI-created timer from parent-created restored workers. Existing explicit stop/GC may clean ONLY the captured fixture UUID/actual handle, with successor/foreign refusal and truthful reporting; it cannot be relabelled as parent-finalizer success or used to erase a real required product cleanup failure. Keep parent-owned worker lifecycle gates. Classify the actual record expectation from existing contract/source before changing it; do not simply weaken an unknown result.

After this bounded bundle has causal owning controls, coherent source/installed-byte parity and direct affected reviewer check, ONE changed-source existing standard ordinary case is authorized under the unchanged isolation/mocks/watchdog/finite quota. No unchanged retry, parser/geometry or policy weakening. Any new failure stops the route for concrete assessment; a material product gap or repeated unchanged approach requires further disposition. No claim of resume/strict history/complete qualification follows from earlier scoped positives.


### Actual Inbox history mapping gap and bounded design pause
Manager2026-12-26 records the independent retained-source finding from43d94f01: the exact Native file contains the Inbox USER and fixed assistant reply on the selected parent chain. Current Channel-only conversation recognition excludes the isMeta Inbox USER as metadata, so common history contains only the assistant. Persistence is present; missing Inbox family mapping is now supported. The current v3 cursor has already consumed that prefix, so a predicate-only change without consumed-prefix/loss/legacy treatment would be unsafe. No prior cleanup cause or old incident attribution follows. The immediate external timer snapshot was running with its exact row; later fixture cleanup is separate.

Stop further Claude Native execution and codec implementation while preparing the smallest owning design from retained bytes/source only. Define strict supported Inbox recognition and preserved USER representation, full/incremental consistency, cursor-version/consumed-prefix refusal or compatibility, loss accounting and idempotence. Ordinary nonconversation metadata must remain excluded. Do not reset cursors, silently backfill/rewrite canonical history, select by file tail, loosen branch guards or infer a new Native format from an unrelated provider body. No additional Native observation or broad source hunt is needed for the demonstrated family.

This is a material component codec/legacy correctness gap beyond108 fixture integration. Prepare one concise bounded proposal with source/controls and developer/reviewer scope assessment; manager will split and settle only the affected estimate before implementation. Preserve accepted103-107 history and108's original8-point integration scope; no elapsed-work reestimate or gate waiver. Independent OpenCode/other prepared integration work may continue within existing authority, avoiding overlap with the paused Claude source. Actual receiving/reply/Native0 positives remain separate from failed strict canonical history.


### Codec split and remaining estimate prerequisite
Manager2026-12-26 creates109 for the demonstrated Inbox USER mapping/validated cursor-continuity gap. Pause108 product/Native work at its committed checkpoint while ONE affected batch settles109/remaining108; read-only design/estimate is allowed. Initial/prior1088 and accepted103-107 history are preserved. Remaining108 proposal stays8 for fixture/package/actual qualification and delivery preparation, EXCLUDING109 codec/lineage algorithm; no elapsed-work inflation.109 is an explicit new dependency; final release cannot pass without its closure.

Blanket refusal when a valid existing graph-v3 history receives its first unread Inbox USER would defeat the approved latest-history/automatic compatibility outcome.109 must preserve an unchanged validated consumed prefix and append supported unread Inbox through the smallest owning-qualified lineage seam. Already consumed/omitted Inbox USER cannot be silently inserted, backfilled, relabelled or repaired by reset. Such incompatible old bases must refuse precisely. The concrete seam/controls require bounded design assessment before implementation; numbers do not waive this requirement.


### Settled codec dependency verification
Manager verifieda1609707 ONE affected109/108 agreement8/8, successful109 prerequisites103/106 and all21 proposed application bytes unchanged frome3c70b8e. TASK109 is now active for the bounded codec/legacy seam.108 stays paused for product/new Native work until109 successful closure; any previously started owned case may finish under its existing watchdog with actual outcome retained, not be restarted. Remaining1088 excludes109 algorithms and accepted work; final qualification gates are unchanged.


### Resume after109 closure
Manager2026-12-26 verified109 independent65c7d7a2 acceptance/successful closure, all required component closures and remaining108 estimate agreed8. Resume coherent package/portable and bounded changed-source ordinary verification as stated in current Progress. No separate per-file approval or unchanged Native retry. If ordinary passes, other necessary existing changed cases proceed under the approved108 route; exact new failures are classified and stopped before retry.

For the already timed-out OC node, inspect only known owned stopped-case reports/standard diagnostics and already selected buffers read-only. Preserve the container until decisive evidence is exported or shown unnecessary; no broad filesystem/profile hunt, mutation or new Native process. If the watchdog route failed to retain the primary fact, identify the smallest existing failure-retention/source prerequisite correction for disposition before another OC execution. No cause is inferred from elapsed time.

Actual Native busy/direct/resume/clear/persisted pairs, other four clients, parent-death/cold/saved-worker modes, bothOS/seven protected jobs, three exact-final-SHA greens, fresh artifacts/privacy/independent readiness remain open. No component acceptance substitutes for those gates.


### OpenCode timeout evidence approach
Manager2026-12-26 dispositions the concrete failure-retention gap, not an inferred OC product cause. Existing readiness check/result and transcript stay in controller RAM; interrupted pytest can leave TemporaryDirectory before the normal nonzero export. Preserve the stopped known case, with no broad basetemp/profile hunt. Repair only existing routes: overwrite bounded latest readiness CLI/selected facts and current transcript in the existing private controller.json/tui.bin, and invoke existing retain_private_evidence from a finally enclosing pytest.main BEFORE temporary cleanup on failure/interruption. No new collector/schema/timeline, public raw output or per-phase watchdog.

Owning controls must prove interrupted failure retains the decisive latest facts, exact primary exception/status survives observer/retention errors, private bounds/permissions/public exclusion hold and success still has no host private copy. Use existing conditional selected-source rules; forced cleanup is not normal-exit/history proof. Direct affected reviewer source check and coherent case pin are required before execution.

After those controls/checks, ONE existing filtered OC send case is authorized as a changed-fixture diagnostic under unchanged900s/mocks/isolation, seeking normal gate OR the missing private primary fact. This is not an unchanged replay/product-fix claim; another failure/incomplete stops the route for actual classification, with no automatic retry. Existing43 timeout stays UNKNOWN. Independent authorized Claude verification continues without changing its pinned source while running; all other108/final limits remain.


### Observe actual clear publication before recipient assertion
Manager2026-12-26 dispositions the corrected99 failure position and bounded fixture approach. Actual fresh strict pair/Native0/exact external cleanup pass; resumed message and fixed receiving reply also occur. The failure is after clear: Native metadata SID changes while the descriptor still has the captured prior SID on the same socket. current_session's zero-or-multiple result is not proof of bootstrap ambiguity or a product callback cause. Resumed normal0/final original-source pair remain unqualified.

Use an existing bounded READ-ONLY wait for actual publication only while selected logical target/harness/prior SID/socket remain the expected captured selection and fresh same-child/birth/profile/cwd/pane plus new Native SID/IDLE association remains valid. Different frontend/endpoint, third SID, ended/replaced/unknown Native association or exhausted existing budget fails without input/publication. Do not synthesize a descriptor update or treat Unknown as successful recipient refusal. After the actual callback publishes the new SID, require fresh current_session on the same child/profile, then the existing exact captured-original-recipient zero-write mismatch control. No additional keys/send/retry/parser, new watchdog or policy/product guard relaxation.

After causal pending-to-real-publication and foreign/ended/unknown/budget controls plus affected reviewer source check and coherent case parity, ONE changed-source ordinary case is authorized under unchanged mocks/isolation/watchdog. Reuse unchanged adequate product/package evidence at its real scope; no freshness rebuild solely for fixture waiting. A new failure/timeout stops this route with existing decisive private retention. Actual callback nonpublication remains a possible failure, not something the wait may hide. Independent OC evidence correction remains separately bounded by4f68d5b9.


### Existing interrupted handler in eligible Linux retention route
Manager2026-12-26 extends the4f68d5b9 retention prerequisite only as needed: default Linux SIGTERM would bypass Python finally, while the same runner already has NativeInterrupted handling for another qualified route. Reuse that SAME signal/exception handler around inside/report/private-retention-eligible acceptance-cycle execution, restore the prior handler in existing finally, and retain the original143/outer watchdog124 semantics. No ignored signal, new watchdog, timeout extension, general process hook or product signal-policy change.

Before any OC Native diagnostic, require an actual owned Python subprocess SIGTERM control proving exception/primary status, bounded cleanup, existing private copy before temporary deletion and prior-handler restoration; observer/retention errors must not replace the interruption. Preserve success-no-copy/public exclusions and other runner modes. Direct affected reviewer source check/coherent pin remain prerequisites to the already bounded ONE4f case, not an extra execution allowance. SIGKILL cannot be made recoverable by Python finally; no universal retention claim. The old900 inner cause remains unknown.


### Manager Pi diagnostic disposition before another case
Manager2026-12-26 authorizes the minimum existing TEST observer/private-controller refinement for the c68 initial-idle failure. Capture closed discover_current failure class/code/errno/basename/function/line BEFORE its existing catch, plus the exact already-computed selected SDK probe reply within existing wire bounds before validation. No extra query, non-probe/message capture, Native input, public raw body, new collector or product fix. Preserve primary outcome and bounded failure-private retention.

After causal before-catch/primary/privacy/bounds/no-extra-query controls, direct R1 affected check and coherent source/installed parity, ONE existing filtered Pi owned900 diagnostic is authorized: normal gates or retained primary evidence, then STOP on failure/incomplete. Earlier c68 cause remains unknown. This disposition is committed with the current developer checkpoint before any new Pi Native execution; no per-file grant or policy/SDK flag change follows.


### Pi actual producer/request validator correction
Manager2026-12-26 dispositions the demonstrated small108 integration defect: selected probe fails before reply parsing, and the owning extension references same(Object.keys(request), keys) with no definition/import. Preserve the exact existing key-array/request guards using the smallest comparison, not a generic helper framework or broadened input acceptance. Require actual owned Node listener plus the real Python producer RED-to-GREEN, exact one-frame response and malformed/extra/missing/wrong keys, no SDK write or extra query. This is not a1.12 attribution or an earlier-c68 root-cause claim.

After causal controls, normal targeted owning checks/Ruff, direct affected reviewer check and coherent source/installed-byte parity, ONE corrected existing Pi owned node is authorized under unchanged mocks/isolation/watchdog. A new failure/incomplete stops the route; no automatic retry or policy/protocol fallback. Preserve preaction target/SDK/recipient, completed-submission, partial/error/no-retry and exact resource gates. No new algorithm task, framework, Native flag, owner data or external CI is authorized.


### Codex actual-mode Native persistence correction
Manager2026-12-26 selects the bounded fresh bootstrap correction within108, reusing existing Native API, canonical-source locator/codec and105 lifetime guards. Retain the ACTUAL Native-created mode/root/config snapshot from thread/start(cwd only). Only when Native itself selects supported Paginated, request the supported complete includeTurns history read, which Native source materializes before fully hydrating turns. Require exact same SID/cwd/config/non-ephemeral/idle/complete empty result and validate the actual persisted canonical JSONL/index with the existing owning locator/regular-file/decoder BEFORE remote exactSID attachment. A response path captured before persistence may remainNone; never treat it alone or turns[] as durability proof.

No mode/version override, new reader/schema, dummy turn, fabricated file, changed SID, archival workaround, shared backend stop or list-difference identity. Requested/saved/imported SID paths never create replacements. Unsupported actual Legacy/unknown mode or missing/foreign/nonempty/incomplete/mismatched durable source refuses precisely; do not infer c68 mode, force Paginated or claim universal compatibility. Version metadata remains diagnostic-only per561; actual capability/config/source validation governs. Current latest-client tests and inspected source commits are evidence, not product pins.

Owning controls must cover no-rollout until Native materialization, independent sameSID attach before any inference, complete-source validation/config preservation, actual other-mode refusal, wrong/partial/lost/nonempty/changed-peer inputs and no retry. Direct affected reviewer source check and coherent package/source parity precede ONE changed-source existing Codex owned case under unchanged isolation/mocks/watchdog. Retain actual mode/path/completeness facts through existing private observer before classification so a new failure is diagnosable. New failure/incomplete stops this route. If actual Legacy remains the required failing mode, return that exact unsupported capability for disposition rather than expand into an unapproved workaround. This small existing-surface correction does not create a new component algorithm or estimate.


### Pi completed-submission fixture consumers
Manager2026-12-26 dispositions the actual4feb result: current SDK discovery now succeeds and the selected first message completed0/Message sent with a provider request. The case fails at an obsolete expected5 consumer, not a demonstrated runtime send failure. Align the two concrete SEED/NEW helper calls to the already approved completed-submission0/short result, retaining actual held-BUSY, exact receiving/prior context/history/normal-exit and partial/unknown5/no-retry controls. Check remaining affected Pi fixture callsites once for the same finite outcome distinction; do not blanket relabel failure expectations.

After meaningful owning consumer controls, direct affected reviewer check and coherent case parity, ONE corrected existing Pi owned node is authorized under unchanged mocks/isolation/watchdog. New failure/incomplete stops the route with existing private facts retained. No runtime/transport/version/policy change, model quota increase, extra node or accepted107 reopening is selected. Earlier Pi failures and actual4feb scoped positives remain separate evidence.


### Pi reload observation ordering
Manager2026-12-26 dispositions the ca81 reload-stage failure separately from passing initial SDK/submission/receiving/sync facts. The first retained failure is OSError-family during receive, not demonstrated timeout or Node blockage; later cleanup overwrote details with endpoint ENOENT. Native reload completion was not observed before current SDK polling. No runtime/SDK-version cause is selected.

Use the EXISTING finite Native reload-complete wait first, pump-only under the actual captured process/pane/liveness guard, THEN require fresh actual sameSID/owner SDK/new endpoint, old-endpoint absence and worker preservation. The completion marker is only command ordering, never a readiness substitute: postmarker unknown/foreign/replaced/malformed SDK still fails. No extra keys/query, blanket Unknown retry, synthetic callback publication, parser/geometry or budget change. Check the existing affected command ordering once rather than repeating stale polling assumptions.

Preserve the first relevant closed discovery exception/site/errno before cleanup can overwrite it, using the existing private observer/controller slot; retain exact phase, no new collector/public schema/raw output. Actual causal ordering/marker-not-readiness/foreign-ended/budget and primary-before-cleanup controls plus direct affected reviewer check/coherent pin are required. Then ONE corrected existing Pi owned node is authorized under unchanged isolation/mocks/watchdog/quota; a new failure/incomplete stops this route for concrete reassessment. Prior scopes remain intact; no full Pi/Native exit/reload/import pass or runtime fix is claimed.


### OpenCode actual CLI closed-cause diagnostic
Manager2026-12-26 selects the smallest closed-fact route after c68 retained only generic unknown. In the owning WitnessAdapter.probe, reuse existing diagnostics.warn_exception at the actual catch boundaries and static finite reason categories at the already-existing nonexception UNKNOWN returns. Record only closed exception class/code/errno/package site and static decision/state categories; no raw HTTP/body/auth/IDs/messages, extra query, new public field, collector or logger. Actual availability/status/result and defaults remain unchanged; observer failures are nonfatal. No product cause is inferred from earlier900s or this instrumentation.

Controls must prove the ACTUAL existing CLI check entry reaches the active diagnostic/private-export route without injecting a new logger/context, while stdout JSON/default/exit5 remain unchanged; active/inactive behavior, primary result under observer error, bounded privacy/public exclusion and unchanged Native query count also pass. If the actual CLI has no active route, report that precise method gap before Native; do not create a new check-side effect silently. Direct affected reviewer source check/coherent installed parity required.

Then ONE existing filtered OC send900 changed-source diagnostic is authorized with unchanged mocks/isolation/watchdog, seeking a normal gate or decisive closed primary fact. A failure/incomplete stops this route for concrete assessment; no automatic fourth attempt, policy/protocol weakening or raw-response collector. Prior43/c68 remain incomplete with their actual scopes. Other approved108 work proceeds independently.


### OpenCode natural read-only reason route supersedes inactive diagnostics
Manager2026-12-26 selects the reviewer-confirmed existing natural path: owning ProbeResult.reason already reaches check JSON/verbose and the readiness controller capture. Current Check has no active diagnostics stream. Do NOT wrap it in Run, add a logger/context or create diagnostic files. Replace generic UNKNOWN reasons at the actual owning predicate/catch sites with finite static stage and safe closed exception-category strings, within the existing printable length limit. Never include str(error), API/body/path/auth/ID data; no new field, query or result policy. Default short status, BUSY/OFFLINE/availability/safequeue and call order remain unchanged.

Prove actual CLI entry UNKNOWN cause reaches existing JSON reason/capture_readiness/private export while default output/exits/field names, no-file behavior/query count/privacy/primary handling remain. Descriptor-change/deadline reason erasure remains; do not bypass it for diagnosis. Direct affected reviewer check/coherent package parity precede the SAME one bounded OC diagnostic allowance previously conditional under4e, now via this supported path. This supersedes its unmet active-stream assumption, not an extra fourth attempt. New failure/incomplete stops for concrete classification with actual closed cause; old43/c68 remain unknown/incomplete at their scopes. No root fix or version incompatibility is inferred from instrumentation.


### Pi stable ordinary resource address across reload
Manager2026-12-26 selects the smallest producer-only resource correction within108. Existing verified Native preparation may return an ordinary private socket-directory locator derived from the actual UID/PID/birth it already observes, stable for that Native process across SDK reload. Perform preparation before listening; use existing private directory/absent bind/inode/kernel-peer/SDK/selected-target controls. Latest observed SDK awaits old shutdown before new start; treat this as lifecycle evidence, not a version gate. No module-cache assumption, env/global handoff, owner file/cache/epoch, new broker or parsed-basename authority. Another process/PID reuse gets a distinct resource address; real Native observations remain authority.

Existing close/listen must serialize actual resource handles. Unexpected/live/replaced entries refuse; do not unlink by naming alone. Delayed old cleanup cannot remove a newly bound listener, including already-closed handle cases. Preserve normal exact exit cleanup and no interference with other views. Core select=False/current-address guards, callback CAS and worker captured-recipient equivalence remain unchanged. This bounded existing-resource correction avoids a new refresh/worker-identity algorithm; escalate if a framework or unsupported lifecycle handoff becomes necessary.

Require meaningful actual Node/Python reload/current-registration controls, same process/address with fresh SDK peer binding, worker PID/UUID preservation, separate-process/PID-reuse separation, wrong target/context, replacement/late cleanup and startup/exit failure controls. Fixture assertions must prove actual old handle closure and fresh current binding, not assume inode numbers can never be reused or require changed path. Audit the existing Pi reload/exit consumers once against already settled completed-submission and external-versus-parent worker ownership; no blanket oracle relaxation.

After coherent controls/Ruff, direct affected reviewer source check and fresh source/installed package parity, ONE corrected existing Pi owned case is authorized with unchanged isolation/mocks/watchdog/quota; new failure/incomplete stops the route. No new matrix/Native version policy, owner data, product guard bypass or unrelated Native run. Source/Pi failure scopes remain preserved; actual whole-flow pass still required.

Owner561 simplicity clarification also applies to active Codex bootstrap: exact idle-status object equality or history-mode labels alone must not veto otherwise proven operation. Accept benign optional metadata, retain real same-recipient/config/complete durable source checks, and report unsupported capability rather than adding a workaround. Direct owning corrections/affected review need no per-file grants or unrelated accepted-task reopening.


## Owner scope reconciliation after stop
Owner clarified two release activities and authorized continue on that boundary. Earlier108 broader Native-case/product permissions are superseded until reconciliation. Preserve initial/prior estimates and all closed task history; reopen only remaining108 for this material scope change, not elapsed work. Read-only audit/proposal authorized now; product changes require the reviewed concrete plan and settled affected estimate.


## Owner reaffirmation - runtime files still removed
Owner explicitly asks that the agent-runtime/index-runtime families be removed as part of simplification. Correct the e173 audit boundary: preserve existing client behavior, NOT its duplicate runtime bookkeeping. Remove generated families and redundant owner/generation/activation/receipt machinery rather than moving it; preserve actual history/cursors/import origins/atomic recovery with minimal purpose-specific data. The history journal cannot simply be deleted before replacement crash-safe saving is established; no public format change is presumed necessary.

Read-only plan must identify exactly which minimal104/shared/owning changes are required for this outcome, without keeping unrelated daemon/thread creation/shared-detach or restarting excluded diagnostics.1bfd remains a useful working-behavior/Claude anchor, not a mandate to restore old runtime records. Known Pi resource/OC discovery couplings may be necessary corrections only if the plan demonstrates that dependency and simpler alternatives. No product or Native permission is restored by this clarification; concrete reviewed plan/remaining estimate still precede execution.


## Owner-directed manager review and history direction
Owner stopped developer/reviewer, requests manager review himself, and chooses timestamp-oriented collection/chronological merge without persistent checkpoints. Prior five-second implementation and closed109 cursor-lineage work are not automatically the selected final design. Keep Inbox parsing/history content, preserve old user data, remove generated runtime families and reconcile specs/tasks before resuming. Timestamps can signal source changes/order records; existing Native IDs/order can handle duplicates/ties without separate source-state files. Actual SQLite reads must include committed WAL content through the database interface. This review does not restart agents or waive final regression/release gates.
