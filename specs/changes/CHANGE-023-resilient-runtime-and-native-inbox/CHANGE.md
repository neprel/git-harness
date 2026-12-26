---
id: CHANGE-023
title: Simple native history collection and Claude Inbox messaging
status: draft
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

Manager completed the full proposed artifact/task consistency review. Independent affected packet review and one scoped estimate response are pending; no implementation/readiness verdict is claimed by this draft.
