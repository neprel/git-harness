---
id: CHANGE-023
title: Resilient launch and continuous history with native Claude inbox messaging
status: draft
base: f37e7c339d6d9930b2ed5def5bcfce7f996cecca
---
# Current owner scope - supersedes the broader release packet
Owner stopped work, clarified ONLY two release activities (history synchronization and Claude native messaging), then said continue after the manager committed to preserving the working non-Claude baseline. This is the operative correction. Earlier approvals and accepted verdicts remain historical, not a requirement to ship the broader runtime redesign.

Deliver managed periodic history sync/startup catch-up after missed exits, preserving existing complete-prefix/import/loss/idempotence/recovery behavior; and Claude native Inbox submission/receiving with complete USER/reply history and normal policy. Test latest clients; inspected revisions are evidence, not support pins. Preserve Codex/Pi/OpenCode/Antigravity launch, discovery, messaging and lifecycle from published1.0.9 except a justified minimum dependency of those two outcomes.

Exclude broad ownership/activation deletion, shared daemon/thread bootstrap/detach, Pi address redesign, new bare/remembered CLI and unrelated all-client output/semantic changes. Necessary cross-cutting changes need concrete causal justification, not earlier acceptance. No bulk reset, native/user/history mutation, new framework or speculative compatibility work.

Existing21 proposed artifacts describe the superseded packet and are NOT current implementation authority. Reconcile FULL artifacts against current specs and these owner-confirmed outcomes, then affected independent review. No new feature interview or generic approval loop; escalate only a genuinely unresolved behavior. Preserve previous content/approvals in Git. Current step is read-only source/dependency reconciliation under108: no product/revert/Native/CI action until a concrete reviewed keep/restore plan and affected estimate. Existing release quality gates stay.

# Historical broader packet (superseded for delivery inclusion)

# Intent and owner decisions
Owner2026-12-25 requests a simple local tool that starts the remembered/explicitly chosen harness after reboot, kills and terminal/tmux loss, preserves current conversation history and prints short useful results. Investigate Claude native Inbox Socket using existing single-file client examples rather than retain experimental Channels. Owner confirmed that Continue selects the newest Git Harness session for messages/common-history sync and agreed to REMOVE duplicated ownership machinery rather than relocate it. After comparing all five native clients, owner explicitly said "confirm and approve your recommendations": use supported Native resume/attach after the advisory prompt, no automatic fork or Native refusal bypass, preserve older views without stopping/resetting them, and reconcile shared backend exit. A shared native conversation naturally changes for all views; old-client preservation is not a frozen shared transcript.

These are approved recommendations and planning scope. Exact reviewed artifact approval is recorded below at b000de1e after independent static PASSfc566720; required implementation estimation/activation follows. No approval of unseen content is claimed. Current contracts/source/owner state and published1.0.9 remain unchanged.

