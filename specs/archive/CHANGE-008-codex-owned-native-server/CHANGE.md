# CHANGE-008: Own native Codex server and TUI for each run

Status: completed; TASK-011 independently accepted and current specifications synchronized.
Manager: manager/1. Reviewer: reviewer/1.
Related work: TASK-011. Date: 2026-11-29.

## Completion record — manager/1, 2026-11-29

TASK-011 was independently accepted at cb2ca37 after final review of submission
4650f51/product fd01feb. Full pinned Linux ARM native composition 8f1c09e was
independently accepted as evidence at 10bfed6; final portable/package verification
and qualifications are in probes/TASK-011/final-review/review.md. Synchronization
updates FEATURE-002/005/007 and the implementation plan. Native compatibility
remains limited to documented Codex0.165.0 Linux aarch64; hosted CI, other
platforms and cross-harness routes are not accepted here. All earlier reviews,
approvals and failed evidence remain preserved below and in Git/task records.

## Problem and source basis

FEATURE-007 requires verified registration, delivery, resume and hooks through the
common interfaces. The pinned managed daemon's hook environment does not provide
a verified per-launch selected-file channel; client hooks overrides are not
forwarded through the inspected TUI path. Explicit --no-daemon gives verified
process-bound hooks, but its native queue is unsupported. The inspected terminal
presentation does not establish safe input, so it is not a delivery substitute.

The native executable already supports both commands below. Source assessment
supports considering them together, not a claim of integrated native acceptance:

```
codex app-server --listen unix:///PRIVATE-RUN-DIRECTORY/control.sock
codex --remote unix:///PRIVATE-RUN-DIRECTORY/control.sock [resume SID]
```

Concrete source proposal: probes/TASK-011/codex-mode-cleanup-decision.md.
Native routing sources: probes/TASK-011/managed-routing-choice.md and its
managed-routing-source/manifest.json. Independent assessments are recorded in
probes/TASK-011/terminal-review/review.md and embedded-review/assessment.md.
Existing reviewed RPC, history, installed-hook and registration components remain
reusable; no native composition proof is claimed yet.

## Proposed launch behavior

For Codex launches made by Git Harness, the existing LaunchPlan invokes one small
foreground adapter helper. It owns exactly two native children: the native
app-server at a private per-run Unix endpoint and the native TUI connected to it.
The helper is not a daemon or broker and implements no replacement RPC protocol.
Use existing command arrays, installed invocation guard, launch directory,
canonical registration_path and child environment. Keep native logic inside the
Codex package; no new common adapter operation or public mode option.

Preserve the actual user-selected CODEX_HOME, configuration, hooks and native
history. Do not clone home, stop a global daemon, overwrite unrelated config or
bypass trust. The server receives this launch's exact selected-file context;
the native TUI retains interactive terminal I/O. Give server output a bounded
appropriate diagnostic destination, never inject it into the TUI input stream.
Startup and teardown are bounded; the user's interactive session is not given an
artificial total execution deadline.

Keep existing Core prelaunch history/writer checks, launch lease, parent/child
proof, intent retirement and final comparisons. The registered native server must
be a positively verified descendant of this run's foreground child. Do not widen
the existing embedded argv guard to accept arbitrary or reused managed daemons.
Direct user-native launches retain their own native mode and documented support.

## Registration and native delivery

Support idle registration without requiring a first user/model turn. On the fresh owned endpoint, verify
native executable, process birth, peer, version/home and exactly one loaded
direct-input root with expected cwd and requested SID on resume. Ambiguity refuses;
do not create a throwaway thread or send an initialization prompt to manufacture ID.
Call the existing registration service and capture its returned original receipt
once. Existing native SessionStart may remain idempotent; its lazy timing is not
the bootstrap proof. A fresh process/resume gets the normal new owner label.
This is not a promised atomic input barrier against a user typing immediately;
do not invent a terminal relay merely to enforce such a barrier.

Explicitly permit optional codex.socket in the current registration schema for
this verified native Unix endpoint, using the existing Core socket persistence.
The endpoint is routing data, not authority; probe and send must verify the exact
native owner and session independently and must not start a server. No current
TUI composer proof is needed for backend-directed queue delivery.

Use the existing native thread queue API with exact SID/text and its actual
admission receipt. Verify idle wake and busy queue on this composition; earlier
managed-mode evidence alone is not acceptance. Preserve uncertain admission and
no retry/fallback after possible admission. Do not enable terminal fallback on
the basis of the private visible-input parser.

## Original-owner finalization and history

On foreground TUI termination or launch failure, use only the startup-captured
Target, SID, Core label and RuntimeOwner. Attempt guarded final history sync and
always attempt guarded worker stop if sync fails. Never reconstruct the original
receipt from the current descriptor during cleanup, and never call unguarded
user stop as a callback fallback. Unpaired native SessionEnd remains unable to
invent cleanup authority. The helper's own original receipt supplies finalization.

