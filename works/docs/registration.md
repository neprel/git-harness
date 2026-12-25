# Registration and check

`init` registers a session without launching it. Configured integrations supply
verified native process/session identity. Manual `--harness H --session ID`
supports descriptor-only registration without inventing a native PID; it does not
supply live ownership, delivery or callback authority. A fresh SID-only init can
succeed while `check` reports unknown. Live/unknown previous-owner replacement
checks still apply. Caller environment endpoints never enrich an explicit other
session. Adapters require their verified configured startup modes for native
operations; OpenCode's TUI plugin supplies the live local receipt.
See the [CLI reference](cli.md#init) and [configured modes](../README.md#five-harnesses-explicit-boundaries).

Target lookup resolves relative to the command launch directory, in order:
the explicit file, `TARGET/agent.json`, `TARGET/.harness/agent.json`. An invalid
first file fails without falling back. `GIT_HARNESS_DIR` and `GIT_HARNESS_FILE`
replace the conventional names. `init` creates the nested registration in an
existing directory, or a specified new `.json` file in an existing parent.
For a conventional registration, directory lookup uses the parent of the
configured session directory for launch. Both `PROJECT` and `PROJECT/.harness`
therefore launch from `PROJECT`; configured directory/filename names work the
same way. A direct file target uses its parent, even when that file is inside
the configured session directory. A directory layout that resolves outside those conventions is
ambiguous; use an explicit file target. Symlink file aliases share one lock.

When no candidate exists, lookup still completes the configured directory and
filename. A path ending in the configured directory appends only the filename;
an explicit configured filename or `.json` path stays unchanged. Completion
creates nothing. Commands that need a registration reject a missing file.
The launch rules above apply to new discovery or launch. Existing runtimes keep
their exact descriptor-bound captured launch context across directory, file and
symlink references. Missing ownership proof stays unknown; a retained SID does not repair it.

`agent.json` contains the current harness, its native ID, all previously used
native IDs and an animal name with a four-character alphanumeric suffix from
unique-namer. This logical agent ID stays unchanged across starts, resumes,
harness switches and verified native root changes. A copied descriptor retains
its ID but supplies no local runtime authority. Current endpoints replace stale
endpoints; history is preserved. A new descriptor gets a new ID once.

Antigravity may have an endpoint before Native assigns its first conversation
ID. Its pending record is exactly `{"api_address":"localhost:PORT"}` with
`session_id` absent, rather than null, fabricated or marked by a separate flag.
This is saved addressing, not a registered Native conversation. `check --json`
reports `session_id: null` and unknown availability; delivery refuses. No worker
or history source can be selected from that pending record. Explicit selection
of a real endpoint clears prior model/activity. A validated Native callback from
that selected frontend supplies the actual SID, model and state; an older
different endpoint cannot take over. An empty Native SID withdraws those fields.
Saved activity is a last observation, not proof that a process is still live.

Adapters must provide stable runtime evidence: native identity, fixed launch
directory, a runtime identifier, and the native owner process PID and OS process
creation timestamp. A hook must identify that process rather than its temporary
CLI child. A process with the same native session ID but a different creation
time or runtime identifier is a different runtime. A live previous owner blocks
replacement. Missing ownership proof requires a definite offline native probe;
unknown availability fails with exit 5. Delayed hooks with dead process evidence
cannot overwrite a new registration. A restored cross-harness descriptor requires
an exact live run handoff (previous descriptor digest, boot, launcher/child proof
and requested harness/session), then a fresh old-session probe through its own
adapter under the target mutation lock, including a valid handoff whose old local
process proof is dead/stale. A present unverified launch intent refuses replacement.
The handoff never substitutes for native
inactivity proof. Active, unknown, unsupported and failed probes refuse replacement;
ordinary unrelated cross-harness init retains its conservative rejection. See
[history and launch](history.md) for the launch lease and recovery behavior.

The local state is stored beside the descriptor in `.FILENAME.runtime/`, with
owner-only permissions on newly created runtime directories and files. Its `owners.json` current record binds
the descriptor to runtime identity, a private generation and a versioned OS boot
digest. A true runtime/root transition rotates that generation; an idempotent
repeat keeps it. Same-process A→B→A has distinct generations even though its logical
ID, PID/birth and native SID can match again. Former source locators do not confer
live authority. `launch.json` holds only the active
managed foreground handoff. There is no enrollment registry or polling service.
Linux uses `/proc/sys/kernel/random/boot_id`; macOS uses a bounded absolute
`/usr/sbin/sysctl -n kern.bootsessionuuid` query. The digest is cached only in the
current process. A PID match alone is insufficient. Valid foreign-boot proof is
stale. Legacy random-node or malformed boot proof is unknown and cannot authorize
replacement or signaling. Unverified platforms, including Windows, fail closed
for runtime ownership; no Windows integration support is claimed. Descriptor edits invalidate the proof. Proof is local operational
evidence, not an authentication credential or a tamper-resistant security token.
The directory's `.gitignore` excludes its contents, including the OS mutation
lock. Do not force-add runtime files. Descriptor/history tracking is opt-in;
this CLI does not commit or push. History may contain private code or credentials;
Git history retains deleted data.

Mutation locks are OS locks with bounded acquisition, automatically released on
process exit. Aliases lock the canonical file. Publication writes and fsyncs a
private temporary file, then replaces the descriptor atomically. Ownership proof
is published first and retains the previous descriptor digest. An interrupted or
failed descriptor publication therefore leaves the prior descriptor and its
proof usable. If public bytes are unchanged, atomic replacement of the private
record itself commits the generation, without rewriting the public descriptor.
A subsequent mutation reconciles obsolete proof entries. Legacy receipts remain
readable; a verified same-runtime registration acquires a generation once. A
legacy callback cannot act on that newer generation by matching the logical ID.

`check --json` reports `agent_id`, `harness`, `session_id`, `available`, `status`,
`transports`, `watchers`, `timers`, `saved_triggers`, `history` and the resolved `target`. Check
creates no directories, lock files, or records and does not launch services or inference.
Availability is true/false/null; exits are 0/3/5 respectively. A saved descriptor,
transcript or pane alone never proves reachability. Worker inspection reports IDs, optional names, PID and running/stale/unknown
status; JSON/verbose output includes saved metadata. It briefly probes existing
OS leases without changing file contents. Missing worker directories yield empty
lists; inaccessible or malformed metadata stays unknown. History inspection
reports disabled, enabled, import_pending, recovery_required or conflict, with
revision/event/segment counts for validated stores. It never emits transcript
content or performs recovery; see [history](history.md). Native availability
requires a fresh verified adapter observation; a saved descriptor alone is insufficient.

## Saved configuration

The optional `triggers` section contains name-keyed `watchers` and `timers`
definitions. These are typed execution options, independent of the runtime's
agent label, native IDs, endpoints and private process/boot/context bindings.
Registration, reload and harness switches preserve definitions. Existing files
without the section retain their behavior.

Valid definition edits do not revoke a live runtime or its workers, messages,
callbacks or final history checkpoint. Only this new top-level configuration is
excluded from identity comparisons; every previous identity/endpoint/context
field remains checked. Invalid/unknown definition fields are a named configuration
error, never evidence that a native session is offline. The registration and
relative definitions may be tracked by the user's own Git workflow; copied
configuration grants no local runtime authority.

Only an explicit managed `run` restores missing saved triggers, once after its
fresh native registration is committed. It does not wait for a model turn or
endpoint handshake. With no saved definitions, child waiting is unchanged.
After reconciliation, Core waits normally; manual stop in that run does not
restart a worker. Ordinary native hooks, reload and same-process session changes
do not restore. The next managed run starts fresh interval/inactivity clocks and
uses the next future cron instant, without replaying offline activity.

An operational restore failure leaves its definition saved, logs its name and
failure in the existing target diagnostics, and does not block independent valid
definitions or kill the TUI. `check` reports each saved definition as `running`,
`not-running` or `unknown`, separately from native availability. Unknown worker
identity grants no restart or cleanup authority. Normal exit keeps captured-owner
cleanup and history semantics, including if exit races a detached start.
