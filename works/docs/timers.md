# Timer notifications

Start a timer inside a verified registered target, or pass `--target PATH`:

```sh
git-harness timer --every 5m --message "Check unfinished work"
git-harness timer --cron "30 9 * * 1-5" --timezone Europe/Berlin
git-harness timer --every 1h --name hourly --background
git-harness check --json
git-harness stop --timer hourly
```

Exactly one positive `--every` duration or five-field `--cron` expression is
required. Foreground is the default; Ctrl+C cleans up this worker. `-b` aliases
`--background`; it returns only after verified initialization and prints the
worker ID, optional name and actual PID. Transient display names may repeat; a
saved name identifies one typed definition. Stop preserves the
harness and history. Equivalent configurations share a lease: display name,
log path and foreground/background mode do not create another timer. Different
schedules/messages are independent. Cron fields and full timezone-rule bytes are
normalized, including aliases backed by identical rules.

Availability is checked during initialization. The first schedule is then based
on that startup instant: first interval or next cron match, never an immediate
startup event. Intervals use monotonic elapsed time; wall-clock adjustments do
not move their phase. Their UTC scheduled timestamps are the startup UTC anchor
plus the elapsed interval index. Positive intervals outside the runtime clock or
datetime range fail clearly. Submicrosecond ticks coalesce to distinct represented
UTC timestamps; they never repeat a rounded instant. Interval timezone options
have no effect.

Cron uses timezone-aware croniter. Omitted `--timezone` loads full system rules
from standard `TZ` (IANA name or TZif file) or `/etc/localtime`, including future
DST transitions. It never substitutes the current fixed offset/abbreviation.
Invalid/unavailable rules fail; use an available explicit IANA zone. This does not
change user timezone settings or install timezone data. Equivalent rules use a
full TZif hash, rather than equal current offsets. Random `R` fields are rejected.

The locked croniter 7.0.0 behavior is tested: Berlin's missing 02:30 on
2026-03-29 fires at the gap end 03:00 CEST (01:00 UTC); the following day returns
to 02:30. Berlin's repeated 02:30 on 2026-10-25 produces both 00:30 and 01:30 UTC.
New York's repeated 01:30 likewise has two distinct UTC instants. UTC comparisons
prevent duplicate delivery of one scheduled instant during a fold or backward
wall-clock adjustment. Local rule files are snapshotted at startup; restarting
uses the current rules. Croniter's upstream release notes and isolated dependency
version probes are recorded in the task evidence.

One pending tick retains the latest due scheduled instant. A late poll/suspension
or a long busy period coalesces elapsed ticks without replaying a backlog. Each
notification is one UTF-8 JSON object:

```json
{"event":"timer.tick","timestamp":"2026-11-27T06:00:00Z","message":"Check unfinished work"}
```

The timestamp is scheduled time, not delayed admission time. `message` is absent
when omitted. There is no timer.idle event. Periodic checks default to 30s, plus
an immediate recheck before admission. Busy/waiting sessions defer unless the
adapter proves queue safety. Unknown availability defers and is not confirmed
offline. Continuous confirmed unavailability stops after 10m by default;
`--unavailable-timeout 0` stops immediately, `never` waits indefinitely. The
per-operation timeout defaults to 15s. Registration removal/owner changes stop
the timer. Uncertain admission exits without automatic resend.

Routine output includes pending counts, sends and errors; `--quiet` suppresses
routine success but not failures. Verbose adds safe diagnostics without printing
message payloads. There is
no persistent default log. `--log-file PATH` appends existing content in either
mode; detached output uses that same file without duplicate tee writes. See
[worker records and stop](workers.md) for ownership and bounded shutdown.
Accepted sends say `Message sent.`; uncertainty says
`Message status unknown.`
Failures remain visible on stderr with quiet.

Timer verification uses real disposable workers and synthetic adapters on private
fixtures. Native compatibility has separate
[configured-mode evidence](../README.md#five-harnesses-explicit-boundaries); these
scheduler tests do not establish it or Windows integration. No model is called
by the scheduler. See the [CLI reference](cli.md#timer) for parameters/errors.

## Save a schedule

```sh
git-harness timer --target agents/developer/1 --every 1h \
  --name hourly --message 'Check unfinished tasks' --save --background
git-harness stop --target agents/developer/1 --timer hourly
git-harness timer --target agents/developer/1 --remove hourly
```

Save persists typed options and starts now, in the selected foreground/background
mode. Explicit timezone is saved; omitted timezone remains automatic. Stop keeps
the definition. Remove needs no cron/interval and stops its verified saved worker
before deleting configuration; unknown identity or failed stop keeps it. A later
managed run restores missing triggers once after registration, with a new interval
clock or next future cron instant. It does not restart a manually stopped timer
during that run or backfill offline ticks. See the
[saved-definition reference](cli.md#saved-watcher-and-timer-definitions).

Successful worker creation reports initialized with its actual name/ID; an existing
equivalent worker reports already running. These results do not claim a delivered
message or model completion. Counts, requested event paths and explicit log
instructions remain useful; quiet suppresses routine successes, not failures.
