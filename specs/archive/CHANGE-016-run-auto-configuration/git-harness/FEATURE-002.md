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

Canonicalize aliases for locking and existing-registration identity. For operations on an existing runtime, the same canonical registration file retains its exact validated captured native launch context regardless of path spelling; never infer it from retained ledger entries or repair missing proof. Missing/unprovable context remains unknown. For new runtime discovery/launch, retain the existing rules: conventional nested registrations launch from the parent of DIR, direct file targets from the file's parent. Keep predecessor runtime inspection in its captured context separate from any requested successor launch context. Reject ambiguous custom launch layouts rather than guessing. Auxiliary directories are siblings of the registration file. Long-running processes fix target path and environment at startup.

## R2 - Registration file

UTF-8 JSON object. Preserve native IDs for all previously used harnesses. Example:

```json
{
  "agent_id": "curious-fox-a82f",
  "harness": "codex",
  "codex": {"session_id": "thread-A"},
  "claude": {"session_id": "session-B"},
  "opencode": {"session_id": "ses_C", "url": "http://localhost:4096"},
  "pi": {"session_id": "session-D"},
  "tmux": {"pane_id": "%27", "socket": "/tmp/tmux-1000/default"}
}
```

Required: agent_id, harness and the selected harness object with nonempty session_id. Each used harness, including antigravity, has session_id. Optional codex.socket, claude.socket, pi.socket, opencode.url, tmux.pane_id (required if tmux object exists), tmux.socket. Omit unused objects and unavailable optional fields. `harness` is current or latest used, not a liveness flag. No top-level session_id, transport array or state.json. Store no credentials. Generate agent_id via unique-namer with animal category and four alphanumeric suffix characters; retry a detected collision. It is a registration label, not a security token. Preserve it for repeated init in the same live runtime; replace on new runtime or harness change. Use verified OS/runtime identity to distinguish resumed instances; an ownership guard must distinguish two processes even with the same native ID. A small private local ownership record or lock is permitted if necessary; do not track it in Git. Document the concrete proof and test it.

### Captured native origin

The current descriptor-keyed owners.json proof may contain a bounded
native_contexts map, with at most one saved-SID slot per harness. Each slot has
exactly target, descriptor, boot, owner, launch_directory and history_context.
Target is the canonical registration file; descriptor is the original published
Core descriptor. Derive harness SID, label and endpoints from that descriptor.
Require the slot SID to match the current descriptor's saved harness record,
and original boot/owner to agree with the captured Core binding. Store no
credentials, transcript or additional configuration fields.

Capture under the existing registration lock before descriptor publication.
Carry slots only from the previously current exact proof while their saved SIDs
still match. Never scan historical/orphan proofs to promote a SID. Preserve
existing optional activation seals, publication/rollback and old-writer checks.
Restore current cwd/context only from its exact validated proof; hydrate former
saved sessions from their validated slots, including without a history index or
after obsolete endpoints are cleared. Context cannot enroll or revive an owner,
repair a missing selected proof or authorize a stale callback. Missing,
mismatched or conflicting required context stays unknown, without caller-home
fallback. Old absent-context proofs retain their behavior; older strict binaries
need not understand the extended proof. Owner lookup, explicit stop, stop --gc
and original-receipt worker stop remain independent of optional origin validity.

## R3 - init

Discover only verified current session information from hook payload, extension, environment or explicit arguments. Never launch a harness. Do not copy the caller's environment endpoints into a different target session. Reject ambiguous discovery. Update only the selected harness record and current runtime endpoints. Preserve other native session IDs. Remove obsolete runtime endpoints. Publish atomically under a per-target mutation lock. Failed initialization leaves previous data intact. Reconcile stale PID records. Do not replace a different confirmed live session in the same target. The sole optional same-native-process activation exception follows FEATURE-003 R5: positively revoked exact predecessor, verified fresh enrollment and all old-writer/trigger guards. Missing or unknown proof retains the prohibition; activation revocation is not writer inactivity. Hook invocation uses fixed launch directory and ownership evidence, never current shell changes or a guessed session.

## R4 - run

Use saved harness if --harness is absent. If no saved session exists, require a harness and start new. For a saved session, resume it. A normal managed run enables common history automatically under the existing history lease, including an existing configured target without an index. Synchronize the applicable saved source before launch or switching and use the returned native ID. For a fresh target, prepare empty common storage without inventing a source or conversation, then let verified registration and existing lifecycle checkpoints capture the launched source. A repeated unchanged run must not duplicate portable events. Read-only --print does not enable or write history. Do not silently fall back to a new session on failure. Refuse a confirmed duplicate or uncertain live owner. Serialize launch attempts until registration or launch failure. Run interactively in target directory with inherited terminal I/O. --print prints the planned launch or migration steps without mutation. Do not manage tmux layout. First-start native hooks, extensions or the verified owning run helper call init; report missing integration. Strip unrelated inherited harness identity variables before launching another harness.

