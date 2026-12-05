# CHANGE-010: Add Antigravity CLI interactive-session support

Status: completed, synchronized and archived 2026-12-05 after independent TASK-016 acceptance 890ce2b8. Earlier proposal, approval and review records below retain their original scope.
Manager: manager/1. Reviewer: reviewer/1. Related implementation: TASK-026.
Date: 2026-11-29.

## Owner request and intended behavior

Add Antigravity CLI to the supported harness set with the same Git Harness
functionality as Codex, Claude, OpenCode and Pi. The owner explicitly clarified
that ALL harness integrations target native interactive TUIs in panes/windows,
and specifically requested connection to an already open `agy` TUI. ACP was not
requested and is not the implementation mode of this proposal.

After normal integration configuration, the user starts `agy` normally in tmux
or an ordinary terminal. Git Harness registers that conversation and addresses
it through existing check/message/--from/watchers/timers/sync/stop operations.
Optional run/resume uses the same real TUI; it cannot be used to substitute a new
agent for a requested existing recipient. Sender operations do not infer.

Target specification: [FEATURE-012](FEATURE-012.md). Public harness selector is
`antigravity`; native executable is `agy`. One configured registration per target
folder remains, with directory and filename from GIT_HARNESS_DIR/FILE.

## Confirmed documentation and verification boundaries

Official documentation identifies the interactive CLI, exact conversation resume,
workspace-scoped selection, hooks and a transcript path. These are source leads,
not pinned runtime acceptance. In particular, loop Stop is not proved to be
session exit, transcript logs are not proved to be the complete native import
state, and a command that starts another agent does not attach to a running TUI.

Primary references checked2026-11-29:

