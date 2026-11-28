# CHANGE-005: Manual cleanup of orphan watcher and timer processes

Status: owner-requested behavior; implementation and independent acceptance pending.
Task: TASK-024. Date: 2026-11-28. Manager: manager/1.

## Owner requirement

Owner states manual stop is our garbage collector: it must find old watcher and
timer processes belonging to inactive/restarted sessions across the system and
clean them. A removed/changed registration must not make them unreachable.
This is a one-shot local CLI operation, not a daemon or central registry.

## Interface and behavior

Manager selects `stop --gc` as the compatible entry point; targeted stop keeps
its existing behavior. Owner's interface preference was requested separately;
this choice is an explicit implementation assumption, not inferred consent.
If the owner selects plain stop instead, adjust the interface without redesigning
the process cleanup. Add --gc to FEATURE-001's stop options after acceptance.

Enumerate current-user processes and recognize actual Git Harness watcher/timer
workers from their command/working directory and existing worker records/proof.
Reuse existing process utilities; do not scan unrelated histories/credentials or
recursively crawl the filesystem. Gather targets from recognized live workers;
clean dead/stale records at those targets and an explicitly selected target.
No claim of discovering every abandoned file anywhere on disk.

Collect workers whose saved owner is no longer current, whose exact owner
process ended/restarted, or whose registration was removed. Preserve current
session workers. Unknown classification is reported and skipped, not guessed.
Before signaling, recheck actual worker PID, creation time and worker command;
never signal a reused PID, native harness or unrelated process. Graceful stop
has a finite shared budget. Remove worker records only after exit or confirmed
stale identity; preserve uncertain/failing records and report incomplete cleanup.

Manual cleanup does not require an available native socket or current activation
attestation. It cannot infer native revocation from cleanup, bypass registration
rules, change native IDs or delete history. Keep callback cleanup's exact-owner
restriction separate. Do not add authentication services or extra dependencies.

--gc rejects hook mode and watcher/timer/name/owner selectors in the first scope;
use targeted stop for selected stopping. Without explicit --target, scan all
recognized current-user workers; explicit --target restricts cleanup to that
canonical target. Preserve help, quiet/verbose and existing exit-code conventions.
Print concise cleaned/skipped/failed counts and useful worker IDs, not full
commands/transcripts. Test normal local behavior on macOS and Linux.

## Lifecycle

Independent reviewer verifies this small contract and TASK-024 implementation.
Owner's requested cleanup behavior already authorizes the work; no extra owner
confirmation is required for routine implementation. Preserve prior changes and
TASK-023 acceptance. Update current specs and archive this substantial CLI scope
extension after independent task acceptance. No native support claim follows.
