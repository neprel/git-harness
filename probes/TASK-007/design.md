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

## Existing dependency floor investigation

The declared croniter>=6 currently permits6.0.0, although uv.lock already selects
7.0.0. Isolated version-specific probes show6.0.0 returns Berlin03:30 for a
02:30 schedule after fall-back and introduces an extra wrong-hour next-day match
after spring-forward. New York similarly drifts to02:30 after fall-back for01:30.
These are nonmatching wall-clock schedules, not only a choice about missing/folded
minutes. Version7.0.0 produces correct normal-day times and distinct fold UTC
instants. See croniter-6.json, croniter-7.json and reproducible croniter-probe.py.
Request manager approval to raise the existing dependency floor to>=7.0.0; no
additional dependency or lock version change. Do not change floor before reply.

## Implementation verification boundary

TASK-010 independently accepted at f47fc50. Timer product cab240a implements
scheduling, full TZif identity, bounded common WorkerSession/lifecycle and real
synthetic worker checks. Initial macOS873 portable tests pass, actual branch88.26%,
no skips/one native deselection. Lint/format/requirements pass. The existing croniter
floor>=7.0.0 was manager-approved; all16 resolved package metadata/versions/hashes
remain identical (dependency-floor.json). Exact-commit supported macOS Python
3.11/3.12/3.13, actual Docker Linux and distribution checks are now pending.
No submission/acceptance/native/inference claim. Native TASK-011 starts only after
TASK-007 final verification/submission. Root LICENSE preserved.
