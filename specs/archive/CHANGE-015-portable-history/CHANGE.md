---
id: CHANGE-015
title: Portable conversation history through Git between computers and harnesses
status: applied
approved_revision: efdf4c158e5e9ecd24a52f6dc2a957d27b72cc98
base_revision: bb25f110fb047c02ea9687bfb56afdcdfe5458b2
---

# Purpose

Owner-approved workflow: normal exit/checkpoint on A, commit/push history, pull on
B, start the selected harness and continue the conversation. Keep native origins
and machine-specific state local. No separate export/import step.

## Scope and authority

Owner2026-12-17: "portable history spec approved". This approves the confirmed
TASK-055/R1 behavior and authorizes its specification/implementation work after
independent requirements verification. It does not retroactively mean complete
replacement files existed or were reviewed at that time. Manager codifies that
scope here; no new product decision is required for internal record layout.
Independent review remains required before implementation assignment.

Discovery and independent acceptance: tasks/close/developer/TASK-055-portable-history-metadata.md;
probes/TASK-055-portable-history-metadata/correction-R1/CLARIFICATION.md;
probes/TASK-055-portable-history-metadata/reviewer-1/FINAL-ACCEPTANCE.md.
Preserve original rejected proposals as history; the corrected handoff governs.
No live synchronization, distributed leases, automatic branch merge, source model
transfer, transcript redaction, Git-history rewrite, new service or dependency.
No owner runtime repair is authorized.

## Coordinated base and changes

This successor is explicitly coordinated with approved active CHANGE-014 at
3399d8310ea1a730562bfcc90062ef6676fc72c6. Complete replacements below start from its
exact FEATURE-002/003/005 replacement bytes and preserve all default-history and
quiet-warning requirements. Do not edit CHANGE-014 or apply this successor over
old current files. Before application reconcile CHANGE-014 completion/base and
verify exact approved predecessor content; unresolved predecessor acceptance is
not waived. Current1.0.5 candidate is not evidence for this new format.

| Artifact | Operation | Current base SHA256 | CHANGE-014 overlay SHA256 |
|---|---|---|---|
| specs/current/git-harness/FEATURE-002.md | modify | 0c218c25642e34d71d1e27dfcc991e337f4c71eb82ec593a23488326a53957da | e9fc150d858c08cd87333864a85954f36f6e51397df750d37ba7fa4e193f2cb9 |
| specs/current/git-harness/FEATURE-003.md | modify | 2d3019315e94f63e3a5d8c419bb9d6d64d16c6bdd53ce424ca475ea3ddaad9a9 | 96e4564b16999385b795ac5d9b141a7010a1339ea78577cd95ee3fb8696b6a91 |
| specs/current/git-harness/FEATURE-005.md | modify | 2f815005a3f56054208a369f1b9e7b6a2399919108d97351168801b409e0f13f | 421d2e24913bd207ae401246614bdfb03fc9d806ad6e784f1c03a7bbe96d37f9 |
| specs/current/git-harness/scenarios/FEATURE-005-portable-history.feature | add | absent | absent |

## Design

One shared conversation store; reuse its existing ignored local checkpoint/import
runtime for native bindings. Adapters retain native format/origin validation.
The implementer documents the minimal versioned shared/local serialization mapping
in existing history documentation before changing product source; independent
review checks that mapping against these contracts. Do not add another registry.
Valid legacy history remains readable; normal durable writes separate metadata
without changing canonical segments or introducing a user migration command.

## Verification

Use the new Gherkin scenario and affected existing tests: metadata boundaries,
legacy readability/non-destructive publication/recovery, exact local resume,
uncertain import, same/different receiving harness/profile and Git-copy portability.
Use each adapter's common-format export/import and one composed actual mock-backed
Git handoff; no new all-pairs native matrix. Native execution stays in isolated
Linux Docker/hosted macOS; no host clients, owner profiles or paid inference.
Do not relax functional checks to pass CI, add fragile elapsed-time assertions or
claim aborted qualification as passing evidence. Resolve the current concrete
CI blocker before another full native run.

## Review request

Reviewer/1: independently inspect these complete replacements against the owner's
confirmed workflow and TASK-055 R1 acceptance. Check preservation of CHANGE-014,
portable versus local authority, current target/default/custom profile selection,
valid legacy content and local uncertain-import guards. Require no remote source
proof for a fixed snapshot and no new owner workflow or infrastructure. Record
exact file hashes and findings/verdict here. No product edits or native execution.

## Decisions and history

2026-12-17 manager draft after explicit owner approval of portable-history scope.
No implementation assigned until independent requirement review passes. This
approval does not cover automatic config/run integration (TASK-056) or universal
tmux fallback gaps. Existing archives, source evidence and owner files remain.


## Independent requirements review — 2026-12-17