Boundedly drain/terminate only the owned native children and clean only their
verified endpoint after exit. Verify final checkpoint/drain ordering; a forced
exit is not proof of a successful flush. Missing receipt, uncertain cleanup,
interruptions and helper crashes must have explicit outcomes. Manual stop/--gc
remain available; do not claim finally runs after an unhandled process kill.

Reuse accepted native history/storage code, captured home and existing opaque
history_context/prefix receipts. An RPC endpoint is not proof that a native file
has no other writer; keep required known-writer checks and native writer locking.
Do not add a global process census or infer origin from unrelated caller settings.

## Durable origin using existing ownership proof

Without enabled history, or after first/final checkpoint failure, the public
descriptor and current RuntimeOwner do not retain the captured native home or
launch cwd. Looking at the later caller's HOME is not recovery. Extend the existing
descriptor-keyed owners.json proof with an optional bounded native_contexts map;
do not add another registry, private-origin file or NativeSession target field.

The map associated with the currently selected descriptor proof has at most one
saved-SID slot per harness. Each slot contains exactly the existing data below:

```
native_contexts[harness] = {
    target: canonical registration file,
    descriptor: original published Core descriptor,
    boot: original Core boot proof,
    owner: original RuntimeOwner,
    launch_directory: actual canonical native cwd,
    history_context: existing opaque adapter-owned value
}
```

H/SID, Core label and endpoints come from the original descriptor; do not duplicate
them in separate fields or invent a new ownership token. Slot harness and SID must
match its saved harness record in the current descriptor, and original owner/boot
must agree with its captured Core binding. No transcript or credentials and no
additional profile/configuration fields are reserved for future use. This is
private proof metadata; the public descriptor addition remains only codex.socket.

Capture under the existing registration lock and proof-before-descriptor
publication boundary. Carry former slots only from the previously CURRENT exact
descriptor proof and only while their SID matches the saved public harness record.
Never promote an unpublished orphan proof by scanning old records for a SID.
Replacing a saved SID still requires existing old-writer checks; this metadata
does not remove still-required enrollment, checkpoint or writer evidence.

Restore current NativeSession cwd/context only from its exact validated descriptor
proof. For former saved SIDs, retained_native_sessions supplies the validated
captured slot, including after harness switching clears an obsolete socket and
when no history index exists. Shared history must preserve captured non-null
context rather than overwrite it with an absent checkpoint. The common layer
validates generic identity/canonical paths but never parses native history_context.

Missing, mismatched or disagreeing required context is unknown, with no ambient
home fallback or current-owner repair. Existing selected enrollment validation
and new launch/write target context remain strict. Source reads use captured cwd
independently of caller path spelling. Preserve old absent-context proof behavior;
new extended private proofs need not be readable by older strict binaries. Preserve
optional activation proof/rollback data when updating this existing proof store.
Origin validation is not a new precondition for owner_from_entry, registered_owner,
explicit user stop or stop --gc. Those operations retain their existing owner and
worker identity requirements independently of optional history-origin metadata.

The legacy one-SID-per-live-owner rule stays. Different live SID replacement
remains refused; returning to a SID is not a fresh optional activation epoch.
This proposal does not enable the optional CHANGE-004 activation contract for
Codex or grant unpaired hooks authority over same-process reentry.

## Verification and completion

After approval, implement the minimal composition, review its source and then use
the existing pinned isolated Linux mock-provider foundation to verify:
- Idle registration before inference, exact selected file including same-cwd file
  choices, Core child proof and fresh-process resume with saved context.
- Actual private-endpoint idle wake/busy queue, exact admission and uncertainty;
  no startup during probe/send and no terminal injection.
- Native import/readback, writer conflict, same saved/restored SID/prefix and a
  new turn whose fixed provider request includes the earlier context.
- Original-receipt cleanup, changed/newer owner refusal, sync-failure-to-stop
  behavior, normal native drain and bounded startup/error/interrupt cleanup.
- Disabled history and failed checkpoints still preserve exact origin after
  server death and harness switches; wrong caller home/alias cannot redirect it.
  Missing/invalid selected proof and unpublished orphan context cannot be repaired
  from retained metadata. Verify old proof compatibility and existing activation
  transaction preservation, including registration interruption boundaries.
- Existing portable/build/package gates, installed resources/config preservation
  and promoted reusable native tests for supported behavior.

No real subscriptions/tokens are used. No new dependency, custom daemon,
generation framework or common startup interface is authorized. macOS and all
cross-harness routes retain their separate verification requirements; this change
does not by itself accept TASK-011. After related implementation and independent
acceptance, synchronize current specifications and archive the same identifier.

