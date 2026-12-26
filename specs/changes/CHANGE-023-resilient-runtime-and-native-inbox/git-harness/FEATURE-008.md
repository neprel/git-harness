# Claude Code integration

## R1 - Native integration

Run the ordinary interactive Claude child in the selected directory/profile and
canonical registration target. Use Native resume/attachment for the requested SID
after the FEATURE-003 advisory; no automatic fork, duplicate-start veto based on
old proof files or silent conversation replacement. Explain the documented risk
of independent foreground processes writing the same transcript. Existing native launch/resume modes remain; no new background/shared attachment implementation is required. Common-history merge does not synchronize native in-memory contexts. An independent fork is an explicit user choice.

Use lightweight hooks/native metadata for actual SID/process/cwd/profile and the
selected target, with current in-process launch association where managed. Missing
optional native fields follow FEATURE-003 R6; an actual current session/process
mismatch remains an action error. Keep the accepted rare clock-rollback plus
PID-reuse limitation explicit. Do not hash the Native binary, parse raw process
tables through custom ctypes, repeatedly attest fixed parent argv or persist a
replacement ownership/generation/receipt ledger. Publish the actual Claude session
without a generated discovery prompt. Stale/previous-boot metadata cannot leave
permanent startup conflicts or keep agent.json attributed to another harness.

Replace owned development Channels delivery with Claude's native Inbox Socket.
Discover the exact selected session's Native endpoint from supported hooks/metadata,
including default/custom profile and nested-directory scope. Do not scan unrelated
profiles or treat socket-path existence as sufficient current-session association.
Use a small standard-library framed sender for the supported Native user-message
interface, without Channels feature flags, MCP delivery helper or extra service.
Preserve exact user text/from routing without spoofing Native peer/permission class,
borrowing the recipient's token or inventing an acknowledgement/receipt broker.
A completed supported submission follows FEATURE-003/common short output; it does
not establish model completion or require an additional acknowledgement. Known refusal/unavailability and partial/unknown
write remain distinct errors with no automatic retry. Respect Native inbound
accept/hold/refuse, authentication and permission policies; unsupported modes get a
short scoped result. Do not silently enable policies, approve trust or require a
Native feature override merely to make delivery work.

On configuration/managed setup, remove only positively recognized Git Harness-owned
legacy development-Channel argv selection, stdio helper declaration and bridge
resources. Preserve unrelated MCP servers, callbacks, hooks, user configuration,
Native trust decisions and unknown/customized entries. Do not move/override the
user's profile. Keep the distinct general git-harness-tools MCP integration and
lightweight SessionStart/SessionEnd callbacks; no Channels helper is retained as an
inert server solely for this superseded delivery mode. Report unrecognized cleanup
conflicts concisely instead of deleting user data. Verify selective/idempotent merge
and actual default/custom/nested discovery.

Never use composer/screen/geometry matching, terminal emulation, paste/Enter or
shared tmux for Claude delivery/readiness. Do not launch headless Claude or a
replacement agent to deliver a message. No terminal draft/partial-input guarantee
is inferred from the Inbox interface. Future no-native-SEND terminal safeguards
remain in FEATURE-003 R3 and do not apply as a built-in fallback.

Hooks perform lightweight registration/actual-worker cleanup, not bulk history.
The managed parent synchronizes under FEATURE-005 R5, retaining its captured source
read context for final collection even after process death or detach. Attempt
original-worker cleanup even if collection fails; never clean a successor's workers.
A superseded parent follows the common current-selection sync guard and does not
adopt or publish on behalf of the newer selection.
Native clear/fork/root changes update the selected session through actual Native
events; delayed old callbacks cannot adopt the newest selection. Cleanup must preserve other sessions and resources outside the captured managed launch. Preserve visible
Native failure/zero-turn/normal-exit semantics without an exit-proof ledger.

Read/write Native JSONL with owning codecs. Preserve completed supported turns,
literal Native message content, branch/compaction/loss semantics, event identity/time ordering and no-duplicate import behavior under FEATURE-005. Durable reads use saved
source/profile context, not old process liveness/owner proof. An appended import contributes only new native events, not another copy of its imported context. Actual
writers and changed required imported content still prevent unsafe mutation;
missing source is a scoped history limitation, not permission to rewrite Native
history or block an unrelated requested launch forever.

Reference: [official cross-session messaging](https://code.claude.com/docs/en/cross-session-messaging).
Protocol/version limits must be documented and qualified; an empty socket response
is not an acknowledgement. No new dependency or transport framework is required.

## R2 - Acceptance

Verify latest Claude on Linux Docker and hosted macOS with private generated
profiles and local mock APIs. Record actual client/OS/mode identities; no release
allowlist in product code/docs. Preserve archived evidence.

Cover managed fresh/resumed and direct configured launch with Channels absent and
feature fetching disabled where supported: current Claude registration, first/later
turns, Inbox submission, actual receiving turn, prior context, idle/busy behavior,
normal/zero-turn exit and subsequent different-harness continuation. Independently
verify complete submission status versus receiving/model completion. Cover missing,
stale, foreign, refused/held/unavailable and partial-write outcomes without retry or
terminal fallback; do not invent policy/receipt guarantees from mock socket EOF.
Verify no capture/paste/Enter on every delivery outcome. Actual Native permission
behavior is not proved by synthetic fixtures alone.

Verify exact Native envelope/history behavior through portable export/import,
prior-context loading, completed mocked reply, appended suffix/no duplicates,
scheduled/final collection and actual-worker cleanup. Cover stale callback/current
selection isolation, cold read after killed process, inactive grown imports, real
writer conflict, changed prefix and legacy owned-Channel cleanup preserving user
MCP/hooks/profile settings. Native same-SID concurrency limitations remain truthful; common-history merging does not promise native shared execution. Historical failures
remain evidence, not retroactive claims of repair.

## R3 - Package boundary

Implement the common Harness interface in harnesses/claude/adapter.py. Keep native discovery, probe, launch, delivery, history read/write and configuration inside this package. Construct managed hook entries as Python dictionaries in the adapter. Merge them into the user's settings.json; do not package a JSON template. Keep any necessary executable helper resources in the same package. Use the common portable event model. Do not modify the common services to handle this harness. Test the configure method from an installed wheel. Verify that it preserves unrelated user settings and hooks at the native path specified above.
