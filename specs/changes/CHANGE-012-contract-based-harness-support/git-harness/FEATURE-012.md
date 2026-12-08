# Antigravity CLI integration

Current requirements synchronized from owner-approved CHANGE-010 after
independent TASK-026 acceptance (2026-12-01). Current support follows the required native interfaces and configured modes
below, without an application-release or CI artifact allowlist. Related integration and release gates
are independently accepted through TASK-015, TASK-028 and TASK-016; CHANGE-010
is archived after the 1.0.0 publication.

## R1 - Interactive sessions and identity

Add harness name `antigravity` for Google Antigravity CLI, executable `agy`.
Use the common Harness interface and all existing commands. The primary target
is an ALREADY RUNNING native interactive TUI in a tmux pane or ordinary terminal
window, including a user-launched `agy` after normal integration configuration.
Git Harness registers and communicates with that conversation. `run` remains an
optional common launch/resume convenience, not a substitute for existing-session
integration. Do not start a second agent to implement check or message.

Discover the real conversation ID, native process/birth, workspace and profile
from verified native integration or metadata. Map the native conversation ID to
the common session_id. Preserve exact configured GIT_HARNESS_DIR/FILE selection:
one registration per target folder, explicit canonical file and alias handling.
Capture native origin independently of a later caller's home/cwd. A recent-session
cache, transcript existence or pane existence alone is not current-owner proof.

