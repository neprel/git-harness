---
id: CHANGE-023
title: Simple native history collection and Claude Inbox messaging
status: approved
base: f37e7c339d6d9930b2ed5def5bcfce7f996cecca
---
# Owner direction and current authority

Owner asks to review/optimize the full spec and tasks, discard drifted code where appropriate, then start implementation. This supersedes the prior manager-only STOP after reconciliation and required scoped estimation. The operative outcomes are:

1. Replace Claude development Channels delivery with its local Inbox Socket, preserving normal native consent, general MCP and complete saved USER/reply history.
2. Remove unnecessary unstable constraints and both generated agent-runtime/index-runtime families, without renaming their ownership/progress machinery or losing conversation data.
3. Collect each selected native history source every five seconds, catch up after reboot/kill, merge supported events by record timestamps, and keep the native terminal responsive. No persistent per-source checkpoints; native identity/provenance prevents duplicates.
4. Preserve ordinary working launch/messaging/exit behavior of the other clients. Latest clients are tested; release numbers, optional labels and source inspection commits are not product support gates.

Owner also retains the earlier remembered/explicit harness selection, advisory Continue/Cancel for an actually running session, newest-selection message/history targeting and short clear outputs. This is not authority for a new shared-daemon, thread-creation, subscriber-arbitration or native multi-view synchronization design. Common-history merging does not rewrite native conversations.

# Full artifact review and architectural decisions

FEATURE-005 is replaced at its stable R1–R7 IDs: source-change detection/RAM cache replaces persisted read progress; a union of existing event IDs is presented in time order. Same-time events use native order and deterministic identity ties. A missing timestamp is not fabricated. Tool dependencies and repeated identical messages survive. A changed identity with conflicting content remains an error. Source mtime is a change signal, not message identity; SQLite/WAL needs consistent native reads.

Preserve existing JSONL event content/IDs/provenance and segment naming/size. Physical publication order need not be chronological: sort the merged event view, allowing late records without rewriting closed files. Event/segment index summaries are derived; preserve the existing non-derivable content-free loss section as authoritative metadata, never a source cursor store. Rebuilding summaries cannot erase loss totals when native sources are unavailable. Adjacent atomic file replacement and event-ID rescanning complete interrupted collections without a new transaction tree. Preserve real old pending save/import bytes until their existing validated recovery succeeds. No forced public history-format migration or deletion of native data.

Keep the current architecture: command → common services → typed harness interface; each harness owns its native reader/writer/discovery. Keep only non-derivable source/import identity with existing per-harness descriptor data. No persistent consumed-prefix/cursor hashes, owner epochs, receipts or replacement registry. Worker PID/resource records retain their actual watcher/timer purpose. A stable purpose-specific kernel-lock anchor is allowed for short publication serialization; it has no owner/progress fields and is not a launch gate. Native recipient validation for sending and exact-resource checks for signals remain; historical process absence is not a history-read/launch veto.

Five-second collection has one serial opportunity, cheap unchanged checks, no queue/backlog or bulk hook work. Changed/large source performance and actual terminal responsiveness must be measured using existing tools; old scheduling tests alone do not establish that result. Use the smallest in-process correction only if measurements require it.

# Code inclusion / discard disposition

