# Trigger workers and stop

`stop` stops verified watcher/timer workers for one target. It preserves the
harness, agent.json, all native IDs and history. It does not execute saved commands
or terminate a harness. Runtime endpoints are preserved; this implementation does
not guess which native sockets are obsolete.

`stop --gc` separately collects verified current-user orphan workers, including
after a registration is removed or replaced. Omitted target means system-wide;
`stop --gc --target .` restricts it. Current workers and unverified processes are
preserved. GC cannot combine with owner/worker/hook selectors. See the
[CLI reference](cli.md#stop) for all options, summaries and incomplete-result exits.

By default all workers for the target are selected. `--watcher SELECTOR` and
`--timer SELECTOR` restrict their respective kinds; supplying one leaves the other
kind untouched. A selector can be a full UUID4 hex ID, an unambiguous ID prefix,
or an exact name. Exact names select all matching names. Multiple ID-prefix
matches or different ID/name matches are conflicts (exit 6); there is no silent
ID-over-name precedence. Unknown metadata prevents reliable selector resolution
(exit 5). Missing matches are safe no-ops. Manual `--agent-id`/`--session` filters
must match the current target. Hooks additionally require both IDs and verified
actual adapter-origin process evidence. A delayed callback cannot use matching
IDs to borrow a successor's worker resources. SID-only End/reload callbacks do
not perform that lookup. Use ordinary explicit stop for manual recovery.

Records are `watchers/UUID4HEX.pid` or `timers/UUID4HEX.pid` beside agent.json.
They contain the actual worker PID, psutil creation timestamp, agent ID, startup
working directory, an observed public argument array, and name only if supplied.
Duplicate names are allowed for different configurations. No unavailable launcher
arguments are invented; private bootstrap arguments are omitted. New record and
proof files are private. PID records are ignored through an appended `.gitignore`
rule; existing rules are preserved. Do not force-add runtime records to Git.

Private worker state binds the actual worker's boot/process/arguments and its
captured Native recipient: logical ID, Native process PID/birth, harness/SID and
action endpoint. It contains no Native owner generation. A parent retains exact
newly created worker records in memory; cleanup never adopts a new UUID or changed
record. A stable logical ID alone does not associate a worker with a successor.
An OS equivalence lease covers the canonical target, captured recipient, worker
kind and normalized execution configuration. Name, log file and background mode
are excluded. The owning command must provide normalized scheduling/path values;
no harness parsing belongs in this service. Equivalent active workers return the
existing record without initializing a second worker. A different path or schedule
gets a separate lease. Locks release on process exit. Closed contexts mark proof
closed before releasing the lease; stale metadata cannot masquerade as an active
duplicate. Unknown proof is never permission to signal a process.

Publication and stop share the target mutation lock. Initialization completes
before private proof and an atomically linked, exclusively created PID record
are published. Failure does not overwrite a pre-existing record. Stop rechecks
identity, process creation time, arguments and target ownership before signaling.
psutil's terminate also checks PID reuse. Stop uses SIGTERM and a bounded total
wait; it does not force-kill a trigger that exceeds the budget. Such a failure
preserves its record. Records are removed only after confirmed process exit or
stale process/boot identity; closing a context or releasing a lease alone is not
exit proof. A closed worker keeps its record through process return. Its existing
parent reaper can then remove the exact captured record; otherwise guarded stop
or GC reconciles it. Stop waits for a verified closed process without another
signal. Unknown inspection preserves records. Default-main-thread workers install
a graceful SIGTERM exit, preserving custom signal handlers. Stop and GC validate
under the target lock, release it while waiting for process exit, then reacquire
it and revalidate before removing records. Saved-definition removal also waits
outside that lock, so the original worker can finish its checkpoint. Registration
does not stop workers as a side effect. Changed selection or resource state
refuses cleanup rather than adopting a successor; exact parent-captured cleanup
remains limited to its original records.

`check` reads IDs, optional names, PID and running/stale/unknown state without
creating or rewriting records. JSON keeps the existing metadata; human output
shows names/selectors/status and verbose adds PID and safe diagnostics. It does not
assume that a saved PID, native transcript or pane is live. Trigger state does not
change the native session's separate availability/exit code.

## Saved definitions versus running workers

`--name NAME --save` stores typed configuration in the public descriptor and
starts it now. PID/lease/owner records remain private runtime state. `stop` keeps
saved definitions; `watcher --remove NAME` or `timer --remove NAME` stops the
associated verified execution before deleting one definition. A later managed
run reconciles missing saved workers once after fresh registration; there is no
continuous supervisor restarting a manually stopped worker. See
[saved configuration](registration.md#saved-configuration) for partial failures,
new clocks and copied-configuration limits.

## Shared worker API

The shared API in processes.py supports timer and watcher commands:

- `WorkerSpec` holds the fixed target, verified RuntimeOwner, kind, normalized
  configuration, captured NativeSession, observed public command array and optional name.
- `worker(spec, initialize, ...)` acquires a lease, verifies ownership, initializes
  and publishes before yielding `(record, duplicate)`. The caller owns its event
  loop and resource cleanup; initialization must not recursively acquire the same
  target lock or deliver events. `worker_is_current(spec)` lets the loop exit on
  registration removal or owner change. Delivery separately checks expected owner
  and the original Native recipient immediately before submission.
- `run_foreground` wraps that context, prints startup identity and runs the loop.
  Ctrl+C ends it with cleanup. An explicit log appends terminal output as UTF-8;
  no default log is created. Event/batch/send output belongs to the owning loop.
- `start_background(spec, child_arguments, timeout, log_file=...)` invokes the
  current Python with fresh supplied arguments (for example `-m git_harness ...`
  with background mode removed). It never launches a command from an old record.
  A private hidden `--worker-bootstrap` file binds child initialization to the
  exact expected owner/configuration. Success requires a published, verified live
  record and lease, with the actual worker PID. Duplicate readiness identifies the
  existing worker. A failed/timed-out child is reaped within a bounded budget.
  Default stdout/stderr go to the null device; an explicit log appends privately.

[Timer scheduling](timers.md) and [filesystem watchers](watchers.md) use these
shared services and bounded availability/admission checks. These common-core
tests use disposable Python workers and synthetic owners, without inference.
Their results do not establish compatibility for an unverified native harness
or Windows runtime; see the documented adapter support.
