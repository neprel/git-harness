---
id: TASK-104
title: Remove duplicated runtime ownership and make launch reboot resilient
priority: 1
points: 8
estimate_status: agreed
worker: developer/1
reviewer: reviewer/1
change: CHANGE-023
specs: ["git-harness", "git-harness/FEATURE-001", "git-harness/FEATURE-002", "git-harness/FEATURE-003", "git-harness/FEATURE-004", "git-harness/FEATURE-006"]
depends_on: ["TASK-102"]
---
# Objective
Remove duplicated runtime ownership and make launch reboot resilient.

## Scope
Remove owners.json/private ownership generations/activation/launch-exit receipt ledgers and long-lived admission leases, not merely rename/repackage them. Use native discovery/current in-process association and the existing descriptor for persistent logical target/selected harness/native IDs. Keep only necessary durable history origins/import mapping and actual worker resource tracking. Implement remembered/explicit/bare/interactive choice and real-live advisory Continue/cancel with clear noninteractive behavior; stale absent old-boot proof cannot permanently veto launch. Preserve legacy state/history/config without manual user reset; no source transcript or Git rewrite.

Approved full023 artifact revision e3c70b8e/PASSfc566720; owner approval b000de1e. Use proposed change contracts during execution, recordedbase for unaffected clauses; current specs apply only after readinessclosure. Preserve logical identity, existinghistory/userconfig/index and acceptedhistoricalevidence. No productwork until managerverifies ONE scopedimplementationestimatebatch and activateseligibleassignment.

## Acceptance criteria
- [ ] Duplicate owner/generation/activation/launch-exit machinery is removed with no renamed substitute registry; current recipient and exact resource association use Native discovery/in-process state.
- [ ] Bare/root--harness/existingrun share one typed command workflow; explicit/saved/newinteractive/noTTY behaviors preserve stableagent_id/config and use one live-session choice.
- [ ] Previous boot, missing/unknown legacy proof and abrupt exit recover supported existing state; necessary read origins/import candidates are preserved while old actionauthority is not copied.
- [ ] Latest selection owns routing/common publication; latecallbacks/A-B-A/finalizers cannot reselectoldview or stop successorworkers; actualworkerPID/UUID safety and saved definitions remain.
- [ ] Focused realistic lifecycle/CLI/legacy/current-action tests/docs pass; no owner sessions/Native model/CI work or final qualification is claimed by synthetic controls.

## Progress
ACTIVE. TASK103 is accepted and closed; its direct correction 1bfd93d2 preserves the complete validated Native history context. TASK104 command-selection slice is committed at 6f83f693: bare invocation, root options and run use the same typed options/implementation; explicit overrides saved choice, a new interactive target asks once, and preview/noninteractive execution never prompts. Focused CLI/selection controls: **159 PASS**, Ruff PASS. This is partial implementation, not component acceptance or Native qualification.

The remaining source map confirms that owners.json combines publication authority with durable read origins. Several adapter discovery paths currently require that same saved owner before querying Native state (Pi managed discovery, Claude managed ownership, OpenCode view/backend reference). Removing the file must therefore replace those dependencies with adapter-owned current observation, while preserving only validated history origins/import mappings and exact actual worker resources. No replacement owner/generation registry, borrowed current callback handles, or guessed profile will be introduced. Shared backend detach stays TASK105; periodic/cold synchronization stays TASK106. The Core ownership removal and worker/callback rewiring remain unimplemented; the independent source changes below are partial checkpoints.

Mind: recalled the validated-context continuity and target-lock/final-checkpoint ordering lessons. Keep source contexts opaque in Core, preserve complete validated contexts during publication, and perform process/API waits outside target mutation locks. The real shared index remains unchanged; source parity uses direct bytes and an alternate HEAD index. No Native/profile/model operation, external CI or release action has run for TASK104.