| Area | Current delivery decision |
|---|---|
| Published v1.0.9 source5d080849; accepted103 source1bfd93d2 | Behavioral/Claude anchors only. Preserve all immutable releases. Do not restore the baseline RuntimeOwner/receipt ledger. |
| Claude Inbox/configuration and109 USER decoding | KEEP direct stdlib socket, once-only complete submission, wrong-recipient/partial-write guards, selective owned Channels cleanup, general MCP and actual native USER recognition. Retire109 persistent cursor-format transition once the no-checkpoint collector replaces it; keep its content/omission regressions. |
|104 runtime removal/current resource association | KEEP only the minimum removal and actual in-memory/OS association needed to preserve behavior. Complete literal directory removal. Do not copy existing history-origins/checkpoints/transaction files into a renamed container. |
|106 history work | KEEP native complete-record readers, cold data access, five-second/startup intent and useful source tests. REPLACE checkpoint/index-authority/strict divergent-tail algorithms with FEATURE005 union/time ordering, no parallel collectors. |
|105 Codex daemon/API-created zero-turn threads and shared detach | DISCARD for this delivery; restore the proven scoped launcher and ordinary native TUI session creation/resume. Persistence/thread-mode experiments are historical evidence, not required repair work. |
| OpenCode shared-view exit change | DISCARD; preserve published managed-session exit preparation and its honest SID-wide scope. No new frontend/subscriber census. |
| Pi stable socket/resource changes | KEEP only if necessary for existing same-process reload/worker continuity after removal of owner files. Prove ordinary resource cleanup/rebind behavior; no replacement owner store. Reload means Pi's existing /reload, not a new user workflow. |
| Common short outputs/completed submission | KEEP owner-requested short results and true completed-submission0; preserve unknown/partial failures and existing JSON/MCP. Do not redesign other transports. |
| Tests/docs/diagnostics | Remove assertions tied solely to discarded mechanisms; retain observable behavior tests, failure evidence and native receiving/history/normal-exit requirements. No new diagnostic collectors or repair effort for discarded architectures. |

This is selective reconciliation, not a reset/cherry-pick of whole mixed commits. Developer must compare actual file bytes against the anchors and preserve unrelated owner edits, existing native/common history, private evidence and the intentionally shared index. Earlier component verdicts remain true for their recorded scope; they do not prove this revised contract complete.

# Application paths

All files below are complete replacements at the unchanged base. No current contract file is removed. The last scenario is added only where absent at base. Unaffected R IDs and requirements remain.

- Modify `git-harness/FEATURE-001.md`.
- Modify `git-harness/FEATURE-002.md`.
- Modify `git-harness/FEATURE-003.md`.
- Modify `git-harness/FEATURE-004.md`.
- Modify `git-harness/FEATURE-005.md`.
- Modify `git-harness/FEATURE-006.md`.
- Modify `git-harness/FEATURE-007.md`.
- Modify `git-harness/FEATURE-008.md`.
- Modify `git-harness/FEATURE-009.md`.
- Modify `git-harness/FEATURE-010.md`.
- Modify `git-harness/FEATURE-011.md`.
- Modify `git-harness/FEATURE-012.md`.
- Modify `git-harness/FEATURE-013.md`.
- Modify `git-harness/SPEC.md`.
- Modify `git-harness/scenarios/FEATURE-001-clear-human-results.feature`.
- Modify `git-harness/scenarios/FEATURE-002-local-fleet-simplification.feature`.
- Add `git-harness/scenarios/FEATURE-002-resilient-native-launch.feature`.
- Modify `git-harness/scenarios/FEATURE-002-stable-agent-lifecycle.feature`.
- Modify `git-harness/scenarios/FEATURE-004-agent-automation.feature`.
- Modify `git-harness/scenarios/FEATURE-005-default-history-quiet-warnings.feature`.
- Modify `git-harness/scenarios/FEATURE-005-portable-history.feature`.

# Tasks and verification

TASK-102–107/109 are closed historical components; do not reopen/re-estimate their accepted work. TASK-110 owns the remaining implementation: timestamp-oriented storage/collector, literal runtime elimination and minimum behavior-preserving source reconciliation. TASK-108 consumes110 and owns integrated Native/package/performance/release readiness. Initial provisional remaining points:110=8,108=8; one affected developer/reviewer estimate batch must settle the revised work before product mutation. Prior108 agreements used superseded scope and remain history, not a current prerequisite pass.

Retain existing portable tests/four cells,85% branch gate,20 synthetic codec routes, five-client native cycle, general MCP and bothOS native suites. Add focused union/dedup/time/WAL/restart/legacy-recovery/no-runtime tests and actual unchanged/changed/large-source responsiveness measurements. No new all-pairs concurrency/version matrix, framework, dependencies or workflow changes. Latest clients use approved Docker/hosted-macOS private generated profiles and finite fixed mock providers; no owner profiles, credentials or paid inference.

