# TASK-022 proposal re-review, round 2

Reviewer reviewer/1, 2026-11-28. Exactdd7932ddff201ae3a869628409c22349a8bcac20.
Verdict: **further contract revisions required**. D4 now presents a concrete
owner policy choice; this is progress from the original problem statement.
It is not approval of that choice, the implementation contract or native support.
Do not bundle a policy preference with permission to implement the remaining
ambiguous protocol. Original accepted negative assessmentef40046 is preserved.

This is source-only: proposal diff, current session/register/check/delivery/
worker-stop code and prior independently reviewed evidence. No native launch,
container, model, product/common/current-spec edit or test rerun.

## Addressed at the model level

- D4 explicitly proposes an exception to FEATURE-002 R3, restricts it to the same
  verified process, handles same/different SID and excludes a newer simultaneously
  current view winning by age. Retaining the conservative rule is explicit.
- D1 moves final Core label generation before enrollment, records an intent,
  rejects arbitrary manual enrollment, freezes a complete bound object and
  requires independent invocation/responder provenance. These are useful
  normative requirements, not evidence that a native implementation meets them.
- D3 distinguishes irreversible retirement from inability to prove it. Loss,
  reload and endpoint replacement remain unknown; bounded exhaustion refuses.
  Forgetting evidence cannot reactivate a token. No inode workaround is revived.
- D2 correctly admits Core's lock cannot freeze native state. Registration may
  publish a stale snapshot after a valid native observation, PROVIDED consumers
  obtain exact-binding proof and no future side effect borrows another binding.
  The proposed old-trigger barrier avoids implicit killing during init.

The snapshot interpretation is reasonable for registration itself: a descriptor
can outlive a native transition just as it can outlive an exiting process. It is
not a general permission to run future actions. Delivery remains excluded, so
this does not solve Pi's asynchronous receipt or native admission races.

## R2.1 — Separate explicit user stop from integration cleanup

Lines117/141-146 require later stop to verify the exact native binding and assume
a captured BoundOwner. This is suitable as an automatic callback restriction,
but it also reads as a new precondition for public `stop`. Current FEATURE-002 R5
requires stopping trigger processes, not the harness. Current stop_workers can
honor an explicit user's target/selection using verified worker proofs without
an adapter availability request; expected_owner is optional for that path.

Concrete case: the user's own worker PID/birth/command proof is valid, while the
native endpoint disappeared on reload and exact activation result is unknown.
Under the draft's mandatory native gate, user stop cannot stop that known worker.
This changes public behavior beyond the proposed R3 supersession exception and
removes a useful safe local cleanup path. It must not be introduced implicitly.

Specify two caller classes: automatic cleanup must use its captured exact binding
and cannot acquire newer authority; explicit user stop must retain its approved
target/selector and verified-worker safety contract unless a separate semantic
change is proposed. User-authorized trigger cleanup must not itself establish
native revocation or permit replacement when activation remains unknown. State
what endpoint cleanup, if any, each caller class may perform.

## R2.2 — Complete the durable-intent recovery rules

The same-intent rule is safer than minting a new label, but there is still no
complete transaction state/compare-and-publish definition. Specify:

- Exact durable intent fields, schema/version, target/launch/boot/process key,
  native transaction identity and proposed descriptor/proof binding. Define
  whether “tuple” equality includes transaction and responder identity.
- At every retry, require the stored prior descriptor digest to match the
  current predecessor, OR recognize the exact already-committed successor.
  All other descriptor/intent mismatches must conflict without overwriting
  current native IDs/endpoints or reassigning the pending tuple.
- Same-activation repeated-init fast path: reuse its existing enrolled label
  and binding rather than generating another enrollment. Define duplicate
  invocation and acknowledgement replay behavior explicitly.
- Intent completion/retirement: when a committed transaction ceases to block
  the next legitimate activation, how completion is proved after a lost reply,
  and how any deletion/compaction remains crash-safe. One retained uncertain
  intent can deliberately block; a committed one must have a defined lifecycle.
- Uncommitted but enrolled activation retired before publication: specify
  whether this permanently blocks, or a proved abort is possible. Either can
  fail closed; do not let an implementation guess abandonment or reuse.

“Publish proof then descriptor atomically” must describe the existing two-file
commit point precisely, not imply a multi-file/native atomic transaction.
Current register retains the old proof digest before descriptor replace. Define
the analogous intent/proof/descriptor states and recovery classification at each
write boundary. A small state/transition table is sufficient; native mechanics
may remain adapter proof gates. Do not hide mutation/repair in read-only verify.

## R2.3 — Define read-only snapshot consistency accurately

The statement that the existing target lock orders Core descriptor readers and
writers is not true for current check_registration (`session.py:592`): it reads
registration/proof then probes without acquiring mutation_lock. Current check
must not modify files. Reusing today's mutation_lock would create/open its
runtime lock and cannot silently become a check side effect.

Specify a coherent bounded snapshot strategy for check (or explicitly permit
a stale diagnostic snapshot with exact binding), distinct from mutation
serialization. If a retry/re-read is needed, define its bound and uncertain
outcome; do not assemble a report from a newer label and older native proof.
Do not claim all readers are already serialized. Trigger creation must likewise
have an explicit current-binding authorization point; its later delivery still
needs fresh expected-owner checking. The proposal may state a conservative
policy rather than adding an unnecessary lock to a read-only command.

## Readiness and preserved limits

The policy question is now intelligible: retain current live-session prohibition,
or allow the narrowly defined registered-activation replacement while the former
logical backend stays alive. Only the owner can decide it. The document's own
gate says a reviewed safe contract is needed before the first two approvals;
R2.1-R2.3 must therefore be resolved before presenting this package as ready for
policy-plus-contract approval. A policy-only decision must be explicitly scoped
to grant no implementation authority.

Adapter invocation provenance, responder authentication, native never-reused
state and actual races remain implementation/support proof gates, not completed
evidence. Same-process route-only scope may remain unsupported where those gates
cannot be met; reload/distinct-process/manual enrollment/delivery/history writer
authority remain excluded. TASK-021 and all prior qualified Pi/OpenCode verdicts
stand. TASK-022's original completed assessment stays done; CHANGE-004 stays
proposed. No new native experiment or implementation is authorized. LICENSE and
peer work preserved.