## Estimation
Initial manager proposal **8 points** is preserved. Developer/1 proposes **8 points**. Removing duplicated admission/publication/cleanup authority changes shared registration, command selection, callbacks, workers and legacy recovery together. The main uncertainty is preserving current-action and late-callback/A-B-A isolation without recreating the removed ledger. TASK-091 (8) coupled those identity/worker boundaries; TASK-093 (8) coupled launch/exit/status revalidation. This task estimates their approved replacement plus bare/remembered/advisory launch and preservation controls, not file deletion alone. Adapter shared-view cleanup and periodic storage work remain TASK-105 and TASK-106.

This is the single approved CHANGE-023 batch proposal. It adds no scope and grants no implementation or Native authority. Reviewer/1 has one agreement/counter response; manager verifies the settled full batch before activation. Mind: recalled TASK-102 source/mode limits, NORM-001 and the completed comparables; no new knowledge capture is needed for estimation.

Reviewer/1 agrees **8 points**, 2026-12-25, in the single six-task CHANGE-023 response. Agree8: shared launch/publication/callback/worker replacement plus legacy preservation is coupled authority work comparable to091/093. Adapter shared-view policy and periodic storage algorithms remain separately scoped, avoiding double count. Initial manager/developer proposal and scope history above remain. This settles estimation only; manager verifies the committed batch before activation, with no implementation, Native or product acceptance implied.

## Review request
Pending component/integration submission through normal firstreviewinbox; component acceptance doesnot imply finalNative/release qualification.

## Review
Pending.

## Decisions
Ownerapprovedexact023packet; task-estimate/activation remains separate. No duplicateproof/receipt/substituteframework or silentrequirement/gate waiver.

## Manager activation
Activated2026-12-25 after committed full estimate prerequisite and closed102. Implement the approved deletion/simplification, not a renamed owner/proof ledger. Native discovery/current in-process association and exact actualworker cleanup remain; necessary history origin/import metadata is not liveness authority. Bare/explicit/advisory/reboot paths and stableidentity/legacy behavior belong104. Shared backend frontend-detach specifics belong105; periodiccoldhistory loop belongs106, but interfaces must not obstruct them.

Preserve103 sourcea04 for review; concrete103findings get minimum directcorrection while104 remains at a safe checkpoint, not a blanket sourcehold. Reviewer inspects immutable103revision; do not claim104source as reviewed103. Use filesystembytes/explicittrees/alternateHEADindex, not one-tree diff against stale realindex; all current source edits must be attributable. Preserve ownerfiles/index and commit meaningfulsource/taskprogress. No ownerNative/profiles/paidinference/newdeps/CIpush/release. Routine necessary owningtests/investigation withinapprovedmethods need no repeatedgrant; escalate material scope/contract/method/effort or PLANNING repeatedfailures. Submit initialcomponent throughnormalinbox and stop afteracceptance.


## Current Native publication boundary
Resolved for the ordinary standalone path by the manager's committed dispositions below: actual Native statusLine SID/state plus the selected originating endpoint/process is the observation; no invented second getter is required. The selected frontend can update SID/state, an empty SID withdraws action data, and an older different endpoint cannot retarget a new selection. Callback birth/descriptor mtime was rejected as a surrogate epoch and is not implemented. Shared same-endpoint attachment without a frontend discriminator remains separately unqualified, rather than blocking standalone behavior or silently reducing all SID-switch support.

The manager also permits only necessary Native action fields in the existing AG block: session_id, api_address, model_id and one agent_state. There is no replacement view file, PID/boot/generation/stamp ledger, token or raw model configuration. Saved activity is a last Native observation, never liveness by itself. Actual Native association and selection/model rechecks remain required; other modes and final Native qualification stay scoped to their assignments.