- [CLI features](https://antigravity.google/docs/cli-features).
- [CLI reference](https://antigravity.google/docs/cli/reference/).
- [Conversation resume](https://antigravity.google/docs/cli/commands/resume).
- [Hooks and native payloads](https://antigravity.google/docs/hooks).
- [Conversation lifecycle](https://antigravity.google/docs/cli/conversations).

Implementation must resolve real existing-session control, identity/idle/busy
observation, actual session shutdown, native history materialization and isolated
mock-provider feasibility on the selected pin. Do not invent flags/paths,
silently reduce parity to read-only logs or spend real model credits to prove it.
Report a concrete unsupported native mechanism before changing the workflow.

## Planned specification delta

Apply the approved scope as a supplement during implementation. Synchronize the
current specifications only through the established completion lifecycle.

| Current document | Planned delta |
|---|---|
| SPEC.md | Add the fifth interactive harness, FEATURE-012 index entry and antigravity package in the existing source layout. Preserve the common architecture. |
| FEATURE-001 | Extend harness choices with antigravity; keep commands, defaults, exit codes and release1.0.x policy. |
| FEATURE-002 | Allow the antigravity object with common session_id and preserve its saved ID across switches. Reuse current tmux fields; do not reserve speculative native endpoint fields. |
| FEATURE-003/006 | Apply the same existing-TUI delivery/config/lifecycle contract. No new Harness method or mandatory ACP mode. |
| FEATURE-005/011 | Extend synthetic/native coverage from four harnesses/twelve ordered routes to five/twenty, including eight Antigravity directions. Retain exact native receiving/new-turn oracles and mock-only tests. |
| SOURCES.md | Add verified official CLI sources and the implementation's actual pinned artifact/format references. |
| TASK.md | Add TASK-026 and its edges below, preserving every existing task ID and dependency. |

The general existing-TUI clarification is the owner's intended workflow for all
harnesses. Existing accepted narrow-mode evidence and archived approvals remain
unchanged. Record actual limitations separately; do not retroactively claim that
an owned-run or tmux-only test proves arbitrary standalone-terminal attachment.
Any material existing-adapter gap is reported before substantial corrections;
this change does not silently reopen accepted tasks or authorize new control
infrastructure for them.

## Existing implementation audit and explicit gaps

Read-only source comparison confirms that accepted message paths operate on the
existing verified TUI; they do not spawn a replacement agent for message.
Codex's accepted route is its owned native app-server/remote TUI (CHANGE-008).
OpenCode uses its configured native TUI plugin and existing service. These facts
do not prove arbitrary retroactive attachment to an unconfigured window.

Claude currently implements the owned tmux fallback and returns Unsupported for
native admission. The owner restated experimental Channels as the primary path:
that is an open requirement, tracked by TASK-027, not a completed feature or an
approved substitution of tmux for native delivery. Plain-terminal messaging is
not established by the accepted Claude fallback test. No ACP requirement or
replacement session is introduced for any harness. Safe tmux fallback is currently verified for Claude, not all other adapters.
Universal safe-fallback coverage and arbitrary existing-window attachment remain
unverified; do not advertise them as complete. Substantial corrective design
or dependencies, if needed, must be reported before implementation.

## Task and release integration

Create TASK-026 in the normal unassigned developer queue, explicitly blocked on
approval/assignment. Its common dependencies are TASK-001/004/009/010/017, all
already accepted. Pi remains the active implementation until separately
coordinated; this proposal adds no agent, thread or parallel checkout.

After owner approval, add TASK-026 to TASK-015 dependencies. TASK-015's matrix is:

| From / to | codex | claude | opencode | pi | antigravity |
|---|---|---|---|---|---|
| codex | — | required | required | required | new |
| claude | required | — | required | required | new |
| opencode | required | required | — | required | new |
| pi | required | required | required | — | new |
| antigravity | new | new | new | new | — |

TASK-018 adds Antigravity provisioning/mock/native gates as the adapter becomes
ready. TASK-016 retains dependencies TASK-015/018 and includes the new supported
set in final compatibility/package/release verification. Initial numbering stays
1.0.0 in the owner's1.0.x series. No tag or publication is authorized here.

```mermaid
graph TD
  A1[TASK-001] --> A26[TASK-026: Antigravity CLI]
  A4[TASK-004] --> A26
  A9[TASK-009] --> A26
  A10[TASK-010] --> A26
  A17[TASK-017] --> A26
  A26 --> A15[TASK-015: twenty routes]
  A15 --> A16[TASK-016: release candidate]
  A18[TASK-018: hosted gates] --> A16
```

Existing TASK-015 prerequisites remain; the diagram shows only this change's
additional integration edges. Adapter acceptance does not depend on completing
all twenty routes first. Full advertised release support does.

## Verification, approval and completion

Reviewer verifies consistency with the common specifications, required existing
TUI workflows, source facts versus unverified interfaces, eight route additions,
package boundary and test plan. Owner approves the concrete change before code.
Do not report a planned interface as verified support.

After TASK-026 and the related integration/release work are independently
accepted, synchronize the current specifications and move this directory to
specs/archive/ with the same identifier. Preserve all existing archives and
approval/review records. No runtime session-migrate dependency or additional
generic service is introduced by this proposal.

## Review and approval record

Owner requested the specification/change and clarified interactive existing-TUI
scope. Concrete proposal review and implementation approval are pending.


### Independent scope/source review, reviewer/1, 2026-11-29

Reviewed the current SPEC/FEATURE-003/008 edits, proposed TASK-027 and this
CHANGE-010/FEATURE-012/TASK-026. Scope is consistent with owner instructions:
actual existing interactive TUI, native primary, safe tmux fallback, no ACP or
headless replacement. Claude experimental Channels is an explicit remaining
primary gap; TASK-027 is unassigned proposed work, not a claim of implementation
or new dependency/control-service approval. Prior accepted narrow evidence and
CHANGE-008/004 architecture remain preserved, not retrospectively reclassified.

One wording correction before the concrete owner decision: TASK-026's
"partial input/approval refusal" must be transport-specific. Refuse unsafe
terminal injection or unproved admission; do not impose blanket refusal on a
native queue that independently establishes safe admission. FEATURE-003 allows
verified safe queueing without empty terminal-composer proof. FEATURE-012's
neutral requirement to verify actual partial-input/approval behavior is correct.
This clarification prevents inventing a stronger restriction than the owner asked.

Shared tmux fallback routing already exists. Additional adapters' safe-input
attestation/native test coverage remains unverified; this is a coverage/correction
question, not authority to invent terminal-layout, tmux-only or extra operating-mode
requirements. Existing fallback120x40 evidence does not constrain a future verified
Channels/native route. Uncertain possible admission still forbids retry/fallback.

Antigravity proposal distinguishes source leads from pinned runtime acceptance.
Independently read official [CLI reference](https://antigravity.google/docs/cli/reference/),
[resume guide](https://antigravity.google/docs/cli/commands/resume) and
[hooks](https://antigravity.google/docs/hooks): exact-ID resume, separate hook
configuration and payload fields support the stated leads. Stop-loop notification
is not proof of process exit; transcript logs are not proved native import state.
Existing-session control, native import and mockability remain explicit unresolved
verification gates, not invented flags/protocols or promised support. No runtime
experiment was performed.

Five harnesses imply20 ordered cross-harness routes,8 new directions; TASK-026
adapter prerequisites and separate015/018/016 scope are coherent. Version1.0.0/
1.0.x, package boundaries, selective config, no new runtime dependencies/services
and owner publication gates remain unchanged. No speculative endpoint schema or
new Harness method is authorized. TASK-026/027 are unassigned; CHANGE-010 approval
and implementation remain pending. This review adds no code/native execution
permission. Only this existing review record was changed; owner/peer edits and
all historical evidence were preserved.


#### Review correction verified, reviewer/1

Verified the corrected TASK-026 and FEATURE-012 wording: unsafe terminal
submission during partial input/approval is refused without rejecting verified
safe native queuing. The wording finding above is CLOSED. Final proposal/source
review PASS; ready for owner decision. Owner approval, assignment and
implementation remain pending. No product or native checks were performed.

## Owner approval and priority — manager/1, 2026-11-30

After independent proposal review and correction closure, owner explicitly
directed implementing Antigravity before running the cross-harness routes.
This authorizes CHANGE-010/FEATURE-012 implementation in TASK-026, followed by
the twenty-route integration scope of TASK-015. Native existing-TUI parity,
normal configuration/consent, native-primary/safe-tmux-fallback and no replacement
ACP/headless session remain the reviewed target. Unknown native control/import/
mock mechanisms must be verified, not invented. Manager assigns developer/1 and
original reviewer/1; TASK-015 keeps its identity/assignment/history but waits for
accepted026. No new dependencies/common interfaces, paid resources or publication
is authorized. Exact bounded native test scope follows source verification.
Current feature synchronization/archive occurs after implementation acceptance.

### Approval/planning coherence review — reviewer/1, 2026-11-30

PASS revision8c6d0db: recorded owner approval applies the previously reviewed
FEATURE-012 existing-TUI scope without new requirements. TASK-026 retains its
identifier/history, developer/1 and original reviewer/1; all five prerequisites
are in done/. TASK-015 retains its assignments and prior history, now waits for
accepted026, and covers twenty directed routes including eight Antigravity
directions. Current TASK graph and scheduling agree. Independent metadata check:
27 unique task IDs, all references resolve and dependencies are acyclic.

Native-primary delivery to the same ordinary/tmux TUI, selective configuration,
original-owner lifecycle, real native import/new-turn proof, uncertainty/no retry
and safe fallback remain required. Source/control/import/mock feasibility is
unverified implementation work, not support acceptance or permission for a
native launch. No ACP/headless replacement, new service/interface/dependency,
paid inference or publication is inferred. Earlier audit/proposal statements in
this change are historical snapshots; accepted TASK-027 remains authoritative
for current Claude Channels support. Current feature documents plus this approved
supplement govern development until independent completion/synchronization.
No product/native changes or new specification requirements in this review.

## Verification refinement — owner-approved 2026-12-01

Owner explicitly agrees to the reviewed plan below after the explanation of
20 synthetic combinations, reuse of valid per-adapter native proof and one
all-five native cycle. Current FEATURE-005 R6, FEATURE-011 R7, FEATURE-012 and
TASK-015 reflect this approval. TASK-018 must use the actual named proofs in
acceptance/CI mapping. Native pairwise runs are no longer universal gates;
concrete unresolved issues may justify targeted pairs. Related integration is
still unfinished, so this change remains open.

Original proposal and independent review below are retained as historical
pre-approval records; their pending/unapproved statements describe that time.

Owner questioned the need for twenty native source/destination runs because all
adapters integrate through the same portable history. Manager proposes the
following replacement of pairwise native routing acceptance. This refinement is
NOT approved by the earlier Antigravity implementation approval; existing route
requirements stay effective until owner decides. No code/test gate is changed.

- Keep all20ordered combinations as synthetic actual-Core/adapter tests, checking
  selected source/destination, context/provenance, direction, projection/no-op/
  duplicate prevention and failures. Use current owning codecs with synthetic
  native files, not twenty unrelated fake converters.
- Verify each of the five adapters exports to the common event model and imports
  from it; its native receiving oracle must load prior context, complete a fixed
  mocked turn and export the resulting suffix correctly. Reuse accepted current
  evidence where it already proves those requirements; no automatic replay.
- Verify one native end-to-end cycle through all five harnesses and back to the
  initial harness: canonical prefix/content/provenance, documented losses, new
  turns, recovery/no-op and no duplicates. This is one sequence of five directed
  switches, not evidence that all20native pairs were run.
- Preserve component requirements for event types/tools/images/compaction,
  lifecycle, nested layout, cleanup and transaction faults. Run them at the
  appropriate portable or native boundary; no queue/nested/hosted gate is waived.
  Add another native pair only for a concrete unresolved integration issue.

If approved, update FEATURE-005 R6, FEATURE-011 R7, TASK-015 and relevant native
acceptance mappings/CI gates consistently. Native mappings must name the actual
per-adapter/cycle proof; never relabel a single cycle as twenty pairwise passes.
No new runtime interface/dependency/framework, session feature or paid inference.
Antigravity TASK-026 remains the current implementation priority regardless of
this verification decision; no route run is authorized by the proposal.

### Independent verification-refinement review — reviewer/1

Reviewed0335180: proposal is complete and technically coherent for owner decision,
not yet approved. Adapters exchange one canonical portable model; twenty actual-
Core/owning-codec synthetic combinations verify routing/projection/composition,
while each native receiving oracle verifies its actual importer/context/newturn/
export boundary. One all-five-and-back native cycle exercises accumulated state
and repeated real integration. This is not proof twenty native pairs ran and
does not require inventing pair-specific conversion infrastructure.

For clarity, the proposed cycle means actual Core sync/run/switch composition
with current registered adapters, native prior-context/new-turn and exported-
suffix checks at each of its five switches, preserving prefix/provenance/losses,
reuse/recovery/no duplicates. It must not be replaced by manually prepared target
files or a synthetic cycle. Reuse accepted native component evidence when it
still demonstrates the relevant implementation/pin/mode contract; no blanket
replay. A concrete unresolved interaction can justify targeted additional native
verification, rather than claiming composition alone removes that uncertainty.

Minimum approval-dependent synchronization: FEATURE005R6 states twenty synthetic
Core/codec combinations plus native per-adapter continuation/all-five cycle;
FEATURE011R7 replaces universal pairwise native runs with these named native
proofs and retains isolation/provider/oracle/no-required-skip rules. FEATURE011
R1/R6 retain explicit twenty synthetic coverage; update maintained CHANGE010/
FEATURE012/TASK015 matrix claims and real acceptance/CI mappings consistently.
No new test framework or gate API is required by this planning review. Component
queue/nested/layout/lifecycle/cleanup/fault/event/loss requirements and hosted
release gates remain; local evidence never silently replaces hosted results.

Owner approval must precede any current acceptance-criteria/gate relaxation.
Present20synthetic+5adapter-native-proofs+1five-switch-native-cycle truthfully,
not twenty native passes. Existing tasks/history/IDs and TASK026 priority stay
unchanged. No code/current-spec/gate change, Native execution or owner permission
question from reviewer; manager coordinates the pending decision.


## Adapter acceptance and current-spec synchronization — manager/1, 2026-12-01

TASK-026 accepted b358a54b after independent whole-task verification at87bcaeb4.
Current FEATURE-012 and common harness selectors/layout/coverage counts now
include accepted Antigravity scope and truthful verified limits. TASK-015 is
eligible. This does not accept routes, hosted gates or release. Keep CHANGE-010
open: related integration is unfinished and the separately reviewed verification
refinement above still awaits the owner. Do not silently apply that proposal or
archive pending requirements; preserve all original approvals and history.


## Verification refinement synchronized — manager/1, 2026-12-01

Owner approval now supersedes the earlier pending-decision status. Current
specifications/task acceptance use the reviewed twenty synthetic + native
per-adapter + one five-switch cycle plan. Developer/reviewer notified. This is
requirement approval, not acceptance of unexecuted integration/hosted/release
work; archive only after the related work is independently accepted.


## Local integration independently accepted — manager/1, 2026-12-01

TASK-015 is in done/developer, reviewed exact28d16dd2 with independent3291portable,
29distribution and byte-identical build checks. Approved20synthetic combinations,
per-adapter proof reuse, qualified all-five native history cycle plus targeted
final-close proof, portable repeated cycles and nested/worker isolation are accepted.
Preserve all failed cases and qualifications; this is not20nativepair or hosted
acceptance. Acceptance record/move are durably committed in8cafa8d7 alongside
concurrent developer018changes; those018changes are not accepted by015verdict.
No history rewrite. Keep this change open for its remaining related018/016 work.


## Hosted workflows accepted; final candidate active — manager/1, 2026-12-02

TASK-018 accepted e2527084 after actual CI/PR/manual build-only success at ac9 and
independent exact-distribution verification, publish skipped. TASK-016 claimed
88cb05f6 by developer/1 with reviewer/1; final documentation corrections require
updated tested distributions without changing accepted runtime functionality.
Keep this change open until that final related task is independently accepted.
No publication/tag/account change is authorized.


## Final release accepted and change archived — manager/1, 2026-12-05

TASK-026 adapter, TASK-015 integration, TASK-018 workflows, TASK-028 parity and
TASK-016 release are independently accepted. Current FEATURE-012 and related
common requirements are synchronized. Exact release source fb58d681 and tag
v1.0.0 passed CI47522825603 and Release47524966710; wheel/sdist publication,
public byte equality and clean installation independently verified. TASK-016
whole acceptance890ce2b8 closes the final related work. Owner authorized standard
Trusted Publishing including the first release; no manual first upload remains.

Moved this directory to specs/archive/ with its unchanged CHANGE-010 identifier.
Preserved all proposal contents, owner approvals, review history and historical
limitations; earlier pending/no-publication statements describe their own time.
No product behavior, support scope or upstream evidence changes in this closure.
