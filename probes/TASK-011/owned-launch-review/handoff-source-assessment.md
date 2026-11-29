# TASK-011 same-SID handoff source assessment

Reviewer: reviewer/1. Source question in owned-runtime-source-notes.md after
supervisor R1 closure. No new implementation or native experiment performed.
Approved CHANGE008 includes saved-SID resume with existing Core handoff/writer
checks; this is a necessary adapter-local distinction within that scope.

The conflict is real: session._prepare_registration freshly probes the predecessor
for a valid launch handoff, even after the prior OS owner dies. By then the new
owned server must have loaded the resumed root before Core registration. A generic
lock probe correctly sees that same SID's new writer as active. Globally ignoring
the new PID or changing Core's predicate would weaken ordinary inactivity checks.

A private registration-only adapter is a source-feasible narrow solution. Keep
its candidate state local to this register operation. Special-case only all of:

- A real existing Core handoff and already verified incoming candidate; common
  lease/parent-child/digest/CAS/retirement guards remain unchanged.
- Exact predecessor owner positively dead, never unknown, and different from the
  new process; exact saved source SID, captured home/version and native cwd match.
  Missing or mismatched origin refuses, never resolves caller HOME.
- Fresh candidate process/birth/executable/selected-file facts plus actual UDS
  peer/home/version and sole loaded direct non-ephemeral root reverified within
  the operation budget, at that same source/SID/cwd. Refuse disappearance/change.
- Established pinned local-writer acquisition for that candidate root. The source
  must show that the positively loaded/ready root owns its local recorder, not
  merely that arbitrary thread metadata can be read. If this cannot be established,
  retain unknown; a matching SID or generic held-lock observation is insufficient.

Pinned thread-store/local/live_writer.rs acquires writer ownership before creating/
resuming the local recorder (create64-66,resume75-84), and retains its writer guard
with the live recorder. rollout/writer_lock.rs acquires exclusive SID locking while
holding home coordination. Those facts can establish that this exact positively
verified local new root cannot coexist with the predecessor/another pinned local
writer on the same home/SID. The old runtime is not being declared globally
inactive solely because its PID died: the narrow registration check recognizes
that the otherwise observed writer belongs to the exact admitted successor.
Complete source trace from native root publication and eventual pinned native
conflict/transition evidence must substantiate that invariant before support.
No OS-wide census, new lifecycle token or optional activation mechanism needed.

All other roots, homes, SIDs, unknown/dead-new candidates and ordinary calls use
the unchanged conservative probe/refusal. Do not expose the registration-only
answer through public check/send/history/prelaunch or reuse it after registration.
Keep Core's prior inactivity/history checks before starting the candidate and all
other retained writer references. A cold missing/available lock is an activity
snapshot, not a backend generation, writer lease or permission to publish native
history. Do not revive the rejected inode generation witness.

Concrete verification should include the real Core run/handoff path, not only the
accepted prior direct-register helper views (which had no launch.json). Exercise
same SID success with the new exclusive root, alive/uncertain predecessor refusal,
new peer/root/home/cwd mismatch/disappearance, source-lock conflict and normal
cold-probe active refusal. This belongs in the finite composition acceptance
scope, not an extra prompt campaign. Source code and exact Linux Docker fixture
still need review/preflight. Public adapter/default/capabilities/task acceptance
remain unchanged; no native Codex/Claude or owner state access occurred.
