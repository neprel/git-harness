# Registration and check

`init` selects a session without launching it. Configured integrations supply
current Native process/session observations. Manual `--harness H --session ID`
saves addressing without inventing a Native PID; it does not establish delivery
or callback authority. SID-only init can succeed while `check` reports unknown.
Explicit selection preserves logical identity and other saved Native IDs. A
managed launch handles a positively observed live selection with one Continue
or cancel choice; missing, stale or unknown former process data is not a second
launch veto. Caller environment endpoints do not enrich an explicit other SID.
Adapters still require their supported Native startup/configuration modes.
See the [CLI reference](cli.md#init) and [configured modes](../README.md#five-harnesses-explicit-boundaries).

## Native resume modes

Continue retains the requested Native SID and uses that client's supported
resume or attachment behavior. It does not silently fork, merge independent
writers or bypass a Native refusal. A shared backend and an independent runtime
can use the same SID while having different lifecycle rules.

Claude's [session guide](https://code.claude.com/docs/en/sessions) warns that two
independent foreground processes can write one transcript and lose conversation
visibility on a later resume. Running background-session attachment is a distinct
Native mode; it does not prove independent foreground contexts stay synchronized.
A separate conversation or Native fork is an explicit user choice.

Pi resumes its exact saved session file. Separate processes can retain different
in-memory leaves; matching SID/cwd does not imply shared views or a merged tree.
Keep Native branches and report a conflicting continuation. Antigravity's
standalone and documented shared-server modes are also distinct. Its shared mode
has Native login/provider restrictions; the private custom-provider fixture does
not qualify an authenticated shared mode. Missing Native authentication or an
unprovable current view is an operation limitation, not permission to borrow
credentials, force a feature flag or invent a frontend registry.

Managed OpenCode uses the existing captured frontend/backend/session association.
On view exit, its owning adapter can settle that captured SID through the existing
Native interrupt API; it must not retarget a successor selection. Managed Codex
uses its ordinary private app-server and remote TUI children, with the selected
profile, cwd and configuration. The parent cleans only its exact private children.
There is no Git Harness daemon, API-created fresh thread or subscriber registry.
Native writer-lock and authentication refusals remain Native limitations.

A backend PID/socket alone does not prove which shared frontend is visible.
These controls do not promise synchronized rendering or independent-writer branch
merging. Actual current-client receiving, persistence and lifecycle qualification
remain TASK-108 work.

## Target lookup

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
symlink references. A retained SID or copied read location does not establish current Native activity.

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

Current actions resolve the selected Native conversation through its owning
adapter. The observation includes its actual process identity, Native SID,
launch context and action endpoint. Saved addressing, a transcript or a pane
alone cannot supply that association. Delivery rechecks the selected recipient
before submission; workers retain their original process/SID/endpoint rather
than adopting today's selection. A callback can refresh its verified selected
frontend; a different frontend needs explicit selection. A shared backend socket
alone is not a frontend discriminator. Codex shared-backend callbacks cannot
select another SID; automatic shared-view changes remain a separate qualified-mode
boundary.

There is no private Native owner generation, activation ledger, launch receipt
or long-lived admission lease. Parent commands retain their actual child and
created worker handles in memory. SID-only End/reload callbacks cannot look up
successor cleanup authority. Reboot or missing old runtime files does not require
a manual reset. Owning Native adapters still refuse unsupported or ambiguous
current observations, without terminating the user's TUI.

Neither `.FILENAME.runtime/` nor `history/.index.json.runtime/` is generated.
Necessary source coordinates and copied-event import identity stay in existing
per-harness descriptor fields. Actual timer/watcher PID records retain their
resource association and saved-definition data. Adjacent empty lock files provide
short kernel serialization only; they contain no activation, owner or progress
state. Valid old saves/imports recover before guarded conversion/retirement;
unknown or damaged legacy bytes are preserved and refused rather than deleted.

Files/directories use private permissions. Descriptor/history tracking is opt-in;
this CLI does not commit or push. History may contain private code or credentials,
and Git retains deleted data. Diagnostics use the target directory's
`diagnostics.log`; logging failure does not veto startup.

Publication prepares Native/context observations outside the short target lock,
then rechecks the captured selection and merges the latest saved configuration.
It writes/fsyncs a private temporary file and replaces the descriptor atomically.
A concurrent different selection refuses the stale publication. Mutation locks
release on process exit; no Native API or process-exit wait holds the target
lock. Unreadable legacy runtime bytes are preserved, diagnosed and do not create
a new admission requirement.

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
agent label, Native IDs, endpoints and current process association.
Registration, reload and harness switches preserve definitions. Existing files
without the section retain their behavior.

Valid definition edits do not revoke a live runtime or its workers, messages,
callbacks or final history checkpoint. Only this new top-level configuration is
excluded from selection comparisons; selected identity and endpoint fields
remain checked. Invalid/unknown definition fields are a named configuration
error, never evidence that a native session is offline. The registration and
relative definitions may be tracked by the user's own Git workflow; copied
configuration grants no local runtime authority.

Only an explicit managed `run` restores missing saved triggers, once after its
actual Native discovery and selection publication. It does not create a model
turn to obtain a SID. With no saved definitions, child waiting is unchanged.
After reconciliation, Core waits normally; manual stop in that run does not
restart a worker. Ordinary native hooks, reload and same-process session changes
do not restore. The next managed run starts fresh interval/inactivity clocks and
uses the next future cron instant, without replaying offline activity.

An operational restore failure leaves its definition saved, logs its name and
failure in the existing target diagnostics, and does not block independent valid
definitions or kill the TUI. `check` reports each saved definition as `running`,
`not-running` or `unknown`, separately from native availability. Unknown worker
identity grants no restart or cleanup authority. Normal exit cleans only the exact worker resources that this parent created,
including partial restoration. A newer selection does not supply additional
cleanup handles. Original-source checkpoint guards remain independent of worker
cleanup.
