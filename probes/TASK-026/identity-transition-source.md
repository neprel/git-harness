# Remaining identity transitions: pinned source checkpoint

Data-only read of SHA30fad8ef4f3c725f52933c111aaea17c601b9a775873369a6c08ed472cd36b64,
no Native execution, profile access or product changes. Standard-library Go
inspector derives actual relocated Go function/file/line metadata; literal spans
are taken from the bounded Name/Aliases/Description disassemblies, not guesses.
Reproduce from works: go run ../probes/TASK-026/inspect_identity_transitions.go
/tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity. Original upstream
binary/evidence unchanged. Disassemble with xcrun llvm-objdump --disassemble and
exact start/end addresses from identity-transition-commands-source.json.

Current pinned native commands:

- resume (load.go:19), aliases switch and conversation, description Browse and
  resume past conversations. Execute trims its actual argument into its closure;
  nonempty argument goes through resolveConversationID(load.go:44) and then the
  actual store Manager.switchToConversation(conversation_manager.go:863) at
  0xa8ecec0 on success. Empty argument returns the native browsing message.
  This establishes a source-supported ordinary /resume ID switching path, not
  proof of actual success/current-ID publication in an open TUI.
- rewind (rewind.go:12), alias undo, description Rewind conversation to a previous
  message; Feature literal /rewind. Execute supplies the native message closure
  at0xa9f99e0. This is NOT enough to assert menu choices, availability in ordinary
  configured mode, selected checkpoint effects or actual ID/history behavior.
  No guessed menu Enter, permission bypass or invented feature override is added.

Compaction metadata confirms actual applyCompactionInfo, AutoCompactOverrideSpec/
Override/Window, model compaction labels and conversations.PlanCompact/UndoCompact.
No command registration named compact/compress was returned by this selected
commands-package metadata filter. This limited result is NOT proof no /compact
operation exists, nor proof auto compaction changes or preserves a TUI identity.
The bounded IsCompactUserInput/IsCompactRequestAt disassembly is retained as a
source lead only; no unverified public command, environment variable, wire field,
threshold or triggering model response is inferred from a name.

Actual fork withdrawal6617dc25, fresh clear1c3822c7 (original review pending),
exact-ID saved-origin resumeba46dac5 and compatible-summary continuation4bf552f5
remain separate accepted/qualified components. None is relabeled as actual
same-process switching, rewind or auto-compaction. Remaining next boundary is
ordinary native /resume exact private saved ID with latest callback/real current
ID/generation plus truthful old target behavior. An already accepted clear can
be a necessary private setup for two real IDs, not an unchanged replay objective.
Rewind needs actual visible ordinary controls before selecting only private
fixture history. Final current-runtime reusable suite/docs/capability staging and
wholeTASK026 review remain; no-worker directEnd owner decision is held.
No new Native case or additional owner gate is introduced by this checkpoint.