Existing final seven-job/three same-final-main-SHA greens, build-only/fresh offline29 distribution checks, source/resources/licenses parity, bounded artifact/log privacy and independent readiness remain. Manager retains push/CI/spec application/tag/TrustedPublishing/PyPI/provenance/cleanup. No old diagnostic/retry grant survives automatically. Once the revised packet passes independent scope review and the estimate batch settles, the latest owner instruction authorizes implementation without another generic approval question.

# Results, gaps and recoverable history

Done at prior scopes:103 Inbox implementation;106 previous five-second/checkpoint design;109 persisted Inbox USER mapping. Three local isolated Claude cases and two Antigravity cases passed on the wider candidate. Not done under this contract: no-checkpoint/time-union store, complete runtime-family removal, performance measurements, behavior-restoring code reconciliation and final qualification/publication. Product snapshot at review start is d8a9bc637d3c5c5ca19b09528ad280f063207b4f; no Native jobs remain active by known owned handles.

Detailed prior approvals, formal reviews, estimates, actual failures and supersessions are recoverable at `aece3085a043087599c3c22c489ae90c81fb60f4:specs/changes/CHANGE-023-resilient-runtime-and-native-inbox/CHANGE.md` and task/probe Git history. Exact older packet e3c70b8e/PASSfc566720/ownerb000de1e is superseded for delivery inclusion. The rejected c38/345 baseline-record restoration proposal and pending correction844c89af remain explicit historical decisions. Latest owner direction authorizes this simpler outcome; it does not retroactively turn failed Native runs into passes.

Evidence: [runtime boundaries](../../../probes/TASK-108-runtime-boundaries/FINDINGS.md), [Inbox history finding](../../../probes/TASK-108-inbox-history/FINDINGS.md), [discovery](../../../tasks/close/manager/TASK-102-resilient-runtime-history-and-claude-inbox-discovery.md). The current code-inclusion table supersedes the old probe reconciliation proposal.

# Review

PASS — reviewer/1, 2026-12-26. Independently reviewed the **full 21-artifact packet and code inclusion/discard table** at **84b08cdf**, with **f06121ff** and **797ac1c3** corrections, against the latest recorded owner direction and NORM-001. No remaining scope, data-safety or architecture blocker; no nonblocking findings recorded. This is static specification/planning review, not implementation, Native qualification or release readiness acceptance.

The contract consistently selects Claude Inbox, literal runtime-family/duplicate-ledger removal, RAM change detection and five-second/startup/final collection, timestamp-oriented event union, existing event identity/content/provenance and behavior-preserving native integration. It excludes the discarded daemon/API-thread/shared-detach redesign and does not reactivate old diagnostic routes. Existing native reader branch selection, semantic-edit errors, tool dependencies, import identity/readback, prior pending-data recovery and current-recipient/exact-resource checks remain; no cursor admission or renamed owner registry is required. The inclusion table and TASK-110/TASK-108 boundaries agree with these outcomes. Implementation must demonstrate the specified atomic/restart/import and responsiveness behavior; prior component verdicts and Native results retain only their historical tested scope.

Two concrete issues raised during this review are resolved by **797ac1c3**: FEATURE-002 R2 permits a stable purpose-specific kernel-lock anchor without unlink-on-release races, owner fields or launch admission; FEATURE-005 R2 preserves authoritative non-derivable loss/source-reason metadata in the existing index while rebuilding only derived event/segment summaries. This retains losses when Native originals are unavailable and prevents rescan increments, without another metadata store or persistent read progress. **f06121ff** removes the residual shared-view verification obligation and AG bulk-hook exception, matching the discard decisions.

Verified all21 application artifacts against recorded base/current bytes, add-only scenario absence and stable feature R IDs. Reused unchanged, previously reviewed clauses/scenarios while inspecting all affected requirement/interface/data/verification couplings. Existing portable/four-cell/85% branch, native cycle/bothOS, fresh29/package/privacy, three final-SHA seven-job greens and manager-owned release gates remain. No product edits, tests, Native runs, broad inventories or new verification framework were performed or required for this static verdict.

