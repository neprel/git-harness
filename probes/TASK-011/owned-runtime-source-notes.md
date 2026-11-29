# Private owned runtime integration notes (draft, no native execution)

Approved CHANGE-008/TASK-011. Private runtime.py draft implements owned peer/root
probe+single queue via reviewed client, captured-context-only history, and cold
writer checks. Not public capabilities. Fake/Python-flock checks only; no native
Codex/Claude or host user state.

Source-supported writer activity: pinned rollout/src/writer_lock.rs takes the
home coordination flock before acquiring/removing SID flock, retains SID ownership
through recorder work. Read-only probe opens native locks without create/unlink,
LOCK_NB only; busy coordination is unknown, held selected SID is busy. Missing
namespace is merely an inactivity observation (every pinned writer must create it
first), never a lease; native resume must still acquire its own lock. Requires
actual captured native home/cwd plus verified source bytes/version, not ambient
HOME or one dead PID/socket. No old inode witness/lifecycle generation claim or
global process census. Existing known references remain checked by Core.

Concrete source integration issue to resolve before native fixture: Core
_prepare_registration probes the predecessor during every valid run handoff.
If owned backend has already resumed the SAME SID, the generic cold native-lock
probe correctly sees that new backend's writer as active, so it cannot blindly
report old-session inactivity. The new direct root must exist before Core can
register it. Keep the Core predicate unchanged and distinguish the old captured
process from this positively verified new candidate during this one registration.
A narrowly scoped registration adapter can use the already verified new native
identity+exact sole loaded same root and pinned native exclusive writer semantics,
only after the predecessor's exact process is dead and home/cwd/SID agree. Recheck
the candidate/peer/root, never merely exclude an arbitrary PID or use a dead old
PID as universal inactivity. Current-source/native acquisition ownership and
stale/mismatched/other-writer controls must substantiate this before any integration
claim. If unavailable, refuse. No common contract/token/census relaxation.
This is a source implementation question within approved same-SID resume, not
permission for a new lifecycle mechanism. Manager/reviewer notified.

## Loaded-root trace and necessary store-mode distinction

Verified additional exact360319d8 Git blobs/SHA256 in owned-server-source/manifest:
message-processor.rs1550-1554 dispatches loaded/read to thread processor;
thread-processor.rs2977-2985 obtains loaded IDs only from ThreadManager real
CodexThread instances (not persisted/read-only views). thread-manager.rs1744-1753
reads those instances;2533-2577 publishes only after SessionConfigured. Core
session/session.rs1076-1190 awaits LiveThread create/resume,1262-1270 propagates
persistence errors;1914-1947 emits SessionConfigured after success.
LiveThread create/resume delegates to the selected store; pinned local/live_writer
acquires SID flock before creating/resuming recorder and retains it with live
recorder, as previously verified source manifests show.

Important countercase: canAcceptDirectInput is merely the multi-agent input
policy (thread-input.rs12-21), not local-writer authority. ThreadManager factory
supports InMemory as well as Local (thread-manager.rs488-550). InMemory resume
can retain rollout-path metadata (in-memory.rs631-657,1110-1123), so a non-null
path plus loaded/direct metadata ALONE is insufficient to prove Local ownership.
No registration-only exception implemented on that insufficient basis.

Minimum concrete positive condition: while holding the existing native home
coordination flock, the exact SID lock must be held, and the already positively
identified new backend's OWN Linux /proc/PID/fdinfo must show that same device/
inode under its exclusive FLOCK (matching PID and 0..EOF). Inspect ONLY that known
candidate PID, never /proc/locks, an OS process census or PID exclusions. Recheck
candidate identity/peer/loaded root and endpoint before/after. This gives actual
local writer ownership even if native effective configuration would otherwise be
ambiguous; readonly/InMemory metadata without the candidate SID flock refuses.
Existing probe writer-proof-helper.py/native-writer-proof* demonstrated Linux
FLOCK/FD metadata shape, but no old hardlink/witness/generation token or stale
lifecycle interpretation is reused. This proposed check is a registration-local
point observation, not optional activation or a writer lease for future IO.
Source coordination requested before implementing that narrow exception.