# Evidence
- [TASK102 discovery](../../../tasks/close/manager/TASK-102-resilient-runtime-history-and-claude-inbox-discovery.md) and [manager synthesis](../../../probes/TASK-102-resilient-runtime-discovery/FINDINGS.md); aggregate source/scope PASS3822e48d.
- [Claude inbox](../../../probes/TASK-102-resilient-runtime-discovery/claude-inbox.md): ONE isolated2.1.358 consumer received exact probe into a main provider request with Channels absent/flags off. EOF0 is not an acknowledgement. Bare-payload mock refusal/forced teardown means no fixed reply/normal consumer exit/persisted pair claim. No exploratory replay is needed merely to turn that old oracle green.
- [Runtime/history](../../../probes/TASK-102-resilient-runtime-discovery/runtime-history.md): live owner proof, durable conversation locations and actual crash-save recovery are different responsibilities. Journal removal needs replacement crash-safe saving, not necessarily format migration.
- [Claude/Codex concurrency](../../../probes/TASK-102-resilient-runtime-discovery/claude-codex-concurrency.md)3528b311 and [Pi/OpenCode/AG](../../../probes/TASK-102-resilient-runtime-discovery/pi-opencode-antigravity-concurrency.md)6fd10531: same SID/cwd does not establish one execution model. Native shared views and independent writers differ. Version/mode/unknown limits are retained; no two-terminal Native experiments were performed.
- Protocol references: [official Inbox Socket](https://code.claude.com/docs/en/cross-session-messaging), [single-file Python example](https://github.com/S3cur3Th1sSh1t/claudemessaging/blob/main/ccforge.py), [Go protocol reference](https://github.com/PeterSR/claude-code-socket-transport). They are references, not new dependencies or a stable vendor wire guarantee. No substantial client-source copying is selected; any later adaptation requires license/provenance compliance.

# Behavior and architecture
1. One run workflow handles bare git-harness/git harness, root --harness H and existing run. Explicit choice wins; saved harness is next; a new interactive target asks. Noninteractive missing selection/actual-live conflict fails briefly rather than guessing or unattended takeover.
2. Native discovery produces a real-live-session advisory. Continue uses supported native resume/attach, not forced newSID/fork. Stale/absent/old-boot Git Harness records do not veto launch. Latest successfully started selection governs messages and common-history publication. Native locks/refusal remain native results. Unknown latest-history availability offers explicit valid-saved-context continuation rather than silent data loss.
3. Delete duplicated ownership/activation/generation/launch-exit ledgers and session-long admission leases; do not recreate them in another file, checkpoint or registry. Use Native discovery/in-process association. Stable agent_id, necessary durable per-source read origins/import mapping, actual trigger process records and short atomic-save serialization remain distinct. Existing history/native bytes and user configuration survive automatic compatibility handling; no manual reset, Git rewrite or new migration CLI.
4. Claude uses a small stdlib direct Inbox Socket sender. Remove only exactly recognized owned obsolete Channels argv/server/bridge resources; preserve general MCP tools, custom entries and native trust/inbound policy. No terminal input, broker, receipt listener, target-token borrowing, forged permission class or new dependency. Native receiving/history/clear/resume limits require actual focused implementation qualification.
5. One5s loop in the managed parent checkpoints stable completed selected-native records; no detached Keeper/service/scheduler process. Startup catches up persisted data after missed hooks/parent death/reboot. Final sync is best effort. No overlapping ticks/backlog/native rewrite or claim to recover bytes Native never wrote. Preserve current portable format/event identities/provenance/losses initially; simpler save mechanics must remain crash-safe but no format migration is selected.
6. Shared frontend close detaches; it does not stop a backend or cancel a SID used by another view. This explicitly changes prior OpenCode1.0.9 SID-wide managed-quit cancellation for shared attachment and reconciles Codex owned-versus-joined backend cleanup. Explicit Native stop is different. Stop only truly exclusive resources and exact captured workers; no duplicated lifetime ledger or global kill.
7. Human results are short: Message sent, Timer initialized, Watcher initialized, History synchronized, or a short actual error. Sent/accepted0 means completed supported Native submission, not application acknowledgement or model completion. Absence of an extra receipt alone no longer means uncertain. Known failures and partial/failed unknown operations remain real errors/uncertain5 without automatic retry. Existing field names/exit categories stay; accepted semantics are explicitly updated for CLI/MCP/void APIs. Verbose keeps safe details; no confirmation sermon or backend/proof jargon by default.

# Changes
All proposed files below are FULL artifacts under git-harness/. Modify paths are relative to specs/current/git-harness and must match the recorded base before eventual application. Preserve unaffected R IDs/requirements and archived historical evidence. Add path must be absent at base. No removal of a current contract file.

| Action | Path | Scope |
|---|---|---|
| Modify | SPEC.md | Native inbox, selected-target model, no duplicate ownership,5s managed history/shared lifetime |
| Modify | FEATURE-001.md | Shorthand/interactive selection, short submission output/defaults |
| Modify | FEATURE-002.md | Native discovery/advisory launch, no ownership ledgers, stable identity/legacy continuity |
| Modify | FEATURE-003.md | Native inbox/submission outcomes/current actions/shared detach/diagnostics |
| Modify | FEATURE-004.md | Actual trigger tracking without ownership epochs, short starts |
| Modify | FEATURE-005.md | Scheduled/cold history, save recovery independent of launch admission |
| Modify | FEATURE-006.md | Lightweight lifecycle/selected restoration and owned Channels cleanup |
| Modify | FEATURE-007.md | Codex Native attach/independent refusal and backend lifetime |
| Modify | FEATURE-008.md | Claude direct Inbox migration/native policy/history |
| Modify | FEATURE-009.md | OpenCode shared views/root selection/detach and cold history |
| Modify | FEATURE-010.md | Pi completed void submission/current selection/cold history |
| Modify | FEATURE-011.md | Focused resilience/inbox/shared-lifetime proof; existing release policy retained |
| Modify | FEATURE-012.md | AG native modes/periodic cold read/current action association |
| Modify | FEATURE-013.md | General MCP fidelity/new submission meaning/advisory terminal run/Channels cleanup |
| Modify | scenarios/FEATURE-001-clear-human-results.feature | Complete submission versus genuine partial unknown |
| Modify | scenarios/FEATURE-002-stable-agent-lifecycle.feature | Reboot/no ledgers/shared detach instead of private generation assertions |
| Modify | scenarios/FEATURE-002-local-fleet-simplification.feature | Interactive choice/inbox/no built-in terminal fallback |
| Modify | scenarios/FEATURE-004-agent-automation.feature | Actual resource/current-selection semantics and selective migration |
| Modify | scenarios/FEATURE-005-default-history-quiet-warnings.feature | Periodic/parent-death/partial record/selection takeover |
| Modify | scenarios/FEATURE-005-portable-history.feature | Preserve recoverable import and saved-context choice |
| Add | scenarios/FEATURE-002-resilient-native-launch.feature | Bare/explicit/interactive/live-choice/native refusal |

# Proposed execution DAG and initial estimates
These are reserved IDs/provisional complexity points, not task assignments, settled estimates or implementation authorization. Create canonical task records only after packet approval and settle ONE developer/reviewer batch before release implementation. Discovery102 initial5 remains separate; prior accepted work/elapsed failures are excluded.

| Task | Verifiable outcome | Initial points | Dependencies |
|---|---|---:|---|
| TASK-103 | Claude stdlib Inbox migration/owned Channels cleanup, actual receiving/history semantics and owning controls | 5 | TASK102, approved023 |
| TASK-104 | Remove duplicate ownership machinery; Native-discovered remembered/explicit/advisory launch and legacy/resource-current selection | 8 | TASK102, approved023 |
| TASK-105 | Native resume/attach/shared frontend cleanup, Codex backend ownership and OpenCode detach/cancel reconciliation | 5 | TASK104 |
| TASK-106 |5s managed history/startup catch-up, stable live/cold codecs and crash/idempotent existing-history preservation | 8 | TASK103, TASK104 |
| TASK-107 | Common short results and consistent CLI/MCP completed-submission semantics/docs/examples | 2 | TASK103, TASK104, TASK105, TASK106 |
| TASK-108 | Integrate components, next available1.0.x/version/docs, full portable/branch/native/package/privacy and final release readiness | 8 | TASK103–107 |

Initial implementation total36; total discovery+implementation41. No calibrated ETA inferred from points. Task104's removal/current-callback boundary and106's storage/native-read boundary are coupled changes requiring their own controls;108 reuses established release route but spans changed all-client lifecycle,history,submission modes. Split a material further research gap before product expansion; do not inflate points for elapsed retries. Scope documents/examples belong to each owning deliverable; no standalone editorial task or duplicate check gate.

# Proportional verification and delivery
Keep existing four portable cells/seven protected jobs, at least85% product branch coverage, five native adapters' existing acceptance suites/common5-switch cycle, all20 synthetic codec routes and general MCP roundtrips. Reuse unchanged adequate evidence at its real scope; replace obsolete private-generation/Channel-output fixture assumptions with required behavior. Add only focused owning regressions for Native inbox/frame/history, real native refusal, shared view detachment, stale callback/resource, reboot/missed-exit/cold read, periodic stable-prefix/loss-only/idempotence and remaining save/import faults. No new all-client/all-pairs concurrency matrix, transport broker, per-phase watchdog or receipt framework.

Actual Native verification uses existing isolated Linux Docker/hostedmacOS/latestclients/fixedmocks, no owner profiles/real credentials/paid inference. Record source/version/mode separately from outcome. A custom-provider AG fixture does not prove authenticated shared-server mode; preserve/report actual limits rather than bypass Native prerequisites. No support reduction or gate waiver is implicit.

Release readiness retains full tests/build/fresh offline29/source-resources-licenses-plainSDK metadata parity and bounded final source/artifact/publiclog privacy. Existing three complete7-job greens on one finalmainSHA, exact build-only release and independent readiness verdict remain. Manager then applies/archives approved023 after base/content checks, performs owner-authorized exact-source tag/TrustedPublishing, verifies actual PyPI bytes/provenance and safe cleanup. No publication is authorized merely by component acceptance or this draft; preserve1.0.9 and earlier tags/files, private evidence and owner state.

# Out of scope
No forced portable-format migration, branch merge engine, transcript rewrite/deletion, central service/registry, duplicate owner metadata under another name, generic plugin/container framework, real-account/paid-model testing, global profile scan, message delivery via terminal emulation, fake native receipts/permission class, new dependency or public transport override. No new test matrix/CI runner pool/protection change. Runtime paths, caches and PID files are not automatically all disposable; preserve actual conversation/import information and real worker safety while removing obsolete ownership requirements.

# Review and approval
Full21artifacts independently reviewed PASS exacte3c70b8e773a5a331afe0c318ccbfb65d6f206c8, reviewfc566720. One residual011R10 Channels acceptance phrase corrected; no remaining BLOCKER/DEBT. Proposed artifact bytes are unchanged after that reviewed correction. Owner approval above covers recommendations/scope, not an unseen artifact revision. Current base/fullcontent/RID/link consistency and affected review are complete. Exact owner packet approval is complete at b000de1e; canonical TASK103–108 were created5025de36. Their ONE implementation estimate batch is in progress. No implementation/current-contract application/Native research continuation is authorized by this DRAFT.


## Independent static review — reviewer/1, 2026-12-25
**Verdict: RETURN FOR ONE CORRECTION (B1).** Exact full draftaf1030cf78e5b6991ee2ac7df85ecb4285f721c9, basef37e7c33. Reviewed SPEC/all13features/all7scenarios plus scope/DAG;20 existing application bases match current/base bytes,1 added scenario is absent there, existing R IDs and local references remain. This is independent review of the manager-authored packet, reusing scoped research; no self-implementation acceptance, Native replay, task move, current-contract/product edit or new gate.

**B1 — stale operational Channels verification requirement.** FEATURE-011 R10 final paragraph still directs `retain ordinary/Channels separation`. FEATURE-006 R8, FEATURE-008 R1 and FEATURE-013 R5 instead require native Inbox delivery with the owned development-Channel bridge/resources removed and general MCP preserved. Keeping that obsolete acceptance instruction makes the new qualification scope inconsistent and could retain an unwanted operational Channel fixture/gate. Minimum correction: require native Inbox/general-MCP separation and selective legacy-owned Channels cleanup, preserving actual five-client MCP roundtrips and existing gates. No new scenario, transport, matrix or Native research is needed.

No other blocker identified in the full affected scope. Removal explicitly excludes renamed owner/generation/activation/launch-exit ledgers while preserving necessary durable history/import origins and actual worker tracking. Native-informed resume/attach/refusal replaces unconditional fork; OpenCode's previously owner-approved SID-wide cancel-on-quit is explicitly superseded for shared attachment, with Codex/AG backend and view lifetime kept distinct. Continued Native independent-writer/Claude/Pi risks and AG authenticated shared-mode qualification limits remain explicit. Current-operation/resource association is separate from stale admission proof.

Completed-submission0/common human output and CLI/MCP semantics are explicit, with known rejection/partial-unknown5/no automatic retry retained; the one inbox observation is not relabelled reply/persistence/normal-exit or acknowledgement proof. Five-second parent scheduling, stable-prefix/loss-only/idempotent checkpoints, parent-death/cold catch-up, legacy/crash/import preservation and disclosed saved-context choices are covered without forcing format migration, daemon or registry. The six proposed tasks total36 and retain component/integration boundaries; estimates are provisional, not settled authority. Existing seven jobs/three final same-SHA greens/build-only/fresh packages/privacy/readiness/tag gates remain.

After B1, affected re-review suffices; reuse the remaining static/source findings. Exact owner artifact approval and task-estimate settlement still precede implementation. Mind: applied NORM001 and version/mode-scoped inbox/concurrency/history findings; no new knowledge duplicate or exploratory proof requested.

### Affected re-review — reviewer/1, 2026-12-25
**PASS — full static packet; B1 resolved, no remaining BLOCKER/DEBT.** Exact correction `e3c70b8e773a5a331afe0c318ccbfb65d6f206c8` changes only FEATURE-011 R10's obsolete phrase to native Inbox/general-MCP separation and selective cleanup of exactly recognized owned legacy Channels resources. This matches FEATURE-006/008/013 without restoring an operational Channels fixture or adding a gate. All other proposed application bytes match the full reviewed af1030cf packet; its scope/consistency/base/RID/scenario/DAG/source-limit findings are reused. Original B1 record above is retained as history and superseded by this affected verdict. Current contracts/product/task state remain unchanged. This permits exact packet owner approval and the normal subsequent estimation/assignment route; it is not owner approval, implementation acceptance or Native qualification. Mind: unchanged evidence reused; capture none.

# Exact owner artifact approval — 2026-12-25
Owner replied "approve" after independent full static PASS of exact e3c70b8e773a5a331afe0c318ccbfb65d6f206c8 (Reviewfc566720). All21proposed application artifacts remain byte-identical to that reviewed revision. This is exact packet approval, not merely recommendation approval. Freeze these artifacts for implementation/application; any material contract deviation requires affected review/approval. Canonical TASK103–108 and ONE estimate batch precede product implementation. Prior1.0.9/current specs remain unchanged until eventual accepted readiness/application. No new Native, owner-profile or publication action occurs from task creation alone.

# Bounded implementation clarification — pending Native addressing
During104 source review, manager/reviewer distinguished an actual selected Native endpoint with not-yet-created SID from a registered Native conversation. Under approved002R2 saved addressing/006R3 pending discovery, the existing descriptor may keep chosenharness/actual api_address while SID is absent; check is unknown/null and no SEND/worker/history-source authority exists until actualSID. Known real requestedSID may prime the new endpoint with model/state cleared until callback confirmation. No placeholderID, epoch/receipt/launch-intent ledger, extra file or automatic model turn. Preserve oldsource metadata/IDs/triggers and strict malformed-file errors. Samefrontend actual Native events supply SID; foreign oldfrontend cannot retarget. This is source-reviewed implementation clarification of existing pending-discovery behavior, not alteration of the frozen21approved artifacts or a support reduction. Exact schema/tests/docs are tracked in104.


# Material integration gap split — TASK109
Manager2026-12-26 adds a bounded owning codec/cursor-continuity deliverable after actual108 native verification retained a persisted Inbox USER that the Channel-only decoder omitted. TASK109 is proposed8, depends on closed103/106; remaining108 retains proposed8 and now depends109. Initial implementation36/discovery+implementation41 and all accepted task estimates remain historical; the provisional increment is8, not an elapsed-time recalibration. ONE affected109/108 estimate batch precedes implementation.

No proposed application artifact or owner behavior changes: existing normal graph-v3 history must append a first unread supported Inbox message with validated unchanged prefix; an already consumed omitted message must not be silently backfilled/reset/rewrite canonical history. New default mapping and owning-qualified lineage compatibility require technical design/controls. Published1.0.9 and accepted103-107 remain immutable/scoped; actual108 qualification is still held. This split implements the already approved Inbox/history preservation outcome, not a new feature, format migration mandate or gate waiver.


# Owner clarification - latest clients, no harness version pin
Owner2026-12-26 clarifies that Git Harness does not rely on a particular harness pin or version. Test with the latest client releases and assume minor-version behavior remains compatible. Exact inspected source commits and tested versions are reproducibility/evidence references only, never a product support boundary or requirement to keep that release installed. The owner will explicitly request support if a critical unsupported client change is encountered during real work.

Apply this to current108 work: no hardcoded harness release allowlist, version-specific product policy or rejection solely because minor version numbers differ. Preserve actual protocol/capability, target/profile/process and response-completeness checks; unknown optional fields are not version failure. Native backend/client observations may name their versions diagnostically, but a number alone is not incompatibility. Existing same-install/source checks and any relative exact-version equality must be assessed for this distinction; retain only concrete operation-critical validation, not a new version gate. No speculative cross-version matrix, old-release qualification or compatibility framework is added.

The21 approved application artifacts remain unchanged: their existing compatibility/simplicity rules already reject release allowlists. Current Codex source analysis remains evidence about the latest tested Native behavior, not authority to hardcode0.180 or force a particular mode. Continue the bounded observed bootstrap investigation and actual latest-client qualification; do not expand into hypothetical future changes or silently work around a critical unsupported behavior. This owner clarification supersedes any earlier administrative wording that could be read as version-pinned support.