Mind: reused NORM-001, the recorded owner scope correction and prior history/import/atomicity decisions; the superseded c38/345 record-restoration basis is not current authority. The two resolved data/locking lessons are recorded here; no duplicate note capture is needed. Owner's latest instruction permits implementation after this review and settled estimation, subject to manager prerequisite verification/assignment rather than another generic approval question.

# Manager prerequisite verification and implementation activation

At c073fd3490ff17580997a8dfa89ce6a464cfa6bf independent full21-artifact review passes the exact84b08cdf/f06121ff/797ac1c3 packet with no remaining findings. The stable-lock/non-derivable-loss corrections are included. ONE affected batch settles TASK110=13 and108=8, initial/prior estimates preserved. Manager verified closed103/104/106/109 prerequisites, live artifact equality and unchanged product bytes/shared index.13 is retained as one cohesive implementation outcome because imported event identity, safe saves and old-store retirement must agree; this is not elapsed-work inflation.

The owner's latest explicit instruction to optimize/discard drift and then start implementation is the authority for this reconciled packet; no generic owner reconfirmation is required. TASK110 is activated for developer/1. TASK108 waits for110, with final qualification/delivery requirements unchanged. Current specs and published1.0.9 remain unchanged until normal accepted application/release. Earlier stopped diagnostic grants are not restored.

# Bounded implementation clarification — actual import identity/outcome

FEATURE005 R4's no-blind-repeat requirement applies across invocations as well as within one command. Minimal data in the existing per-harness descriptor import value may retain the imported canonical event IDs, actual returned candidate SID when known, and verified native-event-ID/content-identity mapping after readback. Retain known materializations keyed by their actual native SID rather than overwriting the previous mapping when a later import starts. Keep only imported canonical/native event identities and a non-derivable source locator where necessary; do not duplicate a locator already resolved by the native interface. If native creation could have happened but its result is unknown, retain one separate unresolved import outcome rather than silently creating another conversation or destroying known materialization identity. Cover interruption during the native call, not only a caught failure after it. This is purpose-specific import identity/outcome, not a source cursor, byte offset, consumed-prefix hash, live owner record or new pending-operation framework/file.

The uncertainty prevents only automatic recreation of that same import. It is not a general launch/check/message/liveness veto and never authorizes an unrelated recipient. Reuse exact candidate discovery/readback where the existing native interface supports it; otherwise return a short import-status-unknown result and preserve the evidence. Definite non-creation is distinct from an unknown result. No automatic reset/retry on timestamps, generic transaction phases, broker, lifecycle ledger or manual runtime-file deletion follows. Existing known-session launch/resume and read-only collection remain independent. Developer records owning crash/repeat/candidate/ordinary-launch controls in110; actual Native qualification remains108.

# Bounded implementation clarification — portable receiving context

FEATURE002 R6/005 R5 permit ordinary materialization of a valid portable snapshot at a new receiving target without an interactive latest-local-source warning when there is no established local source for that receiving context. Portable provenance or copied origin coordinates alone are not a local source binding. A different stored source cwd versus the requested receiving cwd can identify explicit relocation, not a machine identity or proof of absence. Validate the actual receiving target/profile and existing materialization/import outcomes first; do not probe a remote source solely because its descriptor was copied, discard an unresolved import, or infer a receiving session from a saved SID.

For an established same-context local source that is missing/unavailable, retain the disclosed saved-history choice/noninteractive error. A valid source lookup, a typed absent source, a corrupt source and an unknown/unavailable operation remain distinct. New receiving materialization uses saved context explicitly in its result and never claims uncollected source turns were recovered. Do not add boot/machine/locality stamps, a registry, an additional CLI switch or a path-based liveness heuristic. Reuse normal receiving data and source validation; ambiguous identical coordinates do not justify pretending the source is current. Cover no-descriptor/copied-descriptor receiving roots, repeated local reuse and same-context missing/corrupt/unresolved-import negatives through the existing Core path. This clarifies portable handoff versus local recovery, not a new multi-computer synchronization service.

