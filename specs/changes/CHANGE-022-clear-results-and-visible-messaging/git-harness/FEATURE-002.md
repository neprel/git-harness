# Registration and lifecycle

## R1 - Target and environment

Each target folder has one registration at its configured DIR/FILE. Agent instances
use separate target folders, not several agents-*.json registrations in one folder.
Both names come from GIT_HARNESS_DIR and GIT_HARNESS_FILE with the defaults in
FEATURE-001 R6; example names are not constants. Keep explicit file targeting
and canonical aliases under the lookup rules below; no wildcard registration
search is introduced by this model.

Resolve relative --target and --from paths from the command launch directory. Default target is `.`. Both use the same bounded registration-path completion. Let DIR be the validated GIT_HARNESS_DIR value and FILE the validated GIT_HARNESS_FILE value, using the shared defaults in FEATURE-001 R6 only when unset. Use the first existing regular file: PATH itself, PATH/FILE, PATH/DIR/FILE. If the selected file is invalid, fail; do not use a lower-priority file. DIR and FILE must each be a non-empty single component other than . or ..; reject separators. Do not hardcode their default values in lookup, sender routing, native integration, worker cleanup or runtime ownership checks.

If the registration suffix is omitted and no candidate exists, complete the supplied directory path with the configured DIR/FILE rather than requiring the registration to exist before computing its path. If PATH already denotes the configured registration directory, append only FILE. An existing explicit file, a supplied configured filename, or an explicitly supplied JSON file remains a file path even if absent; do not append DIR/FILE again. Other absent inputs are directory prefixes. Do not search ancestors or arbitrary directories. Apply the same completion to an omitted/default target when target lookup is required; stop --gc without explicit --target retains its approved system-wide scope.

Examples below use configured DIR/FILE, not fixed names:

| Supplied path | Registration lookup/completion |
|---|---|
| /project/agent | existing /project/agent/FILE first, otherwise /project/agent/DIR/FILE |
| /project/agent/DIR | /project/agent/DIR/FILE |
| /project/agent/DIR/FILE | unchanged |

With the defaults only, DIR/FILE is .harness/agent.json. Overrides apply throughout the same algorithm, including a configured FILE without a .json suffix. Explicit file references remain usable independently of the caller's naming conventions.

Path completion alone creates no directories, registration, owner identity or harness process. Commands requiring a registration still fail if the completed file is missing. --from must identify a valid sender registration, without requiring a live sender. init retains its allowed creation in an existing directory or an explicit nonexisting JSON file; run may start a new harness in an existing launch directory. Completion does not authorize mkdir or automatic init during check/message.

Canonicalize aliases for locking and existing-registration identity. For operations on an existing runtime, the same canonical registration file retains its exact validated captured native launch context regardless of path spelling; do not infer a native origin from a copied remote descriptor. Missing operation-essential local context requires a clear error; positively ended ownership alone does not make a retained transcript invalid. For new runtime discovery/launch, retain the existing rules: conventional nested registrations launch from the parent of DIR, direct file targets from the file's parent. Inspect a saved local source in its captured context, separately from the requested successor launch context. Reject ambiguous custom launch layouts rather than guessing. Auxiliary directories are siblings of the registration file. Long-running processes fix target path and environment at startup.

## R2 - Registration file

Keep one UTF-8 JSON registration per selected target. Preserve the existing public
agent_id, harness, per-harness session_id and optional endpoint/tmux fields.
FEATURE-001 defines configurable directory/filename defaults. Retain previously
used native IDs; omit unavailable optional fields and remove obsolete endpoints.
The current harness field identifies the successfully registered current/latest
session, not liveness. Publish a harness change only after actual startup discovery.
Store no credentials. A new registration generates agent_id once using the existing unique-namer format. Preserve an existing valid agent_id across ordinary start/resume, process restart, harness switch and verified native conversation/root changes. It identifies the logical registered target, not a process or ownership epoch. Do not silently repair a malformed descriptor or rotate its ID to mark a runtime transition. An intentionally fresh registration without a descriptor gets a new ID; no rename/reset command is added. A deliberately copied descriptor retains its logical ID, but never supplies local runtime authority.

Store one private generation in the existing local owner proof/receipts to distinguish admitted runtimes. Keep it out of agent.json and saved trigger definitions. Rotate it on verified runtime/root transitions, including same-process A-to-B-to-A returns; reuse it for idempotent repeats of the same admitted runtime. Keep target, harness/SID, native PID/birth/boot and native association checks conjunctive. No registry, enrollment exchange or extra proof ledger is introduced. Existing descriptors/history remain readable; legacy receipts lacking a generation cannot be promoted to a successor by matching the public label alone.

Keep local process/session information and native history bindings in ignored
runtime storage beside the selected registration. Use PID, OS process creation
time and boot identity to distinguish a current process from stale or copied
state. Record only the target/launch directory, harness/SID, persistent logical label, current private generation,
endpoints and native history bindings needed for supported operations. Preserve
bindings needed to read older local sources, not just the last-used harness.
No configured old binary path, package hash or native release is owner identity.

