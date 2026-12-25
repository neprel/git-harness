# Watcher, timer and process records

## R1 - Watcher

Watch repeatable path/glob patterns from launch directory, including hidden directories. Apply ignore globs. Watchdog provides native events. Support created, modified, deleted, moved (files and directories that match); for moves include old and new paths when known. Match a move if either endpoint matches inclusion and is not excluded. If continuity is unknown report create/delete instead. Do not send initial enumeration as new events. Debounce 10s after last event; max-wait 60s from first event. Deduplicate identical changes. Keep order of distinct changes. Bound batch to 50 distinct changes; overflow sends rescan=true and watched patterns instead of an unbounded list. Do not interpret task semantics. Resolve inclusion/ignore arguments from the watcher command working directory as before. Emit normalized event paths relative to the target agent's resolved launch directory, using .. components for watched files outside that directory and absolute paths only when a relative representation is unavailable. Apply the same output base to path, moved from/to, rescan paths and inactivity patterns; never make .harness/ itself the base. Reconcile after watcher overflow or root recreation.

```json
{"event":"fs.changed","changes":[{"type":"moved","from":"tasks/work/a/T.md","to":"tasks/review/b/T.md"},{"type":"modified","path":"specs/SPEC.md"}],"message":"Inspect changes"}
```

Other change objects have type and path. Optional message omitted if absent. Overflow example: {"event":"fs.changed","rescan":true,"paths":["tasks/**/*.md"]}. Preserve UTF-8. Send one JSON object per notification.

When --log-file is set, automatically exclude only this watcher's own log file from its watched events, including when it matches an inclusion pattern. Report that exclusion once at startup. Other log files follow the ordinary inclusion/ignore rules. Without --log-file there is no automatic log exclusion.

## R2 - Timer

Exactly one of --cron (five fields) and --every. Use croniter and timezone-aware local or explicit IANA timezone; reject invalid zones. Interval uses monotonic elapsed time. First tick occurs after interval or next cron match, not immediately. Do not replay missed ticks. Document and test DST behavior; avoid duplicate delivery of the same scheduled instant. No timer.idle event.

```json
{"event":"timer.tick","timestamp":"2026-11-27T06:00:00Z","message":"Check unfinished work"}
```

Timestamp is the scheduled instant in UTC; optional message omitted if absent.

## R3 - Worker lifecycle

Foreground is default; show changes, batch counts, sends and errors in terminal; --verbose can show message payloads (warn about sensitive output). Ctrl+C stops worker. --background detaches worker, returns only after successful initialization, prints "Timer initialized." or "Watcher initialized." with the useful supplied name; record ID/PID belong to verbose/JSON detail; no default persistent log. --log-file appends in either mode. Use bounded checks and shutdown. One pending batch per watcher and one pending tick per timer. Defer while busy/waiting if safe queue cannot be proved. Do not flood native queues. Check every 30s and before send; timeout after 10m of continuous confirmed unavailability, 0 immediately, never indefinitely. Unknown is not confirmed offline. Resume pending delivery only for the same actual native selection; matching logical agent_id alone is insufficient. If the registration is removed or another native selection takes over, stop the old worker without delivering to the new recipient. No saved generation/activation ledger is required. On uncertain acceptance do not automatically resend same payload. Release resources on normal shutdown. Use no central daemon. Prevent duplicate equivalent triggers with an OS lock based on canonical target, actual native selection and normalized execution configuration (exclude name/log/background). Allow different schedules or paths. Use a per-target lock for publication/stop races.

## R4 - PID records

Store under watchers/ or timers/ beside the configured registration file. Filename is full UUID4 hex + .pid, not name or PID. Names optional, duplicate names allowed. Use unique exclusive publication and private permissions. PID is actual worker, not uvx launcher. Record:

```json
{"name":"task-monitor","pid":18452,"agent_id":"curious-fox-a82f","created_at":1795708800.123,"cwd":"/workspace","command":["git-harness","watcher","--target","agents/supervisor/1","--path","tasks/**/*.md","--background"]}
```

Omit name if absent. created_at is psutil process creation time, not record creation time. Store public invocation argument array (not shell string); do not invent unavailable launcher arguments. Keep records out of Git. Do not execute recorded command automatically. Verify PID plus creation time and worker identity before termination; stale/reused PID is never signaled. Gracefully terminate with bounded wait. Remove record only after confirmed worker exit or stale identity; preserve on uncertain inspection. Check lists IDs, names, PID, running/stale/unknown; verbose/JSON includes metadata. Stop supports exact UUID or unambiguous prefix, or exact name (all matches); document precedence and reject ambiguous identifier/name collisions.