# Test-minimization outcome gap and bounded next proposal

TASK111's accepted bounded result is150 fewer cases/1.91% globally, four functions removed and no demonstrated runtime improvement. It does not fulfill a broad aggressive whole-suite simplification goal or prove the remainder necessary. Do not mislabel its closure, expand active108 silently or weaken the85%/Native/package contracts to claim success.

Manager used ONE existing pytest collection-only/no-coverage invocation (no test bodies or Native execution,1.9s) to locate a finite next candidate rather than start an audit framework. Current7697 selected cases/7729 including32 deselected. Eight existing Native proof/runner self-test files contain1364 selected cases: test_codex_progress246, test_ci_release193, test_antigravity_acceptance_protocol178, test_claude_channel_native_suite173, test_claude_native_context165, test_claude_darwin_native_fixture141, test_codex_native_gate135 and test_claude_native_gate133. This18%-of-suite region is a candidate bound, NOT a claim that1364 tests are redundant or a reduction target. Legacy filenames alone justify no deletion.

Next read-only proposal: examine these eight files only for coherent family-level consolidation of tests of the Native test scaffolding, preserving a minimal independent consumer/primary-failure/privacy/signal/OS oracle for each distinct contract rather than exhaustive per-field/status Cartesian repetitions. Retain actual32 Native cases, five-client receiving/history/cycle/MCP, packages and all unique product-recipient/import/data-loss guards. No production or Native-controller/provider edit, hidden loops, coverage denominator/exclusion/selection change or new general test framework is authorized. Identify concrete overlapping assertions and proposed retained cases, not a percentage-only greedy selection.

Active108 continues its existing Native/package qualification; this read-only candidate creates no new task, implementation authority, release gate or blanket hold. At a normal independent checkpoint developer may return one bounded viable reduction plan, or a concrete stopping recommendation if these families are already irreducible at required observable behavior. Any later implementation needs ordinary scope/estimate disposition; do not serially add small reduction phases to chase a number or launch an unbounded whole-suite census. Report the unmet broad ambition honestly in the meantime.

## Disposition of the bounded follow-up review

Developer's read-only eight-file recommendation is recorded at51566d2e:tasks/work/developer/1/TASK-108-resilient-runtime-release-integration.md. Manager adopts the concrete stopping recommendation for this release: do not start another approximately150-case trimming phase and call it aggressive simplification. Identified overlap includes the80-way runner composition stub,40-way retention product and doubled35-predicate Darwin proof mutations; those do not by themselves support a broad whole-family/global deletion or runtime improvement claim.

The remaining sampled families also hold distinct primary-failure, privacy, signal/handler, recipient/backend/profile/resource, consent/normal-exit, protocol/quota and persisted-history oracles. Passing32 Native happy-path cases cannot replace those negative checks; one malformed composite could mask independent missing guards. A larger coherent simplification would need a separately selected change to duplicate proof surfaces/consumers, not silent test removal under the frozen-controller test-only scope. No such implementation, unbounded corpus audit, smaller count-only follow-up or extra release gate is authorized here; no irreducibility finding or future-work promise is made.

The broad owner ambition remains explicitly unfulfilled;111 is only its accepted bounded1.91% result. Current108 continues the primary history/Claude qualification under its existing authority. Preserve85%/Native/package contracts and report any concrete later scope decision normally rather than retroactively treating this recommendation as completion or waiver.

# Bounded Codex primary-retention diagnostic disposition

Current108 accumulated three failed Native invocations: two Claude fixture assumptions were corrected and four Claude modes now pass within their recorded scopes; first Codex invocation3109 failed with provider0/rootinvocation1, but cleanup's pidfd/second-identity assertion masked the RAM primary and prevented controller.json export. The original Codex cause remains UNKNOWN; no version/product/Native policy diagnosis follows. Existing stopped3109/private archive remain preserved.

