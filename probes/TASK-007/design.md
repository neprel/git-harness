# TASK-007 plan and provenance

Developer/1. Dependencies TASK-004/TASK-005 accepted. TASK-010 submitted a020ccd
with exact product 6359bb5; original reviewer checks it independently. No timer
acceptance claimed. Preserve root LICENSE. No native or inference calls.

Use croniter from the existing locked dependency (7.0.0), timezone-aware local or
explicit ZoneInfo, scheduled UTC instants and monotonic intervals. Keep a single
pending tick, coalesce missed ticks without iterating a backlog, and never resend
uncertain admission. Recheck availability on the configured monotonic interval
and immediately before send; exit on owner change. No idle event. Background and
foreground reuse accepted TASK-005 worker proof/publication/stop primitives.

Neutral WorkerSession and optional cwd/bootstrap/quiet/log handling are adapted
from the unaccepted TASK-006 draft af366d2, not treated as accepted. These portions
will receive new timer unit/integration verification. No watcher implementation,
watchdog version change, or own-log policy is restored. TASK-006 remains pending.

Croniter upstream documents timezone-aware starts:
https://github.com/pallets-eco/croniter#about-dst
Actual local 7.0.0 probes show Berlin 02:30 spring-gap -> 03:00 (+02:00), and fall
02:30 twice with distinct UTC instants; New York 01:30 behaves similarly at fall.
Preserve this native dependency behavior, compare UTC instants, and test it.
Probe data and final verification will be linked here. No new dependency.
