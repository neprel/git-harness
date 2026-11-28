# Pinned native launch and managed service sources

Official source pin0fd7e2829449b052abf0078666669302923d77af, OpenCode2.0.23.
These are primary upstream implementation sources, not guessed native behavior.

- [Default command](https://github.com/anomalyco/opencode/blob/0fd7e2829449b052abf0078666669302923d77af/packages/cli/src/commands/handlers/default.ts):
  resolves a native service, uses --session for a saved conversation, passes
  existing/new native session selection into the TUI. The normal default uses
  managed service resolution, unless native standalone configuration is selected.
- [Server process](https://github.com/anomalyco/opencode/blob/0fd7e2829449b052abf0078666669302923d77af/packages/cli/src/server-process.ts):
  managed mode chooses its configured/generated private password; stdio/default
  mode reads native environment auth. Service registration uses actual PID,
  URL/version and the managed credential. Service mode changes cwd to native HOME.
- [Service configuration](https://github.com/anomalyco/opencode/blob/0fd7e2829449b052abf0078666669302923d77af/packages/cli/src/services/service-config.ts):
  stable2.0.23 uses service.json in native global state; private configuration
  supplies/generates its password. The connection registration is distinct from
  native configuration. Current adapter reads connection info, not auth stores.
- [Connection schema](https://github.com/anomalyco/opencode/blob/0fd7e2829449b052abf0078666669302923d77af/packages/client/src/service.ts)
  and [native discovery](https://github.com/anomalyco/opencode/blob/0fd7e2829449b052abf0078666669302923d77af/packages/client/src/effect/service.ts):
  registration contains PID/URL, optional version/instance ID/password;
  actual server PID/version are checked on native discovery.
- [Global profile](https://github.com/anomalyco/opencode/blob/0fd7e2829449b052abf0078666669302923d77af/packages/util/src/global.ts)
  and [XDG roots](https://github.com/anomalyco/opencode/blob/0fd7e2829449b052abf0078666669302923d77af/packages/util/src/global-roots.ts):
  state is XDG_STATE_HOME/opencode, otherwise native HOME/.local/state/opencode.
  Adapter requires a provable absolute captured backend profile; no caller profile
  is substituted. The actual managed fixture verifies this exact file, process
  reference and endpoint without copying its generated credential into evidence.

Source findings are confirmed by native-managed-prompt-gated and corrected
native-managed-fixed. Source version gates and positive process/owner guards
remain mandatory; file discovery alone grants no activation authority.