Manager dispositions the intervention as ONE changed-fixture diagnostic of the SAME existing Codex first node after5108568e's affected source assessment has no concrete blocker and current source/script/installed parity is verified. The change atomically publishes the existing private controller.json at BEGIN-finally before strict cleanup; actual caller/capsule causal5RED→5P and broader407P/3.12 checks are the basis, not a reason to replay unchanged code. No new field/collector/watchdog, Native query, product workaround, provider/policy/permission change or cleanup-identity relaxation is authorized.

Keep the existing approved isolated/latest-client/fixed-mock/900s route. Require either its normal functional gate or an actual retained primary stage/cause before cleanup. A failure/incomplete result or missing primary ends affected Codex action again and returns exact facts to manager before another attempt; no silent retry. A normal pass may continue necessary unexecuted existing Codex qualification under108, without repeating unchanged adequate passes. Other clients' independent work continues. Do not retrospectively assign the captured new cause to the old unretained case or claim cleanup was correct merely because a snapshot exists. Actual receiving/history/normal-exit/resources remain required; snapshot success is only observability. No owner confirmation, new task/estimate or generic extra gate is added by this bounded method correction.

## Disposition after the primary-retention diagnostic

The changed510 diagnostic failed but achieved primary retention: actual Codex controller.timer_start raised KeyError definition before provider requests (view1/provider0). The current named CLI timer is transient because its call omits --save; the same fixture nevertheless requires a saved definition and later parent-restored-worker proof. Public TimerCommand/docs require --name NAME --save for that scenario. This is a fixture input/expectation conflict, not a product/version finding, and does not establish the lost3109 primary.

Manager authorizes ONE corrected SAME Codex node after actual parser/consumer causal controls and affected source assessment/source-installed parity. Add only the existing boolean --save to the existing named first timer call so the intended saved/restored scenario is real. Keep interval1h, actual native target/name/UUID/owner/process/parent association, complete receiving/history/normal0 and strict cleanup/refusal/primary-retention oracles; no extra prompt, timer tick, model quota, product/dependency/provider/policy change or hidden saved definition. Do not reinterpret a transient timer as saved to pass. A new failure/incomplete/missing primary stops affected Codex work and returns exact retained facts to manager before another attempt. A normal pass permits necessary unexecuted existing qualification under108, no unchanged-pass replay. Other clients continue independently.

OpenCode's current900/watchdog124/inner registration failure has retained private archive/selected workspace but no classified cause yet. Inspect only the selected retained evidence before any further affected OpenCode attempt; no reuse of old generic-UNKNOWN guesses or source fix without a concrete cause. No waiver of required Codex/OpenCode functional qualification follows from either stopped case.

# Codex prospective-path empty-source correction disposition

Current corrected c9 progressed through first viewA receiving, Core0/private backend closure and exact external-worker cleanup, then failed second viewB's normal zero-turn quit: Core5 versus required0. Retained closed diagnostics locate MissingHistory(not_found)→allow_empty basis guard; B common events/losses/import are empty. The supplied rollout path is nonnull, but the exact Native SQLite SID row is ABSENT and no matching rollout was exported. No actual history mode/has-user-event/index-row presence or UI/version cause is established. The current source's absent_source rejects every nonnull locator before checking actual presence.

R1's bounded source assessment agrees that a prospective Native locator is not evidence of an observed existing/nonempty transcript. Manager authorizes the minimum owning correction: preserve/validate the captured HOME/namespace/exact SID filename, then positively establish supplied-file, exact-index and all same-SID native-file absence with no old import evidence, one existing Budget and rechecks. Existing file, foreign/unsafe path, unreadable/corrupt/ambiguous namespace/index or import evidence remains refusal. Do not erase the path or silently turn all MissingHistory into empty. Reuse the SAME absence predicate for ended-empty finalization and next empty continuation, with existing ended-owner, empty common/loss/import basis, current selection and inactive-writer guards. Preserve known nonempty history and unknown materializations. No dummy turn, fabricated Native file, API-created thread, mode/version gate, owner receipt, new progress bit or helper service.