The documented exact-ID resume form is `agy --conversation ID`; validate it on
the latest published release. Do not use `--continue` to select an explicitly requested
saved ID, because it selects the most recent workspace conversation. Test fresh
startup, exact-ID resume, fork, clear, rewind/compaction and actual process exit;
record which native events change identity or only change the current turn.
[Official CLI reference](https://antigravity.google/docs/cli/reference/),
[resume guide](https://antigravity.google/docs/cli/commands/resume).

## R2 - Lifecycle and configuration

Use the documented native command hooks where verified. Current official CLI
documentation lists workspace `.agents/hooks.json` and global
`~/.gemini/config/hooks.json`; CLI settings.json is not the hook location.
Generate managed definitions in Python and selectively merge the actual native
schema, preserving user settings/hooks. Verify configuration discovery in regular
and nested launch directories. Honor verified native profile/path overrides;
document defaults without inventing environment variables.

Native hook fields include conversationId, workspacePaths and transcriptPath.
Validate their association with the real session and selected workspace rather
than assuming a single workspace. SessionStart and Stop are documented, but Stop
means the execution loop stops; it is NOT established as a process/session-exit
event. Verify resume/switch/exit timing against the actual native events before assigning cleanup
authority. [Official hooks](https://antigravity.google/docs/hooks).

Register without a model prompt or inference manufactured for discovery.
Automatic cleanup must carry its immutable original owner/source; a delayed or
unpaired event cannot adopt the current descriptor. Final checkpoint is best
effort and worker stop must still be attempted on an authorized session shutdown.
Keep existing manual stop/--gc semantics. Optional activation ownership is not
mandatory; use existing conservative rules where native switching is unproved.

Owner clarification (2026-12-01): ordinary user-launched `agy` without
watcher/timer workers uses best-effort enabled-history checkpoints after verified
completed fully-idle turns, as specified in FEATURE-006 R3. No separate exit-time
checkpoint is required for that mode; an incomplete abruptly closed turn may be
absent from portable history. Stop is never End and must not stop live workers.
Preserve captured original-owner/source guards and existing run/worker exit
finalizers. No new background observer process is needed.

## R3 - Delivery to the open TUI

Implement delivery into the registered existing conversation, with exact text,
Unicode/multiline and --from handling through the common delivery layer. Prefer
a source-verified local native mechanism that reaches that actual TUI. Verify
admission, idle wake and busy behavior. An accepted response is not proof of
inference; possible admission followed by lost confirmation remains uncertain
without retry or fallback.

Use the shared safe tmux transport ONLY as fallback after definite native
non-delivery, when the actual recipient is in tmux and the
existing prompt/owner/exact-input checks are satisfied. Paste must be followed
by a separate verified Enter. Tmux is not a prerequisite for the whole adapter:
the ordinary-terminal case needs a verified local existing-session delivery
mechanism. If that mechanism is absent, report the concrete gap before changing
the requested workflow; do not claim full support from tmux evidence alone.

ACP mode, a headless invocation, an SDK-created replacement agent or a newly
launched conversation does not satisfy this existing-TUI requirement. No sender
model calls, permission bypass, generic daemon, broker or replacement UI is
authorized. Do not guess an undocumented socket or equate a native agent tool
named send_message with an external control interface.

## R4 - History and native continuation

Honor the user's model selection for the receiving `agy` launch. Do not add
model selection/configuration to portable history or restore the source model.
If native executor metadata requires model fields, initialize them locally
from the receiving launch's selected model. A previous receiving conversation
may not override a changed launch selection. No artificial model turn is a
product prerequisite for importing context.

Implement read_history/write_history using FEATURE-005's portable model,
transactions, provenance, loss counters, prefix/cursor validation and captured
opaque context. Adapt applicable session-migrate source/ideas with notices; no
runtime dependency. Preserve ordered user/assistant content and supported linked
tools/images/compaction, reporting actual omissions. Never overwrite live or
existing native history.

Verify the complete native resume state and supported import/export mechanism.
Hook transcriptPath points to a documented transcript log; copying or appending
that log alone is not proof that `agy` will load the imported model context.
Workspace cache entries are selection metadata, not history or writer authority.
Materialize a new native conversation, verify common admission/readback/reuse and
uncertain recovery, then prove that ordinary receiving `agy` loads prior context
and completes a new turn. Preserve original native bytes and canonical prefix.
Check actual known native/Core writer references; no global census is required.

Do not assume the App's documented conversation-import UI is a general portable
history importer. Any unavailable native format/API or additional interface
needed to implement this contract must be reported before scope expansion.

## R5 - Package and verification

Put adapter.py, native history/configuration/transport helpers and managed
resources in works/src/git_harness/harnesses/antigravity/. Use existing common
interfaces, registry and transports; add only the required generic harness name
and session-schema data. Do not add Antigravity branches to common services,
copy another adapter's native logic there, or add runtime dependencies without
separate approval. No JSON hook/settings template is shipped.

Use the latest published official CLI and record actual release/profile/format
evidence in technical reports, retaining normal download integrity. Do not gate
runtime support on a preselected binary hash/size or CI architecture.
Start native verification in isolated Linux Docker with generated private state
and fixed local mock endpoints. Preserve existing user instances/settings and
normal native consent. No real subscriptions, inference credits or credentials
are used. Verify the native protocol and mockability before claiming coverage;
extend test-only mocks only as required by the actual client.

Acceptance must demonstrate:

- Actual user-launched existing TUI registration, check and delivery in tmux and
  the ordinary-terminal workflow; restart/changed-ID/unknown cases are truthful.
- Installed configure/prime/run/init/message/--from, watcher/timer, sync, stop and
  stop --gc composition as applicable, including regular/nested targets and
  configured DIR/FILE overrides without changing unrelated user configuration.
- Exact-ID resume; stale callback refusal; busy/partial-input/approval behavior
  with unsafe terminal refusal while preserving verified safe native queuing;
  possible admission without automatic resend; original-owner worker cleanup.
- Portable and native history export/import, same-candidate recovery/reuse,
  receiving prior context/new completed turn and exact prefix preservation.
- Current-runtime reusable acceptance tests and normal portable/build/package
  checks with actual tested release/platform/mode recorded in technical reports. Unsupported
  interfaces are explicit limitations, not substitutes for the requested parity.

TASK-026 owns this adapter's direct acceptance. TASK-015 owns all twenty synthetic
Core/owning-codec combinations, including eight Antigravity directions, reuse of
valid per-adapter native evidence and the one all-five native cycle under
FEATURE-005 R6 / FEATURE-011 R7. This does not require twenty native pair runs.
TASK-018 owns hosted gates; no hosted/platform/native-route claim follows from
documentation or a synthetic pass.


## R6 - Verified support boundary

TASK-026 and TASK-028 retain historical native evidence for Linux and macOS.
Current acceptance uses the latest published release; the following history and
ownership limitations remain applicable independently of release numbering.
Use selective local session settings via the verified `--settings PATH` form
and the actual launch directory's managed Stop hook; preserve HOME settings
and unrelated status commands/hooks. Configure each actual nested launch cwd.
The native TUI publishes an empty conversation ID until a natural user turn;
registration waits for that real ID without manufacturing a discovery prompt.
An initial unpaired Stop may precede registration and cannot authorize a
checkpoint. Its context may stay Native-only until manual sync or a later paired
turn, even after clean exit. Registration alone does not backfill that turn.

Enabled-history direct no-worker checkpoints use the original registration
receipt and verified completed Stop/newer same-generation idle status through
the existing callback. A registered missed checkpoint was observed with its cause
unresolved, as well as successful regular/nested automatic append and normal exit.
Keep this best effort; do not promise every completed turn is checkpointed.
Manual sync or a later valid paired turn can recover the retained native suffix.
Owned-run and existing-worker exit finalizers retain their original authority.

Native primary delivery and shared tmux fallback are qualified separately.
Verified fallback covers the captured 120x40 blue Gemini 3.1 Pro (Low) composer;
unknown layouts refuse. Do not infer readiness from idle alone. Current default
native model serialization omits assistant images from receiving model context;
retain their stored bytes and report the actual loss. Supported user/tool images,
linked tools/errors and compatible summaries have native continuation evidence.
Strict cold saved-history preview is conservatively unsupported without writes.
In the verified background native-delivery mode, displayed replies can be absent
from Native's persisted history even after normal exit. The captured-origin,
full-prefix SQLite/WAL reader exports all available persisted events and reports
its actual losses; no skipped readable source was found in that inspected path.
Do not infer persisted events from TUI output, fabricate missing records or claim
all displayed context survives a later transfer. Verify complete actual Native/
Core equality, prefix, order, provenance, event identity and loss accounting;
a fixed number of model requests does not establish a persisted event count.

Clear/fork/exact-ID same-process resume withdraw old generations. Selected rewind
has qualified UI effects and conservative unknown status; no stable final identity
or stored history cut is claimed. Automatic native compaction identity is
unverified; compatible-summary continuation is distinct evidence. Preserve
unknown/refusal and exact-prefix rules. Other platforms, full route integration
and hosted/release support are not established by adapter acceptance.
