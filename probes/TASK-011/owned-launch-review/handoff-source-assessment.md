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

## Precise positive candidate lock attribution follow-up

Developer's added pinned trace closes the publication ordering question but also
finds the relevant store-mode countercase: loaded/direct metadata is input policy,
and an InMemory store can retain rollout-path metadata. Therefore the original
conditional local-writer assumption cannot be replaced by metadata/path alone.
The proposed positive known-candidate fdinfo check is a necessary narrow way to
establish actual Local writer ownership for this one registration, within the
approved same-SID handoff scope. No exception is approved on weaker metadata.

Exact proposed condition is source-feasible: hold the existing home coordination
flock without create/unlink; open/fstat the exact captured-home SID lock, observe
it held, and match that same device/inode in the positively identified candidate's
own Linux /proc/PID/fdinfo as exclusive advisory FLOCK, exact process PID and full
0..EOF range. Use only that candidate PID with its birth/executable/peer/root/
endpoint checks before/after. No /proc/locks scan, all-process search, PID exclusion,
new saved witness or generation identity. Existing total deadline bounds reads;
unavailable/malformed/stale/unlocked/wrong-device-or-inode evidence is unknown.
Coordination prevents normal pinned create/remove/close races while inspecting;
process death and candidate changes still refuse. Do not turn this snapshot into
a lease for later IO or current-owner/callback authority.

Independent portable Linux Docker experiment: fdinfo-literal.py and log/driver
create a fresh fake lock namespace and one known literal Python child. A worker
thread tid8 acquires FLOCK in candidate PID7; its own fdinfo records FLOCK ADVISORY
WRITE7, matching major/minor/inode and0..EOF, while a separate readonly nonblocking
lock attempt is busy. After unlock the record is absent. It reads only that
known child's specified FD, never global lock/process state. Image91ef, no mounts,
network-none/cap-drop-ALL/privateHOME, child normal exit/container removed,
nativeCodex/Claude0. This validates kernel record shape, not native attribution.
Kernel /proc documentation and Linux man-pages describe the underlying per-FD
surface: https://docs.kernel.org/filesystems/proc.html and
https://man7.org/linux/man-pages/man5/proc_pid_fdinfo.5.html .

The pinned native guard takes coordination before acquiring and before dropping/
removing the SID lock (writer_lock.rs acquire and WriterLockGuard::drop). Match
native process/FD facts and exact source paths; an InMemory or readonly root
without the candidate's own exclusive SID lock must fail. Countercases include
another candidate/another writer, wrong inode/device/PID/range/type, unlocked or
vanishing FD, home/cwd/SID/peer/process change and alive/unknown predecessor.
Retain all real Core handoff/CAS/other writer checks. Ordinary public probe,
history and prelaunch stay strict; this is registration-local only.

No additional owner decision/framework is needed for this precise implementation
detail. Concrete code and tests still need independent review before an exact
finite Linux Docker native fixture. No native experiment/default/capability or
whole-task acceptance is authorized by this source assessment.

## Valid different-boot predecessor source coordination

Manager requests source assessment before a unit-level correction. FEATURE002 R6
states restored descriptors are not live registrations; current owner_from_entry
returns(None,False) for valid boot proof different from local_boot, without
resurrecting its RuntimeOwner. The same-boot registration exception currently
requires native.owner and therefore cannot handle this valid historical context
after the new same-SID writer is loaded.

A narrow alternative old-instance-ended condition fits existing requirements:
validate the exact CURRENT selected descriptor proof and its selected six-key
context slot, valid historical boot unequal to current local_boot, original
owner/label/source/target/cwd/opaque origin binding, and registered_owner(None,False).
This proves only that old OS instance is not current, not absence of another
logical writer. Keep native.owner=None and do not install the historical tuple
as current owner/enrollment or callback authority. Do not inspect or signal the
stored old PID; raw PID/birth values may coincide across boots.

Capture/recheck the historical boot, original owner and selected slot with the
same descriptor/handoff before and after candidate proof; comparing only unchanged
descriptor and current None owner would miss a changed historical binding.
Missing proof/slot, invalid/unsupported boot, mismatched fields, orphan/former-only
context and same-boot uncertain owner remain unknown. Existing same-boot dead
owner path remains exact. New candidate process/peer/root/home/cwd/native exclusive
FD attribution and real Core child/intent/CAS/all writer checks are unchanged.
No generic registered_owner semantics, publication predicate, new API/token or
process census change needed.

Portable source/unit cases should cover valid old boot, raw old PID/birth reuse,
missing/malformed/current-boot uncertainty, changed historical proof/slot, wrong
origin and candidate proof failure. No native reboot campaign or extra owner
decision is needed for this implementation detail. Exact corrected source still
requires independent review; no actual cross-boot native support is inferred.

Separately, manager authorizes preserving existing history_path/history_context
when common discover_session reconstructs a validated NativeSession. This is a
minimal generic existing-field preservation fix, not another field/API or native
branch. Upcoming source review must retain owner/cwd/session/first-target and
predecessor checks and exercise actual discovery/init propagation. It is not
implemented or accepted by this source-coordination note.
