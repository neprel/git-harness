# TASK-009 implementation decisions

Developer/1, 2026-11-27. Approved requirements: current FEATURE-002 R4 and
FEATURE-005 R4/R5/R7. This is an implementation plan, not a requirement change.
TASK-006 is preserved/incomplete at af366d2; accepted product was restored at
999d462 before this task. TASK-008 correction f817599 is independently accepted.

## Typed adapter boundary

Manager confirmed additive `Capabilities.identity_environment=()` metadata and
an exact-session `MissingHistory` read result fit the approved contract. Each
adapter owns verified native identity keys; common code strips only the declared
union from inherited environments and preserves other configuration/auth values.
Do not hardcode native variable names in shared modules. Built-ins stay unsupported
until their native tasks verify behavior. Missing history is not inferred from
empty events, unsupported capabilities or generic transport/FileNotFound errors.

## Shared history operations

Sync and run call the same typed operations in history.py. Native reads/writes
remain in adapters. Validate exact harness/session/cursor and canonical projection;
never deduplicate by text or choose direction by timestamps. Read authoritative
and relevant mapped current/target sessions, detect independent extensions before
materialization, retain original native sessions and portable records. An explicit
empty-canonical first-source transition uses accepted initialize_source=True.
No history means no invented events/materialization; missing saved resume context
cannot silently become a fresh launch. Reuse a verified current projection rather
than importing again. Current harness changes only through verified init.

Dry-run/print use a virtual writer over validated snapshots, sharing checkpoint,
rotation and publication validation without filesystem/native mutation or temporary
files/locks. Print plans omit environment values. Actual writes use the history
lease, durable data-before-index and import intent. A content-free optional known
candidate (exact created session ID and projection losses) can retain a verified
write result before readback. Recovery reads that candidate; it never repeats a
possibly completed native write. Unknown outcomes remain conflicts. Readback must
bind exact native identity/cursor to the requested canonical projection. When no
transformations are declared, compare ordered portable payload digests as extra
verification; lossy import requires an adapter-verified projection/prefix proof.
This is verification, not text-based identity/deduplication. Preserve unresolved
intent on uncertain write/readback. Warn before cross-provider transfer and report
omissions without content or a lossless restoration promise.

## Launch lifecycle

Use a separate per-target launch OS lease so init can use the target mutation
lock without deadlock. Recheck known/uncertain ownership before spawning a single
argument-array process with inherited terminal I/O in target cwd. Validate adapter
plan identity/cwd/argv/environment, and strip inherited declared identities before
planning. Saved sessions resume; a new target requires an explicit harness.
History-enabled switches perform the same final sync before planning actual launch.

Track fresh verified registration associated with the launched child/descendant
and requested harness/session. A missing-integration deadline warns once but does
not become an interactive process lifetime, kill the harness or relaunch it. Keep
launch attempts serialized while registration is absent and preserve the harness
exit status after launch, as manager clarified under FEATURE-001 R3. Read-only
planning never creates a descriptor/history/lease or starts a process.

The restored-descriptor handoff was coordinated with manager/1. A private durable
intent binds previous descriptor digest, selected harness/session, OS boot and live
launcher/direct child identities. Incoming runtime must be that child or its
verified descendant. This proof only gates a fresh old-session activity probe via
the old adapter from the existing generic registry under target mutation lock.
It cannot replace inactivity proof. Live/unknown/unsupported/error, stale intent,
PID reuse or changed descriptor still refuse publication. Direct cross-harness
init without the scoped handoff retains its prior conservative rejection.

## Verification

Use synthetic multi-session adapters for repeated exports/materializations,
losses/images/tools/compaction, deliberate empty source, missing/unsupported/native
failures, divergence, dry-run and interrupted known/unknown import recovery. Use
real owned Python children for interactive launch, init handshake, duplicate lease,
fast exit, missing integration/lifetime, cwd/environment stripping and exit status.
No real native client, provider inference or user transcript. Run product checks
from works/. Keep task/evidence separate from preserved watcher work; root LICENSE
and TASK-018 native release gates remain unchanged.