Use one coherent local record model and the existing per-target lock. Consolidate
redundant ownership/enrollment/launch-proof ledgers; no particular number of files
or new central registry is required. Keep history publication/import recovery data
only where it prevents duplicate writes or loss. Atomic writes and recoverable
publication must leave either a coherent old state or a recognized incomplete
operation. A private generation transition must have an unambiguous atomic commit even when the public descriptor bytes are unchanged; public digest equality or file timestamps alone do not establish that commit. Preserve previous native history locators and recoverable publication ordering. A stale local record can be retired after its process is positively
ended; copied state from a different boot/machine cannot claim a live local session.
Malformed state with a possibly active local process requires a clear error,
not an automatic destructive reset.

Retain existing portable JSONL and native transcripts without rewriting them.
Read usable existing local bindings when unambiguous; obsolete enrollment seals
are not required to prove a positively ended session. No migration command,
compatibility service or rewrite of Git history is introduced. Document actual
ignored local files and their purpose. Verification: stale PID/boot, copied
registration, interrupted publication, preserved saved IDs and local resume.

## R3 - init

Discover the current native session from the configured hook/plugin, process
metadata or explicit session arguments. For live runtime registration, bind SID,
native process and actual launch directory/profile to the selected canonical
target. Do not launch a harness or borrow endpoints from another session.
Missing essential identity for that live operation fails the command clearly;
optional/unknown native fields follow FEATURE-003 R6.

Ordinary manual init with an explicitly supplied native session ID may preserve
its existing descriptor-only registration behavior when no native process can be
identified. If otherwise valid, save the descriptor and return success; while
runtime identity remains unresolved, check reports available:null/status:unknown
with exit5. This is saved addressing metadata, not a verified live runtime.
Do not invent PID/create_time/boot, callback authority or a live-owner receipt,
inherit the caller's unrelated endpoints, or bypass existing live/uncertain
registration replacement guards. Hooks and managed startup still require actual
native process/session identity; a saved SID alone does not authorize live worker
publication, cleanup or message submission.

Under the target lock, preserve a confirmed different live owner and serialize
registration with trigger creation/stop. A positively observed native conversation/
root transition in that same native process is the explicit exception, not an
arbitrary manual claim to replace a live session. Repeated init for the same admitted process/SID, including reload, retains both the logical agent_id and private generation while updating current endpoints. A new process, different harness, different verified conversation/root SID or verified return to an older root retires the prior private owner generation and its original workers, then admits a fresh private generation. The public agent_id stays unchanged. This includes same-process Claude clear/fork and Pi session switches; returning to a previous SID does not revive an earlier generation.
Retire only the original workers; do not signal the native session or unrelated
processes. Observe and serialize the transition rather than reconstructing it
from an arbitrary SID argument. Preserve local history bindings for old sources;
UI selection change alone does not establish native writer inactivity.

OpenCode descendant views retain the verified root SID/current private generation; unrelated child sessions never replace the registered root. Capture the original private generation, process and SID before asynchronous cleanup. A stale callback cannot update a successor or stop its workers even when public agent_id, PID/birth and SID match an earlier activation again.

Publish validated registration/local state atomically with recoverable ordering.
Use the configured target and startup environment fixed by the launcher; do not
rediscover a default path from a later shell cwd. Retire positively ended local
runtime entries rather than requiring historical enrollment/challenge receipts.
Reconcile stale worker records without signaling unrelated or reused PIDs.

## R4 - run

Select explicit --harness first; otherwise use the selected registration's saved
harness. If neither exists, return a clear error. Do not guess from installed
clients. Ensure only that harness's integrations at the actual launch directory
through the same idempotent configuration operation as config; preserve native
consent and unrelated settings. Keep config as setup-only/dry-run. Invalid
configuration or failed setup prevents launch. --print describes setup/history/
launch steps without writes, native initialization or enabling history.

Enable common history by default and checkpoint the inactive saved local source
before resume or switch. Reuse an up-to-date local session; otherwise import the
portable conversation as a new native session. A portable snapshot without a
local binding uses the receiving home/profile, not remote paths or process proof.
Never silently discard canonical context or replace a genuinely active session.
Serialize concurrent launch attempts with the existing target lock/local launch
state. Stale positively ended state must not permanently block a subsequent run.
Unknown actual local activity remains a command-scoped uncertainty error.

Launch interactively with native stdin/stdout/stderr and the user's configuration
and model choice. Preserve the native UI workflow, startup and progress display;
no model prompt may be manufactured for registration. Strip unrelated inherited
harness identity variables. Pass canonical registration_path separately from cwd
to the adapter. Ordinary CLI run does not manage tmux layout; FEATURE-013 explicitly permits its MCP frontend to create a new owned tmux window that runs this same command. Do not copy owner profiles or start a second
conversation to simulate attachment to an existing TUI.

The foreground wrapper may perform setup, lightweight registration and final
sync/worker cleanup; it must not proxy every user turn or busy-poll a registered
session. Wait for native child termination with ordinary process waiting and
normal signal handling. Native interactive lifetime has no total deadline.
Capture the original owner for finalization; attempt worker cleanup even when
sync fails. Return the native exit status when nonzero; preserve clear wrapper
errors when native exit succeeds but required finalization fails. An empty
zero-turn session is a valid exit and must not invent or require conversation.

