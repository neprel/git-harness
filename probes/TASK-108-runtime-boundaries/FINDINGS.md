# Fresh Codex API creation is not recorded-session resume

The existing isolated Codex owned node atc68a60c8 failed during bootstrap: Native0.180.0 returned -32600 to thread/resume because the selected zero-turn thread had no rollout. The normal four-hook review prompt appeared, then the hooks-browser wait observed Core exit. Empty hook-command output is not proof of a hook parsing or trust failure. The cleanup final-sync warning is separately unattributed.

The selected terminal, controller state, generated configuration and diagnostics are retained privately behind `/tmp/task108-prepared`, under `reports/codex-owned-c68a60c8.private`. No raw profile, terminal or Native response belongs in Git. The current implementation calls thread/start with the receiving cwd, retains the returned real SID, then launches remote TUI resume for that SID. Its checks for non-ephemeral/idle/empty state and loaded-root membership do not establish recorded-session durability.

## Pinned source boundary

Sources are commit `cc8ab2ea5654c15673ca3095fee461c88429a0c3` for the qualified0.180.0, not current main:

- [Thread processor](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/app-server/src/request_processors/thread_processor.rs): fresh threads have no rollout until their first turn. The loaded-thread resume path reads the stored thread before reuse. Legacy full-history reads do not provide the paginated persistence operation.
- [Local live writer](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/thread-store/src/local/live_writer.rs): creation and explicit persistence are separate operations; persistence can materialize initial metadata without model events.
- [TUI CLI](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/tui/src/cli.rs): the known resume-session input represents a recorded session. No supported hot-attach correction was established from the inspected qualified surface.
- [Stable ThreadStartParams schema](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/app-server-protocol/schema/json/v2/ThreadStartParams.json): this is not a complete inventory of experimental receiver fields. Absence here alone is not a universal unsupported-option claim.

Thus the current start→remote-resume combination is not qualified for a fresh zero-turn legacy conversation. The inspected route has no established smallest transparent correction. Plain remote fresh TUI is only a candidate if a supported actual frontend→returnedSID association exists; loaded-root counts, list differences and first shared callback cannot supply that association. Do not infer a new supported flag or API.

No dummy turn, fabricated rollout, changed SID, archival workaround, paginated-mode substitution, caller permission/model/profile override, shared-daemon stop or endpoint census is selected. Existing requested/saved/imported conversation paths must never create a replacement as a workaround.

A future bounded proposal must show a supported Native zero-turn creation/attach path with the same receiving cwd/HOME/config/model/gateway/policy and real SID, then own a causal independent-attach-before-inference control. It must preserve saved-SID resume, unknown-creation no-retry, exact parent/frontend association and shared backend survival. Actual changed Native verification follows manager disposition; there is no product edit or retry grant from this finding. Manager may split a material bootstrap algorithm correction rather than hide it in integration.

## Other independent current limits

Pi1.12 initial idle observation atc68 also failed with generic current-session unavailability after only trust, provider0. The archive retains one selected SID/socket/origin but no exact current SDK reply or pre-catch discover exception. No version or SDK validity cause is established. The committed81ae5944 manager disposition permits only existing TEST/private capture of already-computed selected probe data and closed pre-catch exception facts, with no extra query/input, before a separately bounded changed-fixture diagnostic.

OpenCode2.6.7 c68 reached the existing900 watchdog. Its corrected private retention survived: the last actual check was5/UNKNOWN with a generic root-or-backend reason and empty stderr. The interrupted pytest failure count is not a completed functional gate. Inner probe/HTTP subcause remains unretained; no third execution or product correction is selected. The original43 timeout remains unknown at its narrower evidence scope.