Worker records describe actual running resources, not a duplicated session-ownership ledger. Keep only the native recipient association and process/record identity needed to identify the worker and avoid duplicate equivalent execution. Do not persist private owner generations/epochs, launch/activation/exit receipts or copied proof digests. Idempotent starts for the same native selection reuse an equivalent actual worker; a new selection restores its definitions once. Old callbacks/cleanup use their exact captured UUID/process handles and cannot adopt current records by logical agent_id/SID equality. Preserve safe legacy worker inspection; stale or unknown records do not block ordinary client launch and are never executed as commands.

Manual collection of old worker processes, including removed/restarted registrations, follows FEATURE-002 R5 (`stop --gc`).

## R5 - Generic inactivity notification

`watcher --inactive-for DURATION` selects inactivity-only mode; omitted means existing fs.changed mode. The positive duration measures monotonic quiet time after worker initialization or the most recent matching filesystem change. Use the same include/ignore/event filters and own-log exclusion. Ignored/unselected events do not reset it. Initial enumeration is not activity. This feature has no task/workflow semantics.

After one full quiet interval send ONE `fs.inactive` JSON notification containing timestamp (UTC scheduled quiet boundary), quiet_for (seconds), paths (watched patterns in recipient-relative form), and optional message. Example: `{"event":"fs.inactive","timestamp":"2026-12-22T12:30:00Z","quiet_for":1800,"paths":["../../../tasks/**/*.md"],"message":"status?"}`. Do not additionally send fs.changed notifications in this mode. Debounce/max-wait do not create an inactivity deadline or repeated reminders.

A matching change rearms the quiet clock and drops a definitely unadmitted stale inactivity notification. Without another change, no further notification is generated during that quiet period. Retain one pending notification while safe delivery is deferred; possible/uncertain admission is never automatically retried. Reuse normal ownership/unavailability/stop semantics. Lost events or root recreation require reconciliation and a fresh observation baseline rather than falsely claiming continuous inactivity. Restored workers begin a fresh interval, with no offline backfill.

## R6 - Save and remove named trigger definitions

A definition is typed configuration under `agent.json`'s optional `triggers` object, with `watchers` and `timers` maps keyed by nonempty --name. Names identify saved definitions within a kind; runtime record UUIDs remain separate. Definitions contain validated execution options, not shell command strings or runtime authority. Foreground/background is not persisted: it controls the --save invocation only; restoration is detached.

`--save` requires a valid current registered native selection and validates before mutation; it writes the definition atomically under the target lock and starts immediately with the chosen foreground/background behavior. The same name and equivalent normalized configuration is idempotent and starts only a missing worker. A different configuration under an existing saved name conflicts rather than replacing a running definition silently; remove then save explicitly. Reject equivalent saved definitions under different names to avoid multiple aliases owning one worker. Existing transient duplicate/name behavior is unchanged.

Store include/ignore/log paths relative to target.launch_directory after resolving the original command cwd, preserving what the user selected when restoring from another shell/checkout. Keep explicit timezone; an omitted timezone remains automatic at next startup. Do not save active native associations, SIDs, PIDs, process birth/boot, private epochs, raw argv or environment/profile credentials.

On a start failure after configuration publication retain the valid definition and report saved-but-not-started with the original named failure; never report a started worker without its normal initialization proof. Missing/unverified live recipient before save refuses without a definition write.

`--remove NAME` stops only the matching verified owned runtime, then deletes its definition after confirmed stop or positively absent worker. Unknown identity, reused PID or stop failure preserves the definition/record and reports the failure; never signal unrelated processes. Removing an absent definition is an idempotent no-op and does not stop unrelated transient workers. Serialize save/remove/reconcile and preserve current registration/configuration on conflicting updates.

Ordinary `stop` and foreground Ctrl+C stop worker execution while retaining definitions. They do not cause immediate automatic restart during the same run. Existing runtime record directories/formats and target-scoped GC remain the process-management mechanism; no new daemon, central registry or replay of stored command arrays. FEATURE-006 R7 defines later restoration.