Saved definitions restore once after fresh managed registration under FEATURE-006 R7, outside native hooks and without endpoint/model readiness prerequisites. Empty saved configuration keeps the ordinary blocking wait; preview starts no workers.

## R5 - check and stop

Check does not modify files. Report saved-trigger names/kinds and observed running/not-running/unknown status separately from runtime PID records, including malformed-definition errors without fabricating native availability. Preserve agent_id, harness, session_id, available (true/false/null), status (idle/busy/waiting/offline/unknown), transports, watchers, timers and history status in the existing JSON report. Default human output states availability/activity, useful trigger/history summaries and required safe action under FEATURE-001 R3; adapter/native IDs, transport and absolute descriptor/proof details move to existing --verbose. Do not suppress unknown, malformed definitions or meaningful worker selectors/counts. Probe without starting services or inference. Existence of transcript or pane alone is not proof of liveness. `stop` stops trigger processes, not the harness. Without --gc, default stops all triggers for the target; selectors restrict by ID or exact name (all matching names); reject ambiguous ID prefixes. If selectors are supplied, do not clean unrelated session endpoints. Hooks use expected ownership to prevent delayed cleanup of a new runtime. Preserve the registration file, saved trigger definitions, all native IDs and history. Full stop may remove obsolete runtime endpoints only if verified obsolete; never delete active sockets needed by the running harness. Repeated stop is safe. Recheck ownership before signaling or publishing. Serialize mutations and trigger registration to prevent stop/start races. Return failure if a verified worker cannot stop within timeout; preserve its record.

When a captured foreground has ended but its native backend can survive, check MUST use the validated owning adapter observation instead of treating foreground death as writer inactivity. Report an exact active backend as busy and unverifiable activity as unknown, with an actionable reason; never grant safe queue/terminal delivery solely from backend activity. Preserve read-only behavior and ordinary guard checks. Copied/foreign descriptors without verified local bindings do not authorize remote probing or adoption.

Manual `stop --gc` collects orphan watchers/timers across current-user processes. Without explicit --target it scans recognized Git Harness workers; explicit --target restricts cleanup, including when that registration was removed. Recover targets from actual worker invocation/cwd and existing worker records; do not recursively scan the filesystem or use a central registry. A normal uv/uvx launcher is not itself a worker. Collect workers with obsolete private owner generations, ended/restarted owner processes or removed registrations; preserve current workers. Apply FEATURE-004 R4 worker identity and confirmed-exit checks before signaling/removing records. Native availability is not a prerequisite for manual cleanup; missing worker evidence is reported as unknown and skipped. Preserve native harnesses, unrelated processes, agent IDs and history. Use one bounded termination budget. Print cleaned/skipped/failed counts and relevant worker IDs. Current-worker skips are successful; uncertain skips return5 and verified stop failures return1. --gc rejects hook mode and worker/owner selectors; use ordinary targeted stop for selected cleanup.

## R6 - Git

Normal continuation across computers follows FEATURE-005 R4/R5: exit the first
harness normally, commit/push the shared history, pull on another computer, then
run the chosen harness there. A restored registration selects the saved harness
when requested by the existing CLI rules and keeps its logical agent_id; its old SID, endpoints and copied descriptor are not evidence of a receiving-machine runtime. Admit a fresh local private generation only after the existing receiving checks. Do not probe or resume the remote
source solely because that descriptor was copied. With valid portable history
and no conflicting local runtime, create and register a new local session with
the receiving target and selected native profile. Same-checkout local resume
retains its exact local ownership rules. Keep local process state, native origins and
publication/import recovery metadata outside tracked shared history. Never auto-commit or push.

Track history and the registration file if the user opts in; do not auto-commit or push. Ignore watchers, timers, locks, sockets and temporary files. Keep machine-local runtime state out of Git. Restored descriptors from another machine are not live registrations. Use owner-only permissions for new runtime and history files where supported. Warn that transcript data can contain private code or credentials and Git history persists deleted data.

## R7 - Persistent configuration is not runtime identity

Keep saved trigger definitions in one optional `triggers` section of the selected registration JSON, as defined by FEATURE-004 R6. Registration/reload/switch preserves that configuration independently of native session and endpoints. No PID, creation-time proof, command bootstrap, receipt, model/authentication data or active-owner authority is stored in a definition. Existing files without the section behave unchanged.

Valid --save/--remove edits MUST NOT revoke or change the current owner, break a running worker, interrupt history finalization or permit a stale callback. Separate this new mutable configuration from identity digest/equality comparisons under the existing target mutation lock. Keep every pre-existing identity/endpoint/context comparison effective; do not broadly remove old guards or trust arbitrary unknown fields. Malformed configuration is a named configuration error, never offline proof or permission to overwrite runtime state.

The registration file and definitions may be tracked by the user's existing Git workflow. Relative saved filesystem paths are interpreted from the resolved target launch directory on the receiving checkout. Copied configuration is not local process authority. Runtime worker records remain ignored under existing watchers/timers directories; do not execute their saved command arrays.