## Independent implementation checkpoints
- **537c3589** moves diagnostics to the selected registration parent’s `diagnostics.log`. Open/write/flush loss preserves the operation, actual exit status and cleanup; verbose Core can name the logging limitation. Existing Codex/Claude/AG helper veto catches are removed, and existing failure-private readers/exporters use the same new path. No native terminal FD filtering or extra logger exists.
- The affected diagnostics/retention test run recorded **1651 PASS / 12 FAIL**: ten old path/open-veto expectations and two preexisting TASK103 fixture/documentation references. Minimum corrections preserve old evidence: historical TASK069 proof is linked to v1.0.9 rather than a deleted current test, and startup checks general MCP/current hooks plus Channels absence. Corrected affected rerun **520 PASS**, then its final corrected startup test **1 PASS**; prior focused diagnostics/retention **304 PASS**. Ruff and actual requirement-map validation pass. These counts overlap and are not a full-suite claim.
- **bd7b1d25**, with budget control **e43a6b6b**, introduces the adapter-owned Claude refresh route: exact selected UDS kernel PID/UID plus actual Native SID/cwd/profile metadata, with no owner-ledger lookup, directory scan, submitted bytes or receipt. Existing Pi OS peer-identity routine moves to common runtime unchanged. DiscoverRequest gains trailing optional opaque origin/selected-target/budget inputs; no public field/flag/schema. Actual local socket/protocol controls **51 PASS**, affected managed/binding controls **24 PASS**, Ruff PASS. Core is not yet wired to this route; no current qualification or ownership-removal completion is claimed.

All checkpoints preserve the real shared index and have direct committed-byte parity. No Native client, owner profile, model, dependency, external CI or release operation has run. The earlier AG cross-view limitation remains a design question; reviewer refined the ordinary same-frontend Native status callback itself as a supported observation rather than demanding an unprovided second getter. Manager is resolving that bounded path; no timestamp heuristic exists.

### Bounded Antigravity disposition — Native events, not a replacement proof
Manager2026-12-25 resolves the standalone path after direct reviewer refinement. Native statusLine is a documented observation of the active conversation ID. Reviewer has no source-backed same-frontend out-of-order counterexample; the removed GH timestamp/lock merely showed prior defensive ordering, not a Native failure. Do not require an invented second current-SID getter or preserve an epoch ledger to solve an unproved ordering requirement.

For the ordinary standalone mode, explicit managed/user selection publishes the actual observed Native endpoint/SID. Treat the ordinary current api_address/connection as a target endpoint, not a new process-owner receipt. Refresh it through actual callback-origin process/endpoint association. Native status updates from THAT selected frontend can update its SID/state (an empty native SID withdraws active conversation); reject an older different-endpoint frontend, including a newly spawned old-view callback after explicit B. Preserve current-target atomic publication/actual resource handles; do not use callback birth or descriptor mtime as selection authority. No PID/boot/epoch table, view witness, nonce, endpoint registry or renamed ledger is authorized.

Use focused positive controls for same-frontend Native SID/empty-SID observations and the concrete oldA/differentendpoint-afterB refusal. Source observation is not a universal Native callback-order guarantee; if a real supported same-frontend race is demonstrated, report that exact failure rather than weaken it or add theoretical proof machinery. Existing action-critical endpoint/SID/API checks remain; a selected-SID existence API alone is not a frontend selection observation.

Shared same-endpoint frontends without an actual Native discriminator remain separately unqualified, as the current comparison already records; do not infer shared support from standalone/custom-provider fixtures or introduce owner credentials. This disposition does not approve a new blanket automatic-SID-change support reduction or invisible-oldSID sends. If the actual supported mode cannot maintain required visible-current selection through these Native observations, stop only that path and escalate the precise limitation/affected contract. Continue independent104 work and this bounded standalone implementation under existing authority, with direct owning source discussion; no new Native experiment or broad source hunt.

### Antigravity data-only action inputs
Manager2026-12-25 permits the minimum actual Native status fields in the EXISTING selected Antigravity descriptor block: native session_id, ordinary api_address, model_id and ONE agent_state representation. Reviewer source assessment found no concrete blocker: native.send_configured maps the exact callback-selected model through GetCascadeModelConfigData/catalog; inventing a default would change the user's model. These values are Native action inputs, not ownership generations, process authority or another runtime registry. Do not move the complete viewJSON or introduce a separate snapshot/cache file. No PID/boot/generation/timestamp/digest/credential/raw model configuration is permitted in this status object.