## Review and approval record

Owner explicitly approved the reviewed CHANGE-008 in manager/1's thread on
2026-11-29, replying “опдтверждаю” to the concrete approval request. This authorizes
the per-run owned native app-server/TUI mode, optional codex.socket and the exact
bounded captured-context extension specified above. It does not approve a new
common adapter operation, generic framework or additional reserved fields.
Implementation and independent verification remain required before support is
advertised, current specifications are synchronized and this change is archived.
Earlier proposed/pending statements below retain their historical review state.

Source-level feasibility is assessed in the reports above. This concrete change
awaits reviewer verification and explicit owner approval before implementation.

### CURRENT independent review — reviewer/1, 2026-11-29

Verdict: ready for explicit owner decision on this scoped launch behavior.
Reviewed proposal content SHA256 before this review append:
`b3f407fc5b3e2fe58daa06de75c7551f51fdc10fb45cdf159d804ecaa363e505`.
This is source/design readiness, not owner approval, implementation authorization,
native acceptance or TASK-011 completion. Status above remains proposed.

The proposal provides a concrete usable alternative: one foreground run helper,
one owned native Unix server and one connected native TUI; pre-first-turn native
root bootstrap; existing Core register receipt frozen at startup; backend queue
with actual receipt; original-owner finalization. It reuses existing Core child,
lease, history and mutation checks. No persistent Git Harness service, common
operation, optional activation epoch, terminal parser expansion or extra runtime
dependency is introduced. No demonstrated cheaper already-verified complete route
or architectural contradiction blocks the owner decision. Explicit optional
codex.socket is a necessary specification delta to FEATURE-002's currently named
optional fields; generic Core persistence alone was not specification approval.

The following existing requirements/gates remain binding within this decision:

- Startup must actually establish the sole intended loaded root before inference,
  with exact peer/process/home/cwd/version and expected saved SID. Native lazy
  SessionStart is not a substitute. RegistrationReceipt contains descriptor and
  enrollment; compose the captured legacy owner from that returned label and the
  already verified native identity. Do not recover a receipt in finalization.
- Preserve actual config/home/trust, including Remote-mode cwd/permissions
  semantics. Public direct-native/manual paths retain explicit support limits.
  Endpoint routing does not grant owner or writer authority.
- Prove cold/bare-descriptor history access after server death and first/final
  checkpoint failure with unrelated caller HOME/CODEX_HOME. Existing context or
  checkpoint may suffice; test that exact route first. If not, identify the exact
  missing canonical-origin data and review the minimum Codex-local locator before
  adding fields. Missing/mismatched origin stays unknown. This proposal does not
  approve a generic persistence system or automatic ambient-home fallback. The
  earlier D1 source finding remains a concrete implementation gate, not a reason
  to invent storage before its actual cold-path test.
- Define and verify native drain/final-checkpoint ordering. Successful finalization
  must not claim final flush from a forced or uncertain exit. Stop still gets its
  guarded attempt after sync failure. SIGTERM may drain busy native work; bound
  startup/teardown and report uncertain/error outcomes without timing out the
  user's interactive session or silently stopping a global daemon.
- Keep known-writer/native lock checks before launch/import; a fresh endpoint or
  dead owned process is not global writer inactivity. Preserve changed-owner and
  old callback refusal, and do not add a universal client census/generation rule.

These clarify the proposal's stated verification conditions, not new product
features or authority. Exact implementation/source review and a specific pinned
mock-provider fixture preflight precede native execution after owner approval.
No additional prompt campaign or automatic native retry is authorized by this
review. Owner should be told that the route changes Git Harness Codex launches
from ordinary native mode to a per-run owned backend with bounded teardown; it
is not merely a hook configuration edit. No current-spec synchronization/archive
until related implementation is independently accepted. Root AGENTS.md, LICENSE
and peer product work were preserved; reviewer ran no native client for this review.

### CURRENT independent review — explicit choice B, reviewer/1, 2026-11-29

Verdict: ready for explicit owner decision, including the now-concrete durable
origin delta. Reviewed complete document SHA256 before this append:
`71377f0af08970b7c8b033f6d174022b8590c80128eae622f8b4e44ec7fef76b`.
This latest review supersedes the earlier undetermined-origin-field caveat and
absolute pre-first-turn wording. Historical reviews remain preserved. Owner
approval, implementation and native execution are still pending.

The bounded native_contexts map matches coordinated choice B: existing CURRENT
proof store, one slot per retained public harness/SID, captured target/cwd/opaque
context and original descriptor/boot/owner, with existing source/endpoints derived
or checked from that descriptor. Selected slot capture uses final Core identity
inside the existing proof-before-descriptor publication; carry uses only the
previous current descriptor's validated slots. No historical proof scan, orphan
promotion, new NativeSession field, separate origin file or generic registry.
This identifies the needed data and routing before owner approval; serialization
review remains limited to those data, not future reserved fields.

