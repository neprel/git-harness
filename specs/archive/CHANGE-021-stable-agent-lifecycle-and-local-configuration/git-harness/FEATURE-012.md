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

Keep selectively merged local Antigravity settings/status command and verified
workspace .agents/hooks.json integration, honoring native profile discovery and
unrelated user settings/delegates. Configure actual nested launch directories.
Direct callback invocations follow FEATURE-006; no inline attestation or native
binary hash gate. Preserve normal native trust and existing public path settings.

Use lightweight native status/hook session/process data to register the selected
conversation. Empty native conversation IDs before a natural user turn must not
trigger an artificial prompt; report pending/unavailable until actual identity
is published. When it becomes available, register the actual Antigravity harness,
with the persistent logical agent_id and a verified current private generation under FEATURE-002, not a predecessor's runtime association. Do not perform indefinite 20/100Hz observation loops
or heavy hashing in status-line callbacks.

SessionStart, turn-end Stop and actual native exit are distinct. A turn-end Stop
never terminates current workers. Capture original process/SID/private generation for cleanup;
late callbacks do not borrow a successor. Managed foreground run waits normally
for native exit, then checkpoints retained native history and stops its original
workers under FEATURE-005. Direct-native history uses the explicit-sync/next-run
rule and any existing small enabled-history completed-turn checkpoint that does
not disrupt the TUI. No separate background observer or fictional exit callback.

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

Use the common portable conversation model, rotation, source/event provenance,
projection/cursor validation and reported losses. Keep native SQLite/WAL and
receiving-session materialization in this adapter; never overwrite an existing
native conversation. Adapt session-migrate approaches with license notices;
do not invoke it at runtime. Hook transcriptPath/cache metadata alone is not
proof the receiving model loaded prior context.

Honor receiving user model/profile selection. No model configuration or absolute
native origin belongs in portable history. Initialize any required executor
metadata locally from the receiving launch. Verify native import/readback/reuse,
actual prior context plus one new mocked turn, and re-exported suffix without
duplicating the imported prefix. Inactive normal suffix growth is valid new
history; actual branch/prefix mismatch is a conflict. Inspect genuine local
process/session activity separately from transcript byte length.

Preserve actual native persistence limits: displayed replies can be absent from
stored history in a native delivery mode. Export what Native persisted, report
omissions and retain source bytes; never fabricate context from a TUI screenshot
or infer stored count from the number of model requests. A fresh provider/model
selection must not be overwritten by imported source configuration.

## R5 - Package and verification

Keep native configuration, history, process observation and transport code in
harnesses/antigravity. Use common interfaces, registry, local state and shared
tmux fallback; no special Antigravity branches in Core or new dependency without
owner approval. Package native resources, not JSON hook/settings templates.

Verify latest official CLI in isolated Linux Docker and hosted macOS with private
profiles, normal consent and fixed local provider responses. No host native
invocation, real credentials or paid inference. Test configured ordinary TUI and
managed run, current registration, actual native-primary delivery and separately
safe tmux fallback, exact-ID resume, pending empty-ID behavior, stale callbacks,
normal/abrupt exit cleanup, nested names/profiles and installed CLI composition.

Verify portable/native import/export, actual receiving prior context/new turn,
correct suffix/prefix/provenance/losses and no-op. Reuse per-adapter evidence and
the shared five-switch cycle under FEATURE-005/011; do not add universal native
pairs. Unsupported ordinary-window delivery, cold read-only preview or native
format behavior is reported as an explicit limitation, not fabricated support.
A new support reduction requires owner approval before release.

## R6 - Verified support boundary

TASK-026/028 and archived CHANGE-010 retain original historical evidence. Their
native version/platform/prompt captures are observations, not runtime gates.
Acceptance for this release must cover changed code/modes through FEATURE-011.
A known historical composer layout does not establish safe input for all models
or terminal sizes. Native primary delivery and tmux fallback remain separate
claims. Preserve actual assistant-image/summary/tool persistence limitations and
loss accounting rather than advertising lossless transfer.

Clear/fork/resume/rewind/compaction must use actual supported native identity and
history continuity. Unknown events remain a clear unknown/conflict for the
requested operation; do not assign current identity from an unrelated cache or
use an old whole-file import seal as current-process liveness. No regression in
same-session worker cleanup or ordinary configured TUI behavior is implied by
simplifying the internal proof model.

