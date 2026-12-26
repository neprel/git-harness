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

OpenCode views can use one server-owned session. Closing a managed view does not
send a SID-wide interrupt or stop shared work/backend; explicit Native session
interruption remains session-wide. Codex similarly distinguishes joining a server
from creating an independent writer; preserve Native writer-lock refusals. A
shared server PID/socket alone is not the current visible frontend. Changed
shared-view modes require their own actual TASK-108 qualification; source and
synthetic controls do not establish synchronized terminal rendering.

Managed Codex joins the validated selected backend when it is available, or asks
the Native daemon lifecycle to start/reuse the selected profile's backend. Closing
the remote TUI does not stop that backend or remove its socket. Explicit fresh
creation uses Native `thread/start` without a prompt, keeps its actual returned
SID in memory and resumes that SID. Before attaching a fresh root, the actual
Native mode must support its complete history read and persistence operation.
For Native-chosen Paginated history, the complete read materializes initial
metadata; the existing exact-session index and JSONL reader must then verify a
complete empty canonical source. Git Harness does not force a mode or create a
rollout file. Unsupported actual modes, unknown reads and mismatched sources
refuse without another creation attempt. Continue and imported/saved SID paths do not
create a replacement thread. Unknown creation is not retried. Native loads the
receiving project configuration and applies its own trust policy; Git Harness
supplies no model, provider, permission or trust override. Native may record
project trust implied by the effective receiving permissions. An existing
explicit untrusted setting or restrictive managed policy is not overwritten by
Git Harness. A warm backend must retain the requested provider environment.

A positively verified current zero-turn legacy root may resume the same saved
SID even while its shared backend retains the writer. This requires a complete
Native empty read and absent supported transcript, with unchanged empty canonical
history. It does not authorize a replacement ID or manufacture a checkpoint.
Missing, paginated or conflicting evidence remains a refusal. Eligibility is
checked again before launch; fresh replacement still requires an inactive writer.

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

Ignored `.FILENAME.runtime/` state contains short OS mutation locks, data-only
`history-origins.json` read/import locations and exact worker resource state.
Legacy owner files remain unchanged and can supply validated old read locations;
their PID/boot/generation fields do not authorize current Native actions. A read
location is not proof of liveness. Worker records retain their own actual PID,
birth, arguments and boot checks to prevent signaling unrelated processes.
New private files/directories have owner-only permissions. Do not force-add
runtime files. Descriptor/history tracking is opt-in; this CLI does not commit
or push. History may contain private code or credentials, and Git retains deleted
data. Diagnostics use the target directory's `diagnostics.log`; logging failure
does not veto startup.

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