The proposal explicitly covers cold disabled-history/checkpoint-failure recovery,
three-or-more harness transitions, cleared public socket fields, caller-home/cwd
alias differences and missing/invalid/orphan context refusal. Common code restores
captured cwd and preserves known opaque context without parsing native home.
Retained legacy-source hydration must be distinct from optional enrollment
hydration; checkpoint None cannot erase a known capture, and conflicting known
contexts stay unknown. Original descriptors/owners in former slots are historical
routing evidence only: they cannot enroll/revive the selected owner, authorize a
stale callback or remove a writer exclusion. Explicit user stop retains its
existing verified-worker contract without requiring native-origin availability.
Old absent-context and optional activation/transaction behavior remain covered.

Idle registration means no initialization turn is required to discover the root;
it is not an atomic barrier against a user typing immediately. The clarified
wording avoids introducing a terminal relay. The remaining source/native gates
are concrete and finite: exact idle root/peer and receipt, Remote config/cwd/home,
actual queue idle/busy/uncertainty, writer/history checks, original-owner cleanup,
drain/checkpoint ordering and bounded interruption/error handling. No private
unknown-only terminal expansion or universal generation mechanism is required.

No blocking consistency, feasibility or scope defect remains for this owner
choice. Approval would authorize the specified launch composition and narrow
neutral proof-context reuse, not native support acceptance or a safety waiver.
Implementation source/serialization and exact scoped mock-provider fixture
preflight must still precede native verification. No current-spec synchronization,
archive, product edit or native client execution was performed by this review.

### CURRENT exact D1 source-shape verification — reviewer/1, 2026-11-29

Verified e4d74d9 plus the latest minimum clarification in the existing concrete
brief, SHA256 `adbbc8f34fe0fb74dbace6cac1bbeb9876fb0919f89a250c0f626cfd30ceb7e6`.
Owner-decision readiness remains confirmed. No owner approval, implementation or
native execution is implied.

The concrete slot contains exactly six keys: target, descriptor, boot, owner,
launch_directory, history_context. Harness is the map key; original descriptor
supplies its SID/label/endpoints, so no duplicated identity/socket/profile fields
are needed. The bounded map lives on the current selected proof and carries only
validated slots from the prior current pair while saved SIDs remain. Existing
legacy proof and optional activation intent construction include the context
before sealing/publishing their digests; unresolved transaction contents must not
be changed afterward. This matches the agreed narrow durable-origin delta.

The listed source points cover current hydration, retained legacy hydration,
checkpoint None precedence/conflict, and launch-candidate construction. Retained
legacy locations must not enter code assuming enrollment.key/transaction_id, and
must not suppress existing enrolled or distinct writer references. Actual source
cwd comes from validated capture; new LaunchPlan cwd/target checks stay strict.
No historical/orphan scan, implicit checkpoint creation or old-origin promotion
is introduced.

The latest clarification correctly keeps owner_from_entry/registered_owner,
explicit user stop/--gc and original-receipt worker stop independent of origin
validation. A locator neither creates current owner/enrollment authority nor
changes the cleanup receipt. Publication/restoration can refuse invalid origin;
that does not make verified worker stopping depend on history availability.

No further data fields or framework are necessary for this stated source design.
Implementation must still verify the existing atomic/intent/rollback behavior,
old-proof compatibility, cold/no-checkpoint multi-switch routing and all native
composition gates. This is the exact limited serialization choice eligible for
the owner's decision; current requirements and defaults remain unchanged until
that approval and subsequent implementation acceptance workflow.

### CURRENT FINAL source review — reviewer/1, 2026-11-29

Final verdict: READY FOR OWNER DECISION. Verified current document SHA256
`ff978c32a69ffc98c5e26a6d8c75304d1aca69ff182200deb131f802e501578e` before this append. The explicit payload
uses exactly target, descriptor, boot, owner, launch_directory, history_context.
Here descriptor means the original published descriptor; there is no seventh
originaldescriptor field. Current-proof-only carry/restoration, former legacy
routing, no orphan promotion and cleanup independence match the agreed source
choice. Earlier conditional/undetermined D1 wording is historical and superseded.

The decision scope is the per-run owned native server/TUI launch route, optional
codex.socket and this limited neutral captured-context reuse. No additional future
data, registry, common operation or generation framework is needed. Implementation
source/serialization, existing transaction/owner/writer guards and scoped native
verification remain required after explicit owner approval. No implementation or
native execution is authorized by this review.