Reviewer: reviewer/1, native thread01a220e2-cf30-7a21-bd3d-cc2b16bdf087. **PASS requirements/design scope; no blocking findings.** Exact four replacement/scenario hashes below; CHANGE.md before this review SHA39f966c068333c876346fabb027a52b6049d6738aec17e68dff18eae2f230788. Owner approval of the confirmed behavior is already recorded; this review makes no additional owner decision, source implementation, integrated acceptance or predecessor waiver.

| Artifact relative to this change | SHA256 |
|---|---|
| git-harness/FEATURE-002.md | 8d342fd42827633404352cf10813cabf33f70525709e84e5dcecd1d1694be009 |
| git-harness/FEATURE-003.md | 830810d9a99de9aed853bef8a929a0b316390fc7a1c8c0d2321d919f027f1550 |
| git-harness/FEATURE-005.md | 17181912058ea84ea179dc14854418b311cf46d4f70f9429c767139b90388707 |
| git-harness/scenarios/FEATURE-005-portable-history.feature | 5ffdb4105b84da519bd5132de65b2555b6c20ac1503da00904ef2dfac3ab1383 |

Compared the complete replacements and Gherkin with TASK-055's accepted R1 handoff and the manager-recorded owner confirmations. FEATURE-002 R6, FEATURE-003 R1 and FEATURE-005 R2/R4/R5/R6 cover normal exit/checkpoint A, Git push/pull, receiving current target/default or custom profile/model, new local continuation, unchanged-run reuse and no duplicate canonical prefix. Both same- and different-harness receiving paths are required. No remote inactivity proof, source-native files/profile/configuration, separate transfer command, distributed lease, live synchronization or automatic merge is introduced. Fixed snapshots are distinguished from one concurrently mutated store and independently divergent histories.

Portable provenance/projection boundaries are explicitly separated from native authority. Local exact checkpoint/resume, every required older saved reference, ownerless pending import, captured opaque context, changed-prefix refusal and uncertain-import non-repetition remain protected. A copied descriptor cannot revive an owner or authorize a stale callback. Valid version1 remains readable; normal durable writes separate local metadata without rewriting canonical conversation JSONL or Git history. Malformed/incomplete input cannot become empty history, and previews cannot convert either store. The five declarative scenarios cover handoff, reuse, pending-import refusal, preview immutability and origin-free metadata while retaining literal user path text. Additional boundary coverage is expressly assigned in R6.

Compared against exact approved CHANGE-014 overlays: FEATURE-002/003 add only portable-boundary clarification; FEATURE-005 deliberately replaces the shared-context persistence paragraph with the portable/local split and otherwise preserves the predecessor, including default automatic history, non-enabling read-only operations, quiet warnings, exact empty-Codex exception, transactions, provenance/losses and existing twenty synthetic codec pairs/shared Native cycle. The active predecessor is explicitly coordinated and its integrated acceptance/application remains required; current failed/cancelled qualification is not waived. Three current base hashes match bb25 and disk; the added scenario is absent at base/current.

Feasibility inspection finds reusable HistoryStore runtime transaction/import records under the existing logical-history lease, typed native read/write interfaces and owning adapter context codecs. Existing strict version1 index/session checkpoints currently contain native cursors/context, so a metadata split is substantive: merely stripping paths or changing callers is insufficient. The already required pre-source serialization mapping must distinguish portable projection/provenance from exact local lookup cursors, retain every needed local reference, and specify recoverable publication ordering and version1 reading. That mapping is a concrete subsequent design-review gate already in this draft, not a new owner workflow or a claim that the existing code implements portability. No technical infeasibility was established by inspection. Existing common-format controls plus one composed independent-root Git handoff provide the stated verification boundaries without a new all-pairs Native matrix.

No diagram is necessary for this bounded data-authority/workflow contract; Gherkin supplies observable cases. No tests or Native execution were run for this requirements review. Only this review annotation and reviewer evidence were written; replacement/scenario content, current specs, approved CHANGE-014, product source, owner state and LICENSE were preserved. Implementation mapping and actual behavior remain to be independently verified.


### Manager approval activation — 2026-12-17

Owner's explicit portable-history approval and reviewer/1 exact requirements PASS
activate this coordinated change for TASK-057. The four reviewed content files
remain byte-identical to the independent hash table. No renewed scope permission
is required. Document and independently review the serialization mapping before
product source changes, as already required above. Keep predecessor acceptance
and final application/release gates; current specs are not yet replaced.


## Manager application and archival — 2026-12-18

Applied exact independently verified owner-approved replacements after related TASK-053/054/057 closure and integrated requirement acceptance. Current source/format/history behavior is qualified by CI50148134761 attempt2 effective13 jobs, original per-OS native reports and formal final review; four final documentation corrections and final distribution receipts are independently accepted. Base/current and approved Git replacement bytes verified immediately before application; CHANGE-014 applied before its coordinated CHANGE-015 successor. No unresolved base conflict, requirement change or active affected norm was found. Preserve all approval/review history and archived predecessor content. Final reviewed metadata commit, repeated full CI and exact release publication checks remain separate gates; no release is claimed by archival.
