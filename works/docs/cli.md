# CLI reference

This reference describes the current checkout. Saved definitions and general MCP
tools require a build that includes them; published 1.0.6 predates those features.
See [installation](../README.md#install-and-run) and the matching tagged docs for
a published version.


Git Harness manages local, configured interactive sessions. Install with
`uv tool install git-harness`. Use `git-harness`, `git harness`,
`uvx git-harness`, or `python -m git_harness` in an installed environment.
The CLI itself makes no model calls; a receiving native client can use inference.
See [setup](configuration.md) and [verified versions and modes](../README.md#five-harnesses-explicit-boundaries).

## Syntax and shared options

```sh
git-harness --version
git-harness --help
git-harness watcher --help
```

Invoking without COMMAND prints root help and exits 0. Root accepts only `--help`/`-h` and
`--version` (prints the installed package version). Put command options **after COMMAND**.
Long option abbreviations are rejected. `H` below is one of `codex`, `claude`,
`opencode`, `pi`, `antigravity`; IDs/names/path arguments are nonempty strings
without NUL. Flags default to false, optional values to absent unless stated.
Only the explicitly repeatable options below accumulate values.

| Option | Commands | Meaning/default |
|---|---|---|
| `--help`, `-h` | All | Print command help, exit 0 |
| `--verbose`, `-v` | All | Extra worker/check diagnostics; mutually exclusive with quiet |
| `--quiet`, `-q` | All | Suppress supported routine output; actual errors remain |
| `--target PATH` | All except config, prime | Registration directory/file, default `.`; GC exception below |
| `--timeout DURATION` | All except config, prime | Bounded operation/transport budget, default `15s`; stop `5s`. Does not limit interactive/worker lifetime |

Durations are finite positive numbers followed by `ms`, `s`, `m`, or `h`:
`250ms`, `.5s`, `5m`, `1h`. Bare numbers, negatives and zero are invalid except
for `--unavailable-timeout`. Verbosity has no universal extra effect: check and
workers consume verbose; GC also uses it. Prime Markdown, JSON and run previews
still print with quiet. Quiet does not silence inherited native TUI output.

## Paths, registration and environment

Paths resolve from the CLI's launch working directory, without ancestor search.
Let DIR/FILE be the configured names. Select the first existing regular file:
PATH itself, PATH/FILE, PATH/DIR/FILE. A selected malformed file fails; it does
not fall back. With no file, complete PATH/DIR/FILE; if PATH ends in DIR, append
only FILE. An explicit configured filename or `.json` path remains a file even
when missing. Completion alone creates nothing. Most commands require an existing
valid registration; init/run permit creation in the locations described below.

For **new** discovery/launch, directory lookup of PROJECT/DIR/FILE uses PROJECT
as native cwd. Direct file targeting uses the file's parent, even inside DIR.
Existing runtime operations retain their validated captured launch context across
canonical file/symlink aliases. Ambiguous layouts or missing context fail safely;
preserve saved state when resolving the cause. Watcher patterns and log paths use the command's startup cwd; notification paths
use the recipient launch directory, and saved paths retain that recipient-relative meaning. See [registration](registration.md).

| Public environment variable | Default | Values/purpose |
|---|---|---|
| `GIT_HARNESS_DIR` | `.harness` | One nonempty path component, excluding `.`, `..`, separators and NUL; registration directory and config ignores |
| `GIT_HARNESS_FILE` | `agent.json` | Same component rules; registration filename, including a name without `.json` |
| `GIT_HARNESS_HISTORY_MAX_SIZE` | `256K` = 262144 bytes | Positive integer bytes or uppercase `K`/`M` binary suffix; history segment rotation |

These are snapshotted at process startup; invalid/empty values cause
`invalid_environment`/2. Explicit file targets bypass naming conventions.
Native identity/profile environment is adapter input, not another set of public
package settings. Running workers keep their startup environment.

### Local operational state

Neither `.FILENAME.runtime/` nor `history/.index.json.runtime/` is generated.
Existing descriptor fields retain required data-only source/import identity.
Actual worker PID records and adjacent short kernel locks track resources;
there is no duplicate Native owner, activation generation or read progress.
Valid old saves/imports recover before guarded retirement; unknown legacy bytes
are preserved, never repaired into action authority. Current Native discovery supplies actions.
Config, check and print/dry-run do not enroll or poll agents in the background.
Do not edit or delete history/import files to bypass a conflict.
See [registration](registration.md) and [history](history.md).

## Results and safe decisions

Normal results are short and common; actual failures go to stderr even with
`--quiet`. Quiet suppresses routine success. `--verbose` retains safe error codes,
reasons, selected target and transport details without message payloads. Default
output omits routine client/native IDs, protocol details and descriptor paths;
required setup and manual recovery actions remain visible. Nonfatal warnings
remain in existing structured fields and available diagnostic logging, without
ordinary warning lines or creating a log for read-only commands. `--json` exists
only on check/sync, prints one metadata object even with quiet, and contains no
transcript. Errors can instead produce no JSON and a `code: explanation` on stderr;
parser errors print usage there. Inspect the exit status as well as the output.

| Exit | Meaning/action |
|---|---|
| 0 | Success, no change needed, or equivalent trigger already running. Completed Native submission is not policy/inference/task completion |
| 1 | Other failure, including OS/I/O or worker stop failure; inspect the diagnostic and preserved state |
| 2 | Invalid arguments/configuration/registration/history; correct the reported input |
| 3 | Confirmed unavailable, or delivery deferred; inspect check/native state before a later attempt |
| 4 | Unsupported capability/mode; use a verified configured adapter/mode |
| 5 | Unknown availability, timeout or uncertain outcome; investigate, **do not blindly resend/relaunch/import** |
| 6 | Conflict, such as changed owner, ambiguous selector or divergent history; resolve that cause first |

After actual launch, run returns the native child's exit status (signal exit
maps to 128 + signal), so that status is not necessarily a CLI error above.
`available: null` means unknown, not offline. A saved session ID, PID, transcript
or pane alone does not prove availability. Check is an observation, not a promise
that the next send will succeed. For OpenCode, `check` can report verified
backend activity after the foreground TUI has ended. This does not prove a
current TUI or permit delivery; unknown backend state stays unknown. Normal
managed view exit can settle only its captured SID through the existing owning
Native API; a later selection cannot retarget that action. See
[OpenCode history boundaries](history.md).

## config

Install local lifecycle integration; grant normal native project/hook/plugin
trust yourself. This command does not grant trust or launch an agent.

| Option | Meaning/default |
|---|---|
| `--config-dir PATH` | Native integration root, default `.`; legacy instruction cleanup and .gitignore use the command cwd |
| `--harness H` | Repeatable selection, deduplicated in order; omitted selects all adapters with configuration support |
| `--dry-run` | Show planned create/update/unchanged paths/actions without writes |

```sh
git-harness config --harness codex --harness claude --dry-run
git-harness config --harness codex
```

Stdout lists actions/paths and concise required native trust/nested setup steps
unless quiet. Stderr stays empty on success; ordinary warnings remain suppressed.
Dry-run reports the same required setup without writes. Config preserves unrelated user settings and
managed blocks; an identical repeat is a byte/mtime no-op. Callbacks use direct
module commands without version/origin/digest binding. Same-location upgrades keep
supported callback contracts; a moved executable needs config for its new location.
Managed direct callbacks use the exact `-I -B -m` signature with
`git_harness.harnesses.codex.registration`, `git_harness.harnesses.claude.hooks`,
`git_harness.harnesses.antigravity.registration`. Antigravity uses `--delegate <original>` for status selection. Configuration also
recognizes the old `--completed-turn` signature to remove only its obsolete bulk
checkpoint hook. These signatures preserve unrelated commands and the original
Antigravity status delegate during same-location upgrades.
The interpreter path must be absolute and use a Python or PyPy basename, optionally
with a numeric version and `.exe` suffix (`pythonw` is also recognized). A missing
old path can still match this form. Arbitrarily renamed interpreter commands are
outside this ownership signature; configuration does not execute or inspect them.
For the transition from old inline hooks, the owner manually removes old generated
integrations and reruns config; no automatic migration is performed.
Configuration is atomic per file,
not across all files; a later failure can leave earlier changes installed.
Invalid JSON/markers/path layouts cause exit 2; user-owned resource/plan conflicts
cause refusal (6); invocation or I/O failure must be fixed before rerunning.
Use the diagnostic to repair the specific file rather than replacing user config.
See [adapter setup and nested discovery](configuration.md).

## prime

```sh
git-harness prime
```

No additional options. Prints concise Markdown examples for operational commands and the MCP entry,
including with quiet. No file changes or native invocation. Invalid options or
environment return 2; correct them and rerun.

## init

Register a native session without launching it. Configured integrations supply
verified process/session identity. Manual `--harness H --session ID` also supports
a descriptor-only registration without inventing a PID or native authority:

```sh
git-harness init --harness codex --session THREAD_ID --no-tmux
```

A SID-only success changes addressing and does not imply availability. `check`
can remain unknown; configured Native discovery verifies the actual current
recipient before delivery. Saved IDs cannot authorize callbacks or cleanup.

| Option | Meaning/default |
|---|---|
| `--harness H` | Verified current harness when omitted |
| `--session ID` | Verified current native session ID when omitted |
| `--tmux-pane ID` | Verified current pane when omitted |
| `--tmux-socket PATH` | Verified current server socket when omitted; an explicit socket requires explicit pane |
| `--no-tmux` | Disable tmux discovery and discard supplied/discovered tmux endpoints |
| `--claude-socket PATH` | Explicit verified Claude endpoint; otherwise adapter discovery or absent |
| `--opencode-url URL` | Explicit verified OpenCode endpoint; otherwise adapter discovery or absent |
| `--pi-socket PATH` | Explicit verified Pi endpoint; otherwise adapter discovery or absent |

URL syntax is HTTP(S), with hostname and valid port, without credentials/fragment.
Endpoint flags are init-only adapter inputs, not transport overrides or arbitrary
attachment support. Explicit other-session identity never borrows caller environment
endpoints. In particular, manual OpenCode SID/URL cannot reconstruct a live frontend association.
Ordinary Pi caller-supplied endpoints are not verified attachments.

```sh
git-harness init
git-harness check --json
```

Creation requires an existing target directory or a new explicit `.json` file
with an existing parent. Init atomically updates the descriptor, retains previous
harness IDs/history, and prints `Agent registered: AGENT_ID.` unless quiet;
verbose also shows the target. The logical ID survives runtime/harness changes.
Manual SID-only selection creates no process or callback receipt. Registration
success does not establish later reachability. Missing/ambiguous Native discovery
or unsupported attachment remains unsupported or uncertain. A concurrent changed
selection conflicts instead of being overwritten. Inspect `check` and select the
intended supported Native context; do not reset old runtime files. Bad target or
descriptor data returns 2.

## check

```sh
git-harness check --target agents/developer/1 --json
```

`--json` selects the unchanged machine report. Human output shows the agent label,
observed status and worker names/selectors/counts, with readiness or manual recovery
guidance where needed. Verbose adds the selected target, client/session, bounded
current diagnosis and worker PID; it does not print saved message payloads. Read-only: creates no
registration, lock, history or service, performs no recovery and calls no model.

JSON fields: `target` (absolute registration file), `agent_id`, `harness`,
`session_id`, `available` (true/false/null), `status` (`idle`, `busy`, `waiting`,
`offline`, `unknown`), `reason` (bounded adapter diagnosis or null), `transports` (name/available observations), `watchers`,
`timers` (IDs, optional names, PID, running/stale/unknown and metadata), `history`.
History `status` is disabled/enabled/import_pending/recovery_required/conflict;
validated stores include `revision`, `events`, `segments` counts.
Worker/history status is separate from native availability and does not change
its exit code: 0/3/5 for true/false/null. Tmux availability may remain null.

Missing/malformed registration returns 2: configure/start/register the intended
session. `uncertain_snapshot`/5 can mean no coherent descriptor was captured;
inspect concurrent lifecycle changes. A null report means ownership/native
evidence could not establish availability; inspect the native TUI/integration.

## message

| Argument/option | Meaning/default |
|---|---|
| `MESSAGE` | One optional positional argument; otherwise read all stdin |
| `--from PATH` | Optional valid registered sender; default no envelope, sender need not be online |

```sh
git-harness message --target agents/developer/1 --from agents/manager/1 'Run tests and report the result.'
printf '%s\n' 'First line' 'Second line' | git-harness message --target agents/developer/1
git-harness message --target agents/developer/1 -- '--literal-leading-dash'
```

Quote text as one shell argument; use stdin for multiline data. Argument text is
unchanged; stdin retains trailing newlines/Unicode. Whitespace-only text, NUL,
multiple positionals, or a positional message plus **nonempty** stdin are invalid/2.
With from, the delivered text is a JSON envelope with exactly `from` (absolute
sender registration file) and `message` (original text). Reply using that from
value as target; routing is not authenticated identity and creates no auto-reply.

All five built-in integrations use native messaging only. Unavailable or
unsupported native delivery never permits terminal paste/Enter. Claude managed
fresh/resume and direct configured launches use the Native Inbox Socket without
Channels selection. Normal Native trust and inbound policy still apply. Missing
socket/current-session association refuses messaging without screen/input parsing.
Only future adapters without declared native SEND capability may use the shared
guarded literal-paste plus separate-Enter transport. No fallback follows possible
admission. Delivery never starts, resumes or switches a conversation.
A completed supported Native submission prints `Message sent.` on stdout and
returns accepted/exit0. This explicitly updates the earlier receipt-based meaning:
a successful void API call or complete supported socket submission does not need
an additional application acknowledgement. It does not prove Native policy
acceptance, model wake/completion or a reply. Known rejection is not success.
A genuinely partial/failed write or lost outcome prints `Message status unknown.`
on stderr and remains5 without retry/fallback. Unavailable/deferred returns3 and
unsupported returns4 with a short `Cannot send:` result; quiet still shows failures.
Verbose retains safe reason/target/transport details. JSON/MCP field names and exit
categories do not change. Native-only routing and inbound policy remain in control;
actual changed receiving/persistence and bothOS qualification remain TASK-108.
See [delivery](delivery.md).

## run

| Option | Meaning/default |
|---|---|
| `--harness H` | Saved harness; required for a new target |
| `--print` | Read-only launch/sync preview; no writes or launch |

```sh
git-harness run --harness codex --print
git-harness run --harness codex
```

Selects the explicit harness, otherwise the saved harness, and errors if neither
exists. Before launch, the same selective configuration operation as `config`
ensures only that harness at the resolved target launch directory. Invalid setup
prevents launch; unrelated integrations and native consent remain unchanged.
`--print` describes required setup and history/launch without configuration or log
writes. Interactive setup diagnostics go to the existing target diagnostic file.

Starts/resumes interactively in the resolved native cwd with inherited terminal
I/O. Timeout bounds operations, not the interactive lifetime. Normal managed run
enables common history automatically for fresh and existing configured targets;
a separate manual sync is not required. Codex starts a new empty SID at the same
configured registration only when native history is positively absent and the
captured owner and writer are verified inactive. Its warning uses the diagnostic
file below. Saved history resumes normally; a missing previously known source,
unreadable/corrupt source or unknown activity blocks this exception. Newly enabled
empty common storage permits the same exception; canonical conversation or a
previously verified native source does not. Synchronization prepares the context
before launch or switching. Actual launch uses
argument arrays and preserves user configuration/trust.
Managed parents attempt enabled-history final sync for their captured original
source and clean only their exact created workers after child exit. SID-only End
callbacks cannot borrow the latest selection or worker handles. Worker self-exit
and explicit GC remain available; explicit sync or the next managed run reads
retained Native history. Managed Codex retains and cleans its actual private
backend/TUI children. Visible exit is not general Native inactivity proof.

Interactive runs append Git Harness Python warnings and diagnostics to
`<registration-parent>/diagnostics.log`.
The path uses the resolved target, including `GIT_HARNESS_DIR`,
`GIT_HARNESS_FILE` and explicit registration-file paths. For the default layout,
read `.harness/diagnostics.log`; for `.sessions/cycle.json`,
read `.sessions/diagnostics.log`. Core and the Codex/Claude
helpers use the same private file. Private Codex backend diagnostics use that
file, while the remote TUI keeps terminal I/O.
Native stderr is private, unsanitized diagnostic content and can contain
sensitive data. Direct child-FD writes retain native I/O behavior; they do not use
the Python deferred-write-loss detection described below.
Nonfatal warnings from `run --print` and other ordinary commands stay quiet.
Native-field observations deduplicate by harness, operation and field within
one command or helper lifetime. Independent lifetimes remain observable; no field
values or warning registry are persisted. Read-only commands do not create a
diagnostic file for a warning. Actual errors
and exit statuses remain visible; Native TUI output is not filtered.

Diagnostic open, write or flush failure does not prevent launch or interrupt
Native, history synchronization or cleanup. The original operation and exit status
are preserved. Verbose run reports that diagnostic logging is unavailable. The file remains readable during and after
the run and appends without rotation or truncation; it is not conversation history.

Print mode shows `cwd:` and shell-quoted argv for a concrete plan; a pending
migration instead lists materialization/launch steps without inventing a native
ID. It can refuse a cold read that would initialize native state. Real run may
materialize new native history, start owned native components, and register via
startup integration. Exit follows the child; missing init confirmation warns
without automatically killing/restarting it.
Missing new-target harness is invalid/2. A positively observed open session uses
one interactive Continue/cancel choice and conflicts in noninteractive execution.
Changed selection/history, unresolved import, unsupported mode or missing
executable remains an error. Stale or unknown former process metadata is not a
permanent startup veto. Inspect the actual diagnostic; do not delete history or
pending import state to bypass a conflict. See [history and launch](history.md).

## sync

| Option | Meaning/default |
|---|---|
| `--harness H` | Current/most recently used harness if absent; explicit H checkpoints source then prepares H |
| `--session ID` | Applicable saved native ID; explicit selection must belong to the validated history, except deliberate first-source initialization |
| `--dry-run` | Validate/plan without writes, history opt-in or native initialization |
| `--json` | Metadata result instead of human direction/count summary |

```sh
git-harness sync --dry-run --json
git-harness sync --json
# After exiting the source TUI, inspect then prepare a different harness:
git-harness sync --harness claude --dry-run --json
git-harness run --harness claude
```

Normal managed run and explicit non-preview sync enable history/index.json beside
the registration. Configuration and direct-native callbacks do not enable it.
It appends new portable events, reuses verified up-to-date projections, or creates
a fresh destination session; it never rewrites old native history. Destination
mapping changes only after verified import; current harness changes at confirmed
init. Repeated unchanged sync is a no-op/reuse. No portable content yields
`no_history`, not invented context. Receiving cloud clients can submit earlier
historical content to their provider. Review privacy before transferring context;
existing structured transfer warnings and available diagnostics retain the notice.

After normal source exit/checkpoint, explicitly include the intended portable
history files (ignored by default; `git add -f` for untracked files), commit/push
and pull them on another computer. Normal run of the chosen receiving harness imports that snapshot
into a verified new local session using the current target/profile/model, then
reuses it on unchanged runs. No manual sync/export/import is needed for this
handoff. Native origins/checkpoints and unresolved import receipts remain in
ignored local runtime; do not copy or delete them to force recovery. A copied
descriptor is provenance, not live local registration. Local uncertainty still
blocks; the receiving computer does not query the source machine for inactivity.

JSON: `direction` (checkpoint/reuse/materialize/restore/recover/no_history;
disabled for a disabled non-opting-in integration), `source_harness`,
`source_session_id`, `target_harness`, `target_session_id`, `revision`,
`added_count`, `source_omissions`, `projection_omissions` (reason/count entries;
projection can be null before import), `warnings`, `dry_run`, `changed`,
`history_status`, `would_materialize`, `native_missing`, `source_missing`.
`revision` is the canonical revision; `added_count` counts newly appended events.
`changed` includes opt-in, canonical changes or planned materialization;
`history_status` is enabled/would_enable/disabled. `would_materialize` marks a
preview needing a fresh session. `native_missing` flags the returned target as
known missing; `source_missing` flags any required native history found missing.
Preview IDs/losses can be unknown. Counts are not transcript contents.

Invalid source/target or history is 2; divergent prefixes, active writers and
recovery mismatch conflict/6. Unknown import/activity stays uncertain/5; preserve
the intent and investigate exact session/projection evidence, do not repeat a
write blindly. Unsupported history operation is 4. Inspect native state and the
[history guide](history.md) before retrying. Transfers have explicit losses:
reasoning, pending approval/runtime state and unsupported content are excluded;
Antigravity displayed trigger replies may be absent from stored history. No
lossless context or unchanged token-cost guarantee. Rotation is daily UTC/size,
with no automatic compression, pruning or deletion.

## watcher and timer: common worker options

| Option | Meaning/default |
|---|---|
| `--name NAME` | Optional display/stop name; duplicates allowed, no default name |
| `--background`, `-b` | Detach after verified initialization; default foreground |
| `--log-file PATH` | Append stdout/stderr in either mode; no default persistent log |
| `--check-interval DURATION` | Availability polling, `30s`; also checks immediately before sending |
| `--unavailable-timeout VALUE` | Continuous confirmed-offline budget, `10m`; `0`/zero duration exits immediately, `never` disables the deadline |
| `--message TEXT` | Optional event message field; absent if omitted |

Foreground stays running until Ctrl+C, stop, owner removal/change, unavailable
deadline or failure. Background success means a verified initialized worker and
record, not a delivered event; stdout identifies kind, UUID and optional name.
`--verbose` also shows the actual PID.
Without a log, detached stdout/stderr go to the null device. Logs may contain
event paths and diagnostic details. Operational output omits message payloads,
including in verbose mode; private native diagnostic logs can still be sensitive.
Equivalent owner/target/kind/configuration reuses a worker; name/log/background
do not change equivalence. Distinct schedules/paths/messages can run independently.
Records live in watchers/ or timers/ beside the registration. Do not execute saved
command arrays or force-add runtime records to Git.

Busy/waiting defers unless a safe queue is proved. Unknown is not confirmed offline;
one bounded pending batch/tick waits for the same owner. Uncertain admission ends
the worker without resending. Unverified local ownership (`owner_changed`/6) or
startup failure prevents successful initialization. Native unknown availability
can leave an initialized worker waiting. Inspect check and log; a timed-out or
uncertain start is not permission to create another worker.
Bad durations/messages/paths return 2. See [worker lifecycle](workers.md).

## watcher

| Option | Meaning/default |
|---|---|
| `--path PATH_OR_GLOB` | Required except with `--remove`; repeatable inclusion relative to command cwd |
| `--ignore GLOB` | Repeatable exclusion; default empty |
| `--events TYPES` | Comma-separated created,modified,deleted,moved; default all, duplicates deduplicated |
| `--debounce DURATION` | Quiet delay after latest change, `10s` |
| `--max-wait DURATION` | Deadline after first change, `60s` |
| `--inactive-for DURATION` | Absent by default; positive duration selects one-shot inactivity-only mode |

```sh
git-harness watcher --target agents/reviewer/1 --path 'src/**/*.py' --ignore '**/__pycache__/**' --message 'Review changes' --name review-files -b --log-file watcher.log
```

Quote globs to prevent shell expansion. Hidden names match, `*` stays in a path
component, `**` spans zero or more directories; literal directories include their
descendants. No initial-enumeration events. Sends one `fs.changed` JSON text with
`changes` (type/path, or moved from/to), optional message. More than 50 distinct
changes, event loss or root reconciliation sends `rescan: true` and paths instead.
Event/move/rescan paths use the recipient launch directory as their output base,
including `..`; inclusion/ignore arguments still resolve from the command cwd.
With `--inactive-for`, send only one `fs.inactive` per quiet period with UTC
scheduled-boundary timestamp, seconds `quiet_for`, watched `paths` and optional
message. Matching activity rearms; event loss/root replacement starts a fresh
interval, not an inactivity claim. Debounce/max-wait do not schedule this mode.
Only this worker's own log is automatically excluded, with a stderr notice even
in quiet mode. Routine output lists changes/batches/send outcomes. Invalid event
lists, empty/non-UTF-8 path input or inaccessible watch roots require fixing arguments/permissions;
inspect the startup diagnostic and [watcher guide](watchers.md).

## timer

| Option | Meaning/default |
|---|---|
| `--every DURATION` | Positive monotonic interval; exactly one of every/cron required |
| `--cron EXPR` | Quoted valid five-field croniter expression; randomized R fields rejected |
| `--timezone ZONE` | Available IANA zone; default full system local rules for cron, ignored for intervals |

```sh
git-harness timer --target agents/developer/1 --every 5m --message 'Check unfinished tasks' --name task-reminder -b
git-harness timer --cron '30 9 * * 1-5' --timezone Europe/Berlin
```

First tick follows one interval/next cron match, never immediately at startup.
Sends `timer.tick` JSON text with scheduled UTC `timestamp` and optional message.
Late/busy periods coalesce to the latest pending tick; no backlog replay or idle
event. Routine output reports pending/sends. Interval phase is monotonic; cron
uses timezone rules and distinct UTC instants across DST. See [DST details](timers.md).
Missing/both schedules, invalid cron/zone or unrepresentable intervals return 2;
correct the schedule or install/select available timezone data. Worker failures
and next actions also follow the common section above.

## stop

| Option | Meaning/default |
|---|---|
| `--watcher SELECTOR` | Select watcher full ID/unambiguous ID prefix/exact name |
| `--timer SELECTOR` | Select timer full ID/unambiguous ID prefix/exact name |
| `--agent-id ID`, `--session ID` | Optional expected current owner filters; absent by default |
| `--gc` | Collect positively identified current-user orphan watchers/timers across targets; explicit target restricts scope |

```sh
git-harness stop --target agents/developer/1 --timer task-reminder
git-harness stop --target agents/developer/1
git-harness stop --gc --target .
```

Without selectors, targeted stop selects all owned triggers. With one selector,
the other kind is untouched; both can be supplied. Exact names select all matches;
multiple ID matches or conflicting ID/name matches cause `ambiguous_worker`/6.
Unknown metadata causes `uncertain_worker`/5; inspect check/records first. Missing
matches are successful no-ops. Stop prints the stopped count unless quiet; verbose also shows the selected target.
It gracefully terminates only verified workers, preserves uncertain records, and
does not kill the harness or delete registration/history. No force-kill on timeout;
`worker_stop_failed`/1 means some workers remain unverified/unstopped. Inspect the
worker, fix the cause, then stop it again through the verified path.

**`stop --gc` without target is system-wide; `stop --gc --target .` is scoped.**
GC rejects all owner/worker/hook selectors above. It can inspect orphan processes
after registration removal/replacement without requiring the registration itself.
Current workers are skipped. Stdout gives cleaned/skipped/failed counts and IDs;
verbose includes current-worker skips. `worker_gc_incomplete` is 1 for failures,
5 for unverified skips. It preserves those processes/state; investigate them.
The default `5s` is a shared graceful GC budget. See [cleanup](workers.md).

## Integration-owned options

Init/sync/stop also accept hidden `--hook H` for managed native lifecycle JSON
on stdin. They
require verified native provenance/ownership and are **not manual registration or
cleanup shortcuts**. Let installed integrations supply them. Private worker or
native bootstrap flags are implementation details, not an agent operation API.

## Agent operation sequence

1. Read `git-harness prime` and command help. Configure the intended native mode
   and start it in its launch directory; keep one registration per target.
2. `git-harness check --target agents/developer/1 --json`: inspect available,
   status and saved owner/session. On 3 inspect offline state; on 5 investigate
   uncertainty. Do not use a cached report as current admission proof.
3. Send once with `message --target ... --from ... 'TEXT'`. On 0 wait for an
   application reply, not another send. On 5 inspect native conversation/state;
   do not automatically retry. Reply to the received absolute from path.
4. Start named background watcher/timer only when needed; save the returned ID.
   Inspect check/logs; stop that ID/name when finished.
5. Before transferring context, review privacy/losses and exit the source TUI
   normally. Managed exit checkpoints automatically; after a direct-native exit
   use explicit sync or the next managed run, subject to native writer checks.
   Inspect the destination preview, then run the selected harness. Preserve
   recovery evidence on any conflict or uncertain outcome.

## Saved watcher and timer definitions

`watcher` and `timer` accept mutually exclusive `--save` and `--remove NAME`.
Plain execution remains transient. `--save` requires `--name`, validates the
current live registration, saves typed options in `agent.json` and starts using
the selected foreground/background mode. A repeated equivalent save starts only
a missing execution; changed configuration under that name conflicts until
removed. Equivalent definitions cannot have different names. No `--add` alias.

```sh
git-harness watcher --target agents/assistant/1 --path 'tasks/**' --name work --save -b
git-harness timer --target agents/assistant/1 --every 1h --name hourly --save -b
git-harness watcher --target agents/assistant/1 --remove work
```

Remove requires no paths or schedule and rejects execution options, including
explicit defaults. Target, timeout and verbosity still apply. It stops only the
verified associated worker, then deletes the definition after confirmed stop or
absence. Unknown identity, reused PID or failed stop retains configuration and
records. Removing an absent definition does not stop a similarly named transient
worker. `stop` and Ctrl+C retain definitions; neither restarts execution.

Saved paths/log paths are relative to the registered agent launch directory;
selection arguments still resolve from the invocation cwd. Definitions preserve
explicit timezone and leave omitted timezone automatic for future starts. They
contain no commands, PIDs, owner proofs, native credentials or background flag.
A failed start after saving reports that configuration remains saved and startup
was not confirmed, with the original named failure. No started claim precedes
normal worker initialization proof. Runtime records stay local and ignored.


Managed `run` reconciles missing saved triggers once after fresh verified native
registration. Direct native hooks/reload do not restore them, and stopping a
worker does not cause an in-run restart. Interval/inactivity clocks start fresh;
cron starts at the next future occurrence. Invalid saved configuration refuses
before launch; an operational start failure remains named in the target diagnostic
log, preserves configuration and lets other definitions proceed. `check --json`
adds `saved_triggers` groups with `name`, `status` (`running`, `not-running` or
`unknown`) and verified associated `worker_ids`; ordinary check prints the saved
status separately from native availability. See [registration](registration.md)
for lifecycle and uncertainty limits.


## MCP stdio tools

`git-harness mcp [--target PATH]` serves the ten operational commands over stdio;
use it as a local MCP server, not an interactive shell. Its stdout is protocol
only. The startup cwd, environment and default target are captured once. Relative
tool paths use that cwd; explicit targets keep normal CLI resolution. Config and
prime retain their cwd-based scope. Explicit `stop` GC without a tool target
retains its documented system-wide scope, even if the server has a default target.

Tools expose the public CLI options through typed schemas: repeatable options
are arrays, duration values retain units, and boolean flags remain booleans.
Hidden hook/bootstrap arguments and arbitrary execution/environment inputs are
not tools. `message` requires a JSON string; exact Unicode/newlines go to its CLI
child's stdin, never the RPC input. Results contain `exit_code`, `stdout`, `stderr`
and parsed `metadata` for requested check/sync JSON. A nonzero CLI result is a tool
execution error; an unsupported protocol or invalid schema is a protocol error.

Watcher/timer starts detach and return after verified initialization; an explicit
foreground request is unsupported. Remove remains a finite stop-and-delete call.
Non-preview run creates a new private owned tmux window; preview creates none.
The result reports `registered` or explicitly unconfirmed `starting`, with window
and attach locators. It is not the eventual native exit or inference completion.
See [MCP operation and lifetime](mcp.md) for examples, output limits and cancellation.