Before Native: causal actual Core finalization→prepare tests must cover the reproduced prospective-path case, next continuation and known-content/loss/import/index/path/error/active-writer negatives; affected R1 source assessment, coherent relevant checks, fresh product-package/source parity apply. Then ONE corrected SAME existing Codex first node is authorized on the existing isolated/latest/fixed-mock/900s route. Necessary shared setup repeats are not freshness-only requalification. New failure/incomplete/missing primary ends affected Codex work and returns retained facts before another attempt; a normal pass may continue unexecuted qualification. This repairs already required zero-turn behavior within108, not a new Native feature or acceptance waiver. Other clients proceed independently; original3109 remains unclassified and c9 partial positives do not become a whole-node pass.

# Pi pending-selection capture correction disposition

Current isolated Pi first node reached actual CLI receiving and /reload completion with same SID/owner/stable endpoint/worker checks, then Core1. Closed existing diagnostics show launched-selection capture remained None; Native exit itself is not established by that wrapper result. A real Core/owning dispatch control reproduces the source boundary: callback changes descriptor while SDK discovery is transiently Unsupported, and wait_registration returns None before the SDK becomes ready. This is a demonstrated source defect consistent with the Native symptom, not a proven retrospective capture trace of every original failure.

Manager authorizes the minimum existing-parent correction offered at18a0f4a1, subject to affected R1 source assessment: retain pending observation of the actual captured child and accept only qualified owning discovery/current selection; metadata publication plus transient unknown does not itself prove supersession. Actual foreign/newer selected recipient, mismatch, descriptor/target CAS and no-old-republication remain protected. No forced capture from Unknown, suppressed required error, fake identity, startup receipt, persisted generation, extra observer/service or total interactive lifetime deadline. Corrected causal controls must prove actual managed file publication and exact restoration entry, not merely wrapper0; foreignB performs zero publication.

After coherent relevant checks and fresh product-package/source/helper parity, ONE corrected SAME existing Pi node is authorized on the existing isolated/latest/fixed-mock/900s route. Within the same literal turns/quota, require four common conversation events through managed collection BEFORE the first explicit CLI sync, plus the existing reload/worker/receiving/history/normal-exit oracles. Read existing common history to observe this; do not call sync to manufacture automatic evidence. A new failure/incomplete result ends affected Pi action and returns its retained primary before another attempt. Other clients proceed independently. Actual pass, not this source control, qualifies the Native outcome; no version-specific workaround, new case/matrix or release waiver is introduced.

# OpenCode external closed-worker fixture disposition

The selected current OpenCode archive has provider2 and initial/root/child/grandchild/unrelated routing facts. Its later registration/empty-worker wait must not be described as initial startup failure. The retained external timer record is closed with the same logical target and old recipient while the descriptor selectsB. Original PID death at that earlier instant remains unproved. Product intentionally retains closed proof for an external waiter; waiting for read_workers to become empty cannot establish later cleanup.

Manager authorizes the minimum existing fixture correction: retain the actual first-created WorkerRecord and its private proof, positively observe that ORIGINAL PID/birth ended, capture the bounded original/current row and proof into the SAME private controller report before assertions/cleanup, then use existing stop_captured_workers on ONLY that exact captured handle for a verified stale/closed row (or verified exact absence). Unknown, foreign, replaced, malformed, active or refused resources remain failure. No broad GC, adopting successor records, product auto-reaper change, Native query or parent-finalizer cleanup credit. Preserve current descriptor/history and saved definitions, return-to-root/new-SID routing, related-view worker preservation, receiving/history/normal0 and strict cleanup behavior.

Before Native: actual published owned-Python closed-worker consumer positives plus active/unknown/replacement/foreign/refused negatives, affected R1 source assessment and current source/helper/installed parity. Then ONE corrected SAME existing OpenCode first node on the approved isolated/latest/fixed-mock/900s route; no new model turn/quota/provider, collector/schema/framework or policy. A new failure/incomplete/missing primary stops affected OpenCode work and returns exact retained facts before another attempt. Normal pass may continue necessary unexecuted modes under108. Independent other clients continue, and no earlier generic UNKNOWN/root-cause claim is retroactively proved.
