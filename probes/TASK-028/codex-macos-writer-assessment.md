# TASK-028 Codex Darwin writer preparation — developer/1

Next scope is the pinned Codex 0.165.0 macOS port. This checkpoint changes no
product, platform gate, fixture or native-client invocation. Pi actual acceptance
2567ca8d is retained; Codex, Claude and the shared five-adapter cycle remain open.

## Observed rejection of an insufficient proof

Run from `works/`:

```sh
uv run --locked python ../probes/TASK-028/check_darwin_flock_flags.py
```

[Controlled observations](darwin-flock-flags.json) use ordinary Python processes
on Darwin ARM64, not Codex. Read-only `proc_pidfdinfo` returns the expected
176-byte vnode record and the controlled file's device/inode. FWASLOCKED becomes
true on lock acquisition and stays true after explicit unlock. A different
process can then hold the same inode while the former holder retains its FD
and flag. Thus same inode, FWASLOCKED and a conflicting flock together do not
identify the current holder for an arbitrary process. The child exits zero.
The repeat result is byte-identical; Ruff passes. No raw PID/path or source
snapshot is retained here.

[Immutable Apple source metadata](darwin-flock-flag-source-facts.json) records
the four primary sources. In `kern_descrip.c`, sys_flock sets the flag only after
successful acquisition (5495–5500), while unlock takes a separate branch
(5476–5479). `proc_info.c` exposes fileglob flags through proc_fileinfo.
The earlier [F_GETLK observation](darwin-flock-observation.json) also remains
insufficient: the reported flock PID is -1.

## Candidate conditional argument, not an implemented proof

[Pinned Codex source metadata](codex-macos-writer-source-facts.json) was freshly
retrieved at commit 360319d8dee62d87e2d59fc0c21805d79519cfed. API bytes, size and
Git blob hashes were verified; writer_lock.rs also matches the pre-existing
TASK-011 source SHA256. New upstream contents exist only in private temporary
`.data` files outside Git.

The pinned WriterLockCoordinator takes coordination before opening/acquiring
the SID file (writer_lock.rs 43–85). Its guard owns a private File. Guard drop
takes coordination, closes that File, removes its name and then releases
coordination (174–195); it does not explicitly unlock and retain an open FD.
If coordination acquisition fails, returning from Drop drops the File field.
Stale cleanup (124–170) and publication probing (88–106) also use coordination
and temporary Files. LocalThreadStore retains an Arc of this guard in its live
recorder entry; create/resume acquire it before constructing that recorder.

This suggests a narrower argument: while an observer holds the same native
coordination lock, a successfully locked SID descriptor of the exact verified
pinned server cannot be in the generic explicit-unlock/open-FD state above.
That argument depends on the native lifecycle and every relevant descriptor
path, not merely on a Darwin flag. It is not yet product verification or a
general-purpose lock-owner API. Remaining work includes checking the complete
descriptor lifecycle and Rust/macOS lock mapping, bounded descriptor inventory,
concurrent closure/reuse and namespace checks, and preserving exact server
verification at the sole expected-process call site.

Current `RegistrationAdapter.probe` verifies the exact server before and after
the writer check, plus loaded direct root SID/path, endpoint identity, ended
predecessor and unchanged Core handoff/intent. Loaded-root metadata alone is
not substituted for current writer attribution. Linux procfs proof is unchanged.

Other port work still includes platform-specific native pins, executable and
environment identity, endpoint spelling, and existing actual-fixture readiness.
No broad platform enablement is justified by this checkpoint. Any coherent
implementation goes to the original reviewer before manager-coordinated hosted
native execution. No local native client, push, dispatch, release or archive.

## Completed source checks and minimum proposed delta

[Rust source metadata](codex-macos-rust-source-facts.json) verifies the pinned
Codex toolchain file: channel 1.99.1. Rust's matching std unix implementation
maps Apple File.lock to flock EX (1321–1336) and File.try_lock to flock EX|NB
(1369–1384). This is source correspondence, not execution of the packaged client.

Within the pinned coordinator module, the SID File field is private and only
constructed by acquire. It is neither exposed nor cloned there. The local store
clones an Arc of the guard, retaining the same owning guard until its last user
finishes; this does not create an unlocked descriptor. All successful temporary
SID acquisitions in publication and stale cleanup close their File while under
coordination. Guard teardown closes its File rather than explicitly unlocking
it; an error obtaining coordination returns and lets the field close. A failed
acquisition never returns a guard. Together these are the concrete pinned paths
needed for the conditional argument; no generic process behavior is inferred.

[Ordinary coordinated-close control](darwin-coordinated-close.json) checks the
primitive separately. Run `uv run --locked python
../probes/TASK-028/check_darwin_coordinated_close.py` from `works/`. The one known
PID's bounded libproc FD inventory contains the writer. With the observer holding
coordination, the child's announced close attempt cannot finish, its SID FD still
matches inode/flag and its lock conflicts. Releasing coordination allows close;
the old FD returns EBADF while the child remains alive. Reusing that FD for a
different locked file changes the inode. The child exits zero. This control
does not establish packaged Codex behavior or general lock-owner attribution.

Requirement → observation → minimum proposed product change:

| Existing requirement | Existing native fact | Proposed Darwin-only delta |
| --- | --- | --- |
| Attribute the successor's exact SID writer during Core handoff | Verified pinned server before/after, exact loaded root and rollout; coordinator serializes SID acquire/close | While retaining coordination, read only that PID's bounded FD inventory and vnode metadata; require same device/inode and successful-lock flag under the pinned no-unlock/open-FD invariant |
| Preserve current OS-process and namespace identity | Existing PID/birth, endpoint and handoff checks | Recheck candidate lifetime and captured SID/coordinator inodes around the Darwin observation; refuse unreadable, oversized or changed metadata |
| Do not broaden ordinary availability or handoff authority | Sole expected-process caller is RegistrationAdapter.probe | Keep that call site, root/endpoint/predecessor/intent fences and Linux implementation; no loaded-root-only replacement or process census |

This is a proposal for the existing helper, not a new generic ownership API or
implemented/enabled behavior. Original review consultation 63e98d46 confirmed
the counterexample and identified the same remaining proof obligations; it did
not accept a positive writer implementation.

The fresh pinned UDS sources are also in the metadata inventory. In
daemon_directory.rs 14–17, Codex explicitly canonicalizes `/tmp` before joining
its per-UID directory. Existing owned._socket_directory already does this, so
that path needs no delta. Static Intel native SHA is already recorded in
verified-macos-artifacts.json; remaining platform/pin/fixture changes must be
reviewed as a coherent source scope before any manager-hosted actual run.
