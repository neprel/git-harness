# CHANGE-005: Manual cleanup of orphan watcher and timer processes

Status: completed; owner confirmed the --gc interface, TASK-024 accepted at2594f22, current specifications synchronized.
Task: TASK-024. Date: 2026-11-28. Manager: manager/1.

## Owner requirement

Owner states manual stop is our garbage collector: it must find old watcher and
timer processes belonging to inactive/restarted sessions across the system and
clean them. A removed/changed registration must not make them unreachable.
This is a one-shot local CLI operation, not a daemon or central registry.

## Interface and behavior

Owner explicitly agreed to audit point1: preserve targeted stop and use
`stop --gc` for system-wide cleanup. This resolves the earlier manager interface
assumption; the source-review history below remains unchanged.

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

## Independent source review, reviewer/1, 2026-11-28

Reviewed exact contract/task revision `db6e085` against FEATURE-001/002/004,
accepted TASK-023 and existing stop/worker/parser source. Verdict: coherent and
feasible for scoped implementation; no blocking contract finding. `stop --gc`
keeps normal targeted stop and automatic callback behavior compatible. The
owner-requested behavior authorizes implementation; syntax remains the stated
manager assumption until owner steering. This is source-only review, not task
acceptance or proof of completed process discovery/cleanup.

Implementation must distinguish omitted --target from explicit --target .; the
current parser assigns . to both. GC target recovery must also work without a
valid registration, unlike ordinary resolve_target/stop_workers. These are
implementation obligations already in this contract, not additional scope.
Current worker preservation uses saved exact owner/process identity; native
availability is not a prerequisite for manual cleanup. Unknown classification
is reported/skipped. Existing PID/birth/command/proof and bounded stop utilities
provide reusable verification; no new protocol or native experiment is needed.
Independent implementation review will verify the requested local regressions
and actual disposable-worker smoke test. LICENSE and product code untouched.

## Completion and archival

Owner confirmed interface point1 with “1. согласен”. Implementation `f8d9be8`,
evidence `f8863d9`, independently accepted TASK-024 at `2594f22`:1436 macOS/Linux
checks, actual uv/worker cleanup and distribution checks pass. Manager synced
FEATURE-001/002/004 and archived this change. Earlier assumptions/findings and
approval history remain preserved. No watcher log policy was inferred from that
approval; it was separately confirmed by the owner afterwards.