Update those fields together only for the explicit selected frontend or its actual matching Native status callback. Native emptySID clears model/state; invalid or missing model/state never inherits another SID/client's value, unknown activity remains unknown. Saved Native-reported state is not fresh liveness; copied/cold descriptor alone never authorizes delivery and must not restore model configuration into a receiving client/history import. Keep actual current in-process/native endpoint association and send-time selectedSID/endpoint/model rechecks. Existing common-history metadata still excludes model configuration.

This is a bounded implementation interpretation within approved removal of duplicated ownership, not a new persistence scheme, automatic support reduction or receipt framework. Native data required to submit correctly is distinct from the removed owner/activation proof. Proceed with focused SID/endpoint/model/state/empty/foreign preservation/refusal controls and routine direct source discussion. No new Native method, broad source hunt or per-file approval loop.


### Native action/read separation implementation
- **1cbbeec5** provides only durable read locations/import context. **ffb1e20b / 9089546b** capture a current adapter observation from those local location hints, with exact selected-target/budget forwarding and descriptor recheck. A real corrupt-index control was RED on the initial helper, then GREEN after removing canonical-history dependence: messaging eligibility does not depend on canonical validation. Refreshed action context does not replace saved read context; a snapshot without receiving local origins cannot authorize Native lookup. Combined source/socket/protocol controls **69 PASS**, Ruff PASS.
- **b4e83403** adds Codex daemon peer/current-root discovery using existing protected-endpoint/process/RPC checks without an owner-ledger read or Native launch. Lookup/API/runtime controls **143 PASS**; kernel socket checks are real Python controls and Native metadata/RPC fixtures remain synthetic.
- **d17266c3** removes saved-owner lookup from Claude Inbox probe/send guards. Actual Native process/profile/SID, selected descriptor, kernel peer and endpoint are rechecked; Core forwards its target through trailing optional SendRequest.registration_path. Shared invocation/message/Claude checks **149 PASS** before the final logical-ID guard; final focused Inbox checks **31 PASS**, including actual socket discovery→probe→submission with unusable legacy authority and spies forbidding old owner reads. The old file remains byte-identical. Counts overlap and are not full-suite or Native qualification claims.

Core callsites still use the old registration/admission machinery, and remaining adapters/worker callbacks still need rewiring before that machinery can be deleted. These are committed partial implementation checkpoints, not TASK104 submission or acceptance. No new Native, model, profile, CI, dependency or release operation occurred. Mind: current actions and canonical/source-history validation must remain separate; actual Native metadata is refreshed for actions while durable read/import context remains intact.


### Pi checkpoint and remaining bootstrap boundary
**fc79ca1f** removes owner/generation/challenge fields from Pi SDK RPC, preserving actual peer and current SDK session checks. Completed SDK submission is accepted0; partial/lost response remains unknown5 without retry. A known completed response remains submitted if its endpoint closes afterward (causal RED/GREEN). The startup helper returns only logical target/data, creates no new backend PID proof, and its obsolete receipt/finalize worker lookup is removed. Native shutdown closes only the exact captured socket scope; actual workers remain managed by captured handles, self-exit or manual GC. Focused process/protocol/helper/managed controls **245 PASS** before the new cold-discovery function, and new cold-discovery controls **4 PASS**, Ruff PASS. The TypeScript resource has not been executed in Native; final ABI/receiving checks stay TASK108. Remaining old Native fixture expectations of Pi uncertainty on a completed void API call must be aligned there without weakening actual receiving/history/exit checks.

A separate remaining AG bootstrap question is with the manager: the existing foreground learns its first actual SID only from the launch receipt that must be deleted, while a fresh Native SID can remain empty until a natural turn. Matching-frontend updates are resolved, but initial explicit endpoint binding must not let an older view retarget after selection. The parent knows actual child/API endpoint and an optional real requested SID. A proposed bounded route binds that endpoint with a real requested/saved ID when known, clearing model/state until actual confirmation; first-ever AG identity waits for a real callback. A direct fresh Native launch with a prior AG slot still needs a supported initial-selection event or explicit user selection. No placeholder ID, timestamp heuristic, new IPC, proof file or support reduction is implemented. OpenCode discovery and other independent wiring may continue; no Native/source hunt is authorized by this question.
