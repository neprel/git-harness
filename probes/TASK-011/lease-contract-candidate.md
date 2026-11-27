# TASK-011 native lease investigation for manager review

Status: CANDIDATE FALSIFIED by the authorized native directory-mode fault. See
[actual failure evidence](writer-directory-fault-findings.md). The original
qualified proposal below is retained for independent assessment; it does not
provide runtime-generation authority.

Original status: experimental Linux evidence, not an approved common interface or a
lifecycle support claim. No common product file has changed. TASK-011 is not
submitted. TASK-018 remains open.

## Problem and evidence

RuntimeOwner currently binds agent_id, OS process identity and runtime_id.
register rejects every differing runtime while the old OS process is alive.
Pinned Codex0.165 can replace a thread writer inside one long-lived daemon while
retaining logical thread ID. The verified native writer object is more precise
than daemon PID, view PID, callback count, current descriptor or loaded snapshots.

- native-writer-proof3: explicit pin of an empty native lock, exact daemon
  boot/birth/executable, global kernel FLOCK owner and matching native FD;
  coordinated actual archive/unload revokes it, then same-daemon resume holds a
  distinct inode. Pinned old inode cannot be freed/recycled while witness exists.
- Eight current-proof corruption/foreign cases return unknown. Unexpected extra
  witness links also return unknown (failed proof2 retained).
- native-writer-hook-order: Start and End each observe their expected writer
  still held by the exact native parent. Source session/handlers.rs awaits End
  before persistence shutdown. Native command runner uses a new process session
  and kills its group on timeout/error.
- native-writer-end-timeout: actual End records entry, sleeps4s with native3s cap;
  both Ends are killed before after-delay marker, old writer revokes and a new
  same-ID writer completes a turn. No native bytes, lock paths or configuration
  are replaced by the fixture.
- native-writer-continuous failed an invalid oracle: ordinary quit/resume/new
  turn without archive ALSO changes writer inode even though loaded/list shows
  the root before and after. It is a backend replacement, not proved continuous
  runtime. Do not reuse the earlier snapshot interpretation.

All actual native calls use fresh private Docker home/PID/network namespaces,
positive grandchild syscall control, external IPv4/IPv6/DNS denial and unchanged
loopback socket audit. Client pin0.165, Node pin22.19 and dependencies unchanged.
These fixture scripts are not an installed Harness implementation.

## Candidate neutral interface, subject to a separate task and approval

An optional typed adapter operation could attest one EXACT stored runtime lease:
request includes NativeSession, expected RuntimeOwner and a bounded timeout;
result is current / revoked / unknown, bound back to the exact expected owner.
Unsupported/error/mismatched identity is unknown. It must not mean logical
session availability. An absent witness or missing metadata is NOT revocation.
Read-only probe cannot create state or repair/replace native files.

Registration could permit same-target replacement of an OS-live old owner ONLY
under the existing mutation lock after fresh exact old-lease revoked proof and
fresh new-owner current proof, with all existing target/native/cwd/harness/handoff
checks. Runtime IDs and canonical projection must be rechecked after lock waits.
Default behavior for adapters without this contract remains current rejection.
Cross-harness run handoffs retain their existing stricter proof and history pin.

Probe/message must require current runtime ownership in addition to logical
thread reachability. Sync/import/run source guards MUST still reject an active
logical writer even when an old lease of that same logical native ID is revoked
(TASK-009 R1). Do not substitute lease revocation for native inactivity.

Any delayed End operation must carry an immutable captured runtime_id/agent_id
binding, not select today's registration label as old-hook authority. Shared
stop_workers already accepts an explicit expected_owner; its final comparison
must keep rejecting a replaced descriptor. End must reserve a bounded stop attempt
if final sync fails, and managed helper must never detach or leave descendants.
No new public flags/env aliases, native-name common branches, central registry,
background history worker or JSON hook template are proposed.

## Codex candidate storage, not yet production

Explicit configured Start/manual registration could pin the native empty writer
object at a private target-scoped path on the SAME filesystem under native
coordination, validate native peer and stable source metadata, fsync a private
immutable proof, and derive an opaque runtime_id from that proof. Repeated binding
to the same verified lease should reuse one witness, not accumulate links.
Read-only checks validate the existing witness only. Native lock bytes/mode/path
must remain unchanged. Filesystem mismatch, unavailable kernel proof, unexpected
links, missing/foreign/tampered records and ambiguous states are unsupported.
Cleanup must not unpin an old object while a delayed old helper can use its token.

## Proof gaps that prevent acceptance now

1. Capture at End entry is not by itself sufficient for an arbitrarily delayed
   invocation. Native synchronous-await plus group-kill behavior is promising,
   but needs independent review of timeout/cancellation/parent-death ordering;
   exact old binding must be captured before work and revalidated, never inferred
   from current descriptor. A copied/replayed callback without that proof refuses.
2. Native WriterLockGuard cleanup has failure paths. A stale path can in principle
   be opened/relocked if removal/coordination fails. Same inode equality alone
   therefore does not prove a universally distinct acquisition generation. Need
   a justified fail-closed rule or a stronger native acquisition identity; do not
   waive this by assuming normal filesystem behavior or using timestamps alone.
3. Linux /proc kernel ownership proof is not a macOS implementation. No macOS
   lifecycle support is established. No CAP_SYS_PTRACE/pidfd_getfd dependence is
   proposed for users, and duplicating the native locked FD would change lifetime.
4. Private witness tampering must be covered independently in the future product
   contract, not accepted because synthetic fixture helpers call themselves trusted.
5. Actual installed adapter lifecycle, configured-hook merge, end-to-end delayed
   cleanup races and all required native acceptance remain unimplemented.

Manager should coordinate a separate neutral-contract task/review/owner decision
only after these proof gaps are resolved or an approved explicit support boundary
is defined. Existing alive-owner rejection remains unchanged meanwhile.
