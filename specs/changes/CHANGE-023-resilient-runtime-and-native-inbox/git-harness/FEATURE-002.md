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

Keep one UTF-8 JSON registration per selected target. Preserve public agent_id, harness, per-harness session_id, optional endpoints/tmux and saved trigger configuration. Retain previously used native IDs. Publish the harness/current selection after actual native startup/discovery; saved addressing is not liveness. A new registration generates the existing unique-namer logical ID once. Preserve it across restarts, harness changes, native clear/fork/root switches and reboots. Do not rotate it to mark execution or silently repair malformed configuration. An intentionally fresh descriptor gets a new logical ID.

Remove duplicated Git Harness session ownership/activation bookkeeping: no owners.json, persisted private generations/epochs, activation/launch-exit receipts, predecessor digests or renamed substitute ledger. Discover live native sessions through supported adapter metadata/APIs and normal OS observations; keep the current command's captured process/connection association in memory. Stored endpoints are hints to refresh, not proof of a live process. Native registries/locks remain native-owned; do not reimplement them as Git Harness lifetime admission.

Preserve minimum durable native read origins and import-prefix mapping required to find and validate saved conversations under FEATURE-005. Such conversation metadata is not process authority and must not depend on the writer still running or a previous clean exit. Reconstruct it from existing valid bindings/native metadata where possible. Read old state only to preserve needed conversation information; never move all old owner fields into agent.json, a checkpoint, new file or service. Do not discard old state that is the only recoverable copy of history/import identity before conversion succeeds. No user manual edit/reset is required.

Atomic descriptor saves and short publication locks protect against lost updates. Do not hold a session-long Git Harness launch lease or block ordinary startup because stale/absent/foreign-boot records exist. Different machines' copied endpoints do not identify a local recipient. Keep portable history and native transcripts unchanged; no Git history rewrite, migration CLI, registry or credential storage. Verify legacy descriptors/history, copied configuration, previous-boot data, interrupted publication and stable logical identity.

## R3 - init

Discover the actual native SID, process/launch directory/profile and endpoints through the configured hook/plugin, native metadata/API or explicit arguments. Bind them to the canonical selected target; never borrow unrelated caller endpoints. A read-only observation or explicit saved SID can record addressing metadata without claiming a live session. Missing live recipient evidence remains unknown for check/message, not proof that a chosen future launch is prohibited.

Keep callbacks lightweight and tied to their actual current native process/SID/connection. Refresh registration only if native discovery confirms that selection; a late callback from an old view cannot select itself again after another managed launch became current. Do not solve callback ordering by reintroducing a persisted epoch/receipt ledger. Capture exact created worker record IDs/handles for cleanup; old callbacks never look up today's workers by logical agent label and stop them. Same-process A-to-B-to-A must remain safe under current native selection and exact resource association. Returning to an old SID does not revive an old callback's cleanup handles.

Managed launch makes the successfully started selection current after the explicit run decision. Direct configured native startup still registers normally; preserve normal trust and user configuration. A direct conflicting live selection is reported/handled consistently with R4 rather than silently killing another client. Repeated observations are idempotent and preserve stable agent_id. Preserve native root/descendant rules in the owning adapter; child/subagent views do not arbitrarily replace a selected root. Keep necessary historical read locations separately from live action selection.

Use short atomic publication with current-selection revalidation; no previous-shutdown receipt or nonce exchange. Native process replacement or endpoint disagreement prevents only the unsafe action. Native discovery failure does not delete a descriptor/history or create authority for an unrelated PID.

## R4 - run

Bare git-harness, root --harness H and run use the same workflow. Select explicit H first, otherwise saved registration harness. With neither, ask an interactive user to choose among supported harnesses. Noninteractive missing selection returns a short argument error; do not guess from installed clients or start an empty agent silently. --print is read-only and does not prompt, enable history, initialize a client or write diagnostic state.

Observe actual live native sessions for the selected target. A positively matched running session produces one short continue/cancel prompt. Cancel leaves selection/history/client unchanged. Continue starts/resumes/attaches using the requested client's supported native mode; the new Git Harness selection becomes the sole message/common-history target. Do not force a fresh SID/fork, bypass native writer refusal or invent synchronized views. Noninteractive actual-live conflicts return a short error rather than unattended takeover. Old/absent/unverifiable ownership or reboot evidence is not a permanent Git Harness launch veto; do not equate it with a confirmed live session.

Use native shared-view attachment where supported. Independent same-file writers can have native branch/data-loss limitations; disclose a concrete known risk in the live-session choice, preserve native bytes and never advertise merged context. An explicit independent conversation/fork is different from resume; do not silently substitute it. Preserve the older client without stopping/resetting it. For shared views of one native conversation, new messages naturally modify the common native conversation; preservation does not promise an immutable transcript for the older view.

After the choice, ensure only the selected harness's local integrations with the same idempotent config operation. Preserve trust, model/profile, user entries and unrelated clients. Enable common history and automatically recover valid pending saves/catch up supported persisted prior source records independently of old process proofs. Use up-to-date native resume/attachment when valid; materialize portable context only when needed and through the receiving profile. If latest source data cannot be read but a valid saved snapshot exists, offer a short explicit saved-history continuation choice; never claim it is current or discard the unavailable source. Noninteractive callers get a short error rather than hidden context loss. Corrupt portable history is not empty history.

Launch with native stdin/stdout/stderr, ordinary interactive workflow and user's model choice. Strip unrelated inherited identity selection; pass canonical registration_path separately from cwd. No manufactured model prompt or ACP/headless replacement. Ordinary run does not manage tmux layout; FEATURE-013 may create a real tmux window for this same workflow.

