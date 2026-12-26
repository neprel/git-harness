# Filesystem notifications

See the [CLI reference](cli.md#watcher) for parameters, defaults and error actions.

Start from the directory that supplies the include/ignore paths. The registered
recipient can be elsewhere; notification paths use its launch directory:

```sh
git-harness watcher --target agents/manager/1 --path "tasks/**/*.md" --path "specs/**" --ignore "tasks/private/**" --message "Inspect changes"
git-harness watcher --path "tasks/**/*.md" --name task-monitor --background --log-file watcher.log
git-harness stop --watcher task-monitor
```

At least one repeatable `--path` is required. Paths/globs are relative to the
startup working directory unless absolute. Hidden files and directories match;
`*` stays within one component and `**` spans directories, including zero levels.
Literal directory paths include their descendants. `--ignore` is repeatable.
Created, modified, deleted and moved events are enabled by default; `--events`
selects a comma-separated subset. A known move matches when either endpoint is
included and not excluded, and reports both paths. Without known continuity,
create/delete events describe the available endpoint. Startup enumeration is not
reported as new changes.

A batch waits 10 seconds after its last matching event, with a 60-second maximum
from its first event. Override these with positive `--debounce` and `--max-wait`
durations. Identical changes are deduplicated while distinct changes keep their
order. The limit is 50 distinct changes; overflow replaces the list with
`rescan: true` and the watched patterns. Native event loss and watch-root
replacement/recreation also request reconciliation and a rescan. Paths are
normalized relative to the recipient's resolved launch directory, including `..`
for paths outside it. Only use an absolute path when a relative representation
is unavailable. The `.harness` directory is not the output base. Includes and
ignores still resolve from the command's startup directory.

Each notification is one UTF-8 JSON object, without reading file contents:

```json
{"event":"fs.changed","changes":[{"type":"modified","path":"../../../tasks/T.md"}],"message":"Inspect changes"}
```

This example is for `agents/manager/1` receiving a project-root task change.
`message` is omitted without `--message`. Overflow uses
`{"event":"fs.changed","rescan":true,"paths":["../../../tasks/**/*.md"]}`.

Foreground is the default; Ctrl+C stops and cleans up this watcher. `-b` aliases
`--background`, which returns only after successful initialization and prints the
worker ID and optional name; `--verbose` also shows the actual PID. Equivalent
configurations reuse an
existing worker; display name, log path and foreground/background mode do not
create another trigger. Different paths or schedules can run independently.

There is no default persistent log. `--log-file` appends terminal output and
errors, preserving existing contents. Only this watcher's own log is automatically
excluded; the same open file remains excluded after a move. Other logs follow
the ordinary path/ignore rules. One startup notice on stderr reports the exclusion,
including with `--quiet`; detached startup also records it once in the selected
log. Normal output shows changes, batch counts and send outcomes. Verbose adds
safe result diagnostics and process details without printing notification message
payloads. Event paths and diagnostics may still be sensitive.
Accepted sends say `Message sent.`; uncertainty says
`Message status unknown.`
Failures remain visible on stderr with quiet.

The shared worker service checks availability during initialization, every
30 seconds by default (`--check-interval`), and immediately before delivery. Only
one bounded pending batch is retained. Busy/waiting sessions defer delivery unless
the adapter proves a safe queue. The batch resumes after reconnection to the same
owner. Ten minutes of continuously confirmed unavailability ends the worker;
`--unavailable-timeout 0` ends immediately, and `never` disables that deadline.
Unknown availability is not confirmed offline. Registration removal or owner
change ends the worker. Uncertain admission exits without resending that payload.
Stop preserves the harness and history; see [worker ownership and cleanup](workers.md).

Filesystem behavior is verified with isolated watchdog processes on macOS and
Linux, using a synthetic recording adapter. This does not establish compatibility
for an unverified native harness or Windows filesystem backend.

## Quiet-period notifications

Use `--inactive-for 30m` to select inactivity-only mode, for example:

```sh
git-harness watcher --target agents/supervisor/1 --path 'tasks/**' --ignore 'tasks/private/**' --inactive-for 30m --message 'status?'
```

After a full interval without matching activity, one notification is sent:

```json
{"event":"fs.inactive","timestamp":"2026-12-22T12:30:00Z","quiet_for":1800,"paths":["../../../tasks/**"],"message":"status?"}
```

The monotonic quiet clock starts after initialization. The UTC timestamp names
the scheduled quiet boundary; it is not the later delivery time. Matching
activity rearms the clock and drops a stale reminder that was definitely not
admitted. Ignored events, unselected event types and the own log do not rearm it.
No `fs.changed` messages are sent in this mode. Debounce/max-wait do not alter the
quiet deadline. Busy/unavailable delivery retains one pending reminder; uncertain
admission is never retried. Another reminder requires new matching activity.
Event loss or root recreation establishes a fresh interval. Restarted workers do
not backfill offline time. These notifications do not interpret tasks or infer
whether an agent is working.

## Save, stop and restore

After the target is registered, save and start a named definition from the project root:

```sh
git-harness watcher --target agents/reviewer/1 --path 'src/**/*.py' \
  --name source-review --message 'Review changes' --save --background
git-harness stop --target agents/reviewer/1 --watcher source-review
git-harness watcher --target agents/reviewer/1 --remove source-review
```

Included, ignored and log paths are saved relative to the registered agent's
launch directory after resolving the original shell selection. Ordinary stop
keeps that typed definition; remove needs no paths and stops only its verified
associated execution before deletion. Unknown identity or failed stop keeps it.
A new managed run restores missing definitions once after fresh registration;
stop during the run does not cause an automatic restart. Plain watchers remain
transient. See the [saved lifecycle](cli.md#saved-watcher-and-timer-definitions).

Successful worker creation reports initialized with its actual name/ID; an existing
equivalent worker reports already running. These results do not claim a delivered
message or model completion. Counts, requested event paths and explicit log
instructions remain useful; quiet suppresses routine successes, not failures.
