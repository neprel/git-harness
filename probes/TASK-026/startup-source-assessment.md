# Source follow-up to failed offline inspection

Source-only; no new Native execution. Actual581594e audit failure/forced cleanup
and all raw files remain unchanged. DNS destination alone does not identify the
requested hostname or responsible startup component.

## Supported private test configuration

- [Official troubleshooting](https://antigravity.google/docs/cli/troubleshooting)
  documents `AGY_CLI_DISABLE_AUTO_UPDATE=true`. The exact environment name occurs
  in our pinned binary at byte109114707. A future isolated test can use this
  normal opt-out to preserve the pin; it is not proof all observed DNS came from
  the updater. The older MIT fixture uses value1; do not blindly copy that value
  when current official documentation specifies true.
- [Official settings schema](https://antigravity.google/schemas/v1/settings.json),
  observed SHA-256 `0d88365f7f29120a041d946f27c3ef2b913942c19640c3218ecaeee536dfa739`,
  marks enableTelemetry deprecated/ignored in settings.json. The account stores
  that choice. Do not invent a private CLI telemetry setting or account override
  to hide unknown startup traffic.
- The same schema documents modelProvider gemini, customModelsConfig, normal
  model selection and statusLine/title command callbacks. These are possible
  bounded seams, not evidence of1.5.20 native context or hook execution.

## Existing external command and native context

Actual agentapi help establishes get-conversation-metadata ID and send-message
ID CONTENT syntax. Its bodies remain unexecuted. Embedded SidecarApp uses the
native executable's agentapi subcommand; embedded conversation API notes describe
native LS address/CSRF/current-conversation environment for agent-run shell
commands. These shared App/CLI resources do not prove those values are injected
into ordinary CLI hook callbacks. Native endpoints must come from verified native
context, never either observed listener number by assumption.

## Fixed model mock source

The pinned MIT session-migrate tests/offline_provider.py is now retained with
its license/hash manifest. Its existing Gemini JSON/SSE candidate response and
1.4.12 receiving test are reusable protocol leads. They do not prove our1.5.20
ordinary TUI, and its broad path matching must not be copied into a required
acceptance gate. Use bounded exact fixture requests and generated dummy state;
never run its historical credential-copy helpers or account-backed TUI script.

## Useful next preparation

Prepare a finite normal first-use TUI case with minimal redacted startup/frame
diagnostics, supported updater opt-out and a strict local Gemini fixture. Handle
only recognized normal consent states; no pre-trust, permission bypass, account
or blind timed Enter. A normal synthetic user turn can establish the actual
conversation/hooks/history without making product discovery manufacture model
calls. Read-only get-metadata is conditional on native-provided ID/context;
missing context stops that branch. Do not add a send body, guessed listener,
replacement/headless session or new control service. Actual current schema and
receiving behavior still require separate evidence. Exact source/portable
verification and original review/manager finite scope precede any execution.