The managed parent runs one incremental history checkpoint every5s under FEATURE-005 while waiting normally for its native frontend. No total interactive deadline, busy polling, detached Keeper or per-turn proxy. Final checkpoint/cleanup is best effort on all observable exits; missed hooks or parent death are recovered on the next invocation. Preserve nonzero native exit status; report actual required wrapper/history failure briefly when native exits0. A zero-turn session is valid.

Closing a shared frontend detaches; Git Harness must not unconditionally cancel its SID or stop a shared backend. Stop only exclusively created resources no other native view uses, through supported native lifecycle. Capture actual owned worker handles/record IDs; cleanup those without adopting a successor. Saved definitions restore once for the latest selection under FEATURE-006 R7; no restoration from stale callbacks or periodic history ticks.

## R5 - check and stop

Check does not modify files. Report saved-trigger names/kinds and observed running/not-running/unknown status separately from runtime PID records, including malformed-definition errors without fabricating native availability. Preserve agent_id, harness, session_id, available (true/false/null), status (idle/busy/waiting/offline/unknown), transports, watchers, timers and history status in the existing JSON report. Default human output states availability/activity, useful trigger/history summaries and required safe action under FEATURE-001 R3; adapter/native IDs, transport and absolute descriptor/proof details move to existing --verbose. Do not suppress unknown, malformed definitions or meaningful worker selectors/counts. Probe without starting services or inference. Existence of transcript or pane alone is not proof of liveness. `stop` stops trigger processes, not the harness. Without --gc, default stops all triggers for the target; selectors restrict by ID or exact name (all matching names); reject ambiguous ID prefixes. If selectors are supplied, do not clean unrelated session endpoints. Hooks use their actual selected native association and captured exact worker IDs to prevent delayed cleanup of another view. Preserve the registration file, saved trigger definitions, all native IDs and history. Full stop may remove obsolete runtime endpoints only if verified obsolete; never delete active sockets needed by the running harness. Repeated stop is safe. Recheck ownership before signaling or publishing. Serialize mutations and trigger registration to prevent stop/start races. Return failure if a verified worker cannot stop within timeout; preserve its record.

When a frontend ends but a native backend can survive, check MUST use current native adapter observations instead of treating frontend death as backend/session inactivity. Report an exact active backend as busy and unverifiable activity as unknown, with an actionable reason; never grant safe queue/terminal delivery solely from backend activity. Preserve read-only behavior and ordinary guard checks. Copied/foreign descriptors without verified local bindings do not authorize remote probing or adoption.

Manual `stop --gc` collects orphan watchers/timers across current-user processes. Without explicit --target it scans recognized Git Harness workers; explicit --target restricts cleanup, including when that registration was removed. Recover targets from actual worker invocation/cwd and existing worker records; do not recursively scan the filesystem or use a central registry. A normal uv/uvx launcher is not itself a worker. Collect verified obsolete workers, ended/restarted associated native processes or removed registrations; preserve workers serving the current native selection. No ownership-generation registry is used. Apply FEATURE-004 R4 worker identity and confirmed-exit checks before signaling/removing records. Native availability is not a prerequisite for manual cleanup; missing worker evidence is reported as unknown and skipped. Preserve native harnesses, unrelated processes, agent IDs and history. Use one bounded termination budget. Print cleaned/skipped/failed counts and relevant worker IDs. Current-worker skips are successful; uncertain skips return5 and verified stop failures return1. --gc rejects hook mode and worker/owner selectors; use ordinary targeted stop for selected cleanup.

## R6 - Git

Normal continuation across computers follows FEATURE-005 R4/R5: exit the first
harness normally, commit/push the shared history, pull on another computer, then
run the chosen harness there. A restored registration selects the saved harness
when requested by the existing CLI rules and keeps its logical agent_id; its old SID, endpoints and copied descriptor are not evidence of a receiving-machine runtime. Discover and publish the receiving local native selection without a copied process/ownership claim. Do not probe or resume the remote
source solely because that descriptor was copied. With valid portable history
and no conflicting local runtime, create and register a new local session with
the receiving target and selected native profile. Same-checkout local resume
retains its current native selection and durable read-origin rules. Keep local process state, native origins and
publication/import recovery metadata outside tracked shared history. Never auto-commit or push.

Track history and the registration file if the user opts in; do not auto-commit or push. Ignore watchers, timers, locks, sockets and temporary files. Keep machine-local runtime state out of Git. Restored descriptors from another machine are not live registrations. Use owner-only permissions for new runtime and history files where supported. Warn that transcript data can contain private code or credentials and Git history persists deleted data.

## R7 - Persistent configuration is not runtime identity

Keep saved trigger definitions in one optional `triggers` section of the selected registration JSON, as defined by FEATURE-004 R6. Registration/reload/switch preserves that configuration independently of native session and endpoints. No PID, creation-time proof, command bootstrap, receipt, model/authentication data or active-owner authority is stored in a definition. Existing files without the section behave unchanged.

Valid --save/--remove edits MUST NOT revoke or change the current owner, break a running worker, interrupt history finalization or permit a stale callback. Separate this new mutable configuration from identity digest/equality comparisons under the existing target mutation lock. Preserve operation-critical current recipient/resource and history-continuity checks; remove obsolete generation/receipt/digest comparisons rather than retaining them as admission guards. Do not treat unknown fields as current authority. Malformed configuration is a named configuration error, never offline proof or permission to overwrite runtime state.

The registration file and definitions may be tracked by the user's existing Git workflow. Relative saved filesystem paths are interpreted from the resolved target launch directory on the receiving checkout. Copied configuration is not local process authority. Runtime worker records remain ignored under existing watchers/timers directories; do not execute their saved command arrays.