The selected canonical registration file is passed to the adapter through LaunchRequest.registration_path, separately from launch_directory. A managed startup integration must register that exact file for a Core run, including an explicit file target or configured names, rather than rediscovering the default target from cwd alone. Keep existing launch evidence/owner validation and public environment settings unchanged.

Before normal run launches a native process, ensure the selected harness's
required project integrations and managed instructions/ignore entries are
configured through the same idempotent adapter configuration workflow as config
(FEATURE-006 R1/R6). Resolve explicit --harness first; otherwise read the harness
from the selected registration using existing target/environment naming rules.
If neither exists, fail clearly before installing configuration or launching.
Do not guess from installed clients, configure all harnesses or create a fake
registration to remember selection. Invalid selected registration remains an
error under the existing rules; explicit selection is not permission to overwrite
malformed data or an unrelated live owner.

Use the resolved native launch directory as both the managed-file directory and
integration root, equivalent to config --harness H run there with default
--config-dir. An explicit --target must not configure the caller's unrelated cwd.
Keep existing target/captured-origin and successor-launch selection rules; do not
recursively configure ancestors or other agent folders. Update only necessary
Git Harness-owned entries and preserve unrelated user/native settings and normal
trust requirements. Necessary setup failure prevents native launch with a clear
existing command-scoped error. Repeated unchanged setup performs no file writes.
Do not add setup services, package/version/hash pins, native auto-trust or new
CLI/environment options. Native terminal I/O and approved quiet-warning behavior
remain unchanged.

run --print plans both required setup and existing launch/history work without
creating or editing configuration, registration, history or runtime state, granting
trust or launching a native client. Keep standalone config, its existing selection,
--config-dir and --dry-run semantics for users who only want setup.

## R5 - check and stop

Check does not modify files. Report agent_id, harness, session_id, available (true/false/null), status (idle/busy/waiting/offline/unknown), transports, watchers, timers and history status. Probe without starting services or inference. Existence of transcript or pane alone is not proof of liveness. `stop` stops trigger processes, not the harness. Without --gc, default stops all triggers for the target; selectors restrict by ID or exact name (all matching names); reject ambiguous ID prefixes. If selectors are supplied, do not clean unrelated session endpoints. Hooks use expected ownership to prevent delayed cleanup of a new runtime. Preserve the registration file, all native IDs and history. Full stop may remove obsolete runtime endpoints only if verified obsolete; never delete active sockets needed by the running harness. Repeated stop is safe. Recheck ownership before signaling or publishing. Serialize mutations and trigger registration to prevent stop/start races. Return failure if a verified worker cannot stop within timeout; preserve its record.

Manual `stop --gc` collects orphan watchers/timers across current-user processes. Without explicit --target it scans recognized Git Harness workers; explicit --target restricts cleanup, including when that registration was removed. Recover targets from actual worker invocation/cwd and existing worker records; do not recursively scan the filesystem or use a central registry. A normal uv/uvx launcher is not itself a worker. Collect workers with obsolete owner labels, ended/restarted owner processes or removed registrations; preserve current workers. Apply FEATURE-004 R4 worker identity and confirmed-exit checks before signaling/removing records. Native availability is not a prerequisite for manual cleanup; missing worker evidence is reported as unknown and skipped. Preserve native harnesses, unrelated processes, agent IDs and history. Use one bounded termination budget. Print cleaned/skipped/failed counts and relevant worker IDs. Current-worker skips are successful; uncertain skips return5 and verified stop failures return1. --gc rejects hook mode and worker/owner selectors; use ordinary targeted stop for selected cleanup.

## R6 - Git

Normal continuation across computers follows FEATURE-005 R4/R5: exit the first
harness normally, commit/push the shared history, pull on another computer, then
run the chosen harness there. A restored registration selects the saved harness
when requested by the existing CLI rules; its old SID, endpoints and agent label
are not evidence of a receiving-machine runtime. Do not probe or resume the remote
source solely because that descriptor was copied. With valid portable history
and no conflicting local runtime, create and register a new local session with
the receiving target and selected native profile. Same-checkout local resume
retains its exact local ownership rules. Keep runtime proofs, native origins and
transactions outside tracked shared history. Never auto-commit or push.

Track history and the registration file if the user opts in; do not auto-commit or push. Ignore watchers, timers, locks, sockets and temporary files. Keep local-only runtime proof out of Git. Restored descriptors from another machine are not live registrations. Use owner-only permissions for new runtime and history files where supported. Warn that transcript data can contain private code or credentials and Git history persists deleted data.
