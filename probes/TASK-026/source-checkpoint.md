# TASK-026 source checkpoint — 2026-11-30

Executor: developer/1. Investigation only. No `agy` execution, model call,
product edit or capability claim. Root AGENTS.md and LICENSE remain untouched.

## Official artifact pin

The [official installation guide](https://antigravity.google/docs/getting-started/)
links `https://antigravity.google/cli/install.sh`. Downloaded without execution;
installer SHA-256:
`62966c07365423bd4dc209355060744058fb30d60f5323e2d360e39de64e5042`.
Its release base is
`https://antigravity-cli-auto-updater-974169037036.us-central1.run.app`.
The observed `/manifests/linux_arm64.json` identifies version **1.5.20**:

- Artifact: `https://storage.googleapis.com/antigravity-public/antigravity-cli/1.5.20-6722198040346624/linux-arm/cli_linux_arm64.tar.gz`
- Archive bytes: 94461381.
- Published SHA-512, verified against downloaded bytes:
  `03b1ead36217ab57eb10ab7ddeb2957133da12011b8b579786419a35c51a94757a66240af2cbd0e6de20a29020f9c8447d46baf8e812330f3f351e247f3755df`.
- Archive SHA-256: `561694715657ff8d3e790fd723de0a5e8be624e95f8b839f171cbafdf334ab9b`.
- Only member: regular file `antigravity`, 263738080 bytes.
- Binary SHA-256: `30fad8ef4f3c725f52933c111aaea17c601b9a775873369a6c08ed472cd36b64`.
- `file`: stripped Linux AArch64 PIE ELF; interpreter
  `/lib/ld-linux-aarch64.so.1`; build ID `c54f06c27aa7c01970abc82774a46123`.

Artifact and extracted static inspection stay under `/tmp/git-harness-task026-*`,
outside Git and user installation paths. The installer was not run. Initial
archive extraction hit this host Python's unsupported `filter` parameter; no
native code ran. Corrected extraction verifies the sole regular member and
copies its bytes directly, without applying archive paths or mode bits.

Reproduce with `curl -fsSL` to fetch the exact URLs above; verify SHA-512 before
opening the archive. In Python `tarfile`, require one regular member named
`antigravity`; read it using `extractfile`, rather than installing it. Run
`file` and `strings` against these bytes. Do not execute the binary.

## Mechanisms established by documentation

- [CLI reference](https://antigravity.google/docs/cli/reference/) and
  [resume guide](https://antigravity.google/docs/cli/commands/resume): exact-ID
  selection uses `--conversation`; `--continue` selects the latest workspace
  conversation. The last-conversation cache is not owner or history authority.
- [Hooks](https://antigravity.google/docs/hooks): workspace `.agents/hooks.json`
  and global `~/.gemini/config/hooks.json`; payload includes conversation ID,
  workspace paths and transcript path. SessionStart is before the first model
  invocation. Stop describes the execution loop, not native process exit.
- [Remote Control](https://antigravity.google/docs/remote-control/): interactive
  control uses an explicitly enabled reverse tunnel and the same signed-in
  Google account. The separate daemon creates a persistent headless instance.
  Neither documents a local external existing-TUI control API. Account feature
  eligibility can reject Remote Control. Do not substitute the daemon or assume
  this remote feature supplies local delivery.
- [Authentication](https://antigravity.google/docs/cli/install/): documented
  `modelProvider: "gemini"`, nonempty `GEMINI_API_KEY`, and
  `GOOGLE_GEMINI_BASE_URL` offer a plausible fixed local Gemini mock path without
  a signed-in account. This is documented feasibility, not a native observation.
- [Settings](https://antigravity.google/docs/cli-settings): normal queuedMessages
  defaults to queue. Its description of send-immediately conflicts with the
  official 1.5.16 release correction (join after the current step, rather than
  interrupt). Pin-specific behavior remains unverified. Neither description
  proves an external admission API or adapter queue implementation.

## Static binary evidence and remaining questions

The pinned artifact is compiled Go, not an inspectable JS source bundle. Its
retained Go function names include CLI ServerBackend.SendUserMessage,
ImportConversation, SetRemoteControlSession, entrypoints.loadTrajectoryFromPath,
conversation SQLite operations and cortex trajectory dbtrajectory storage.
These names establish investigation leads only, not externally callable APIs.
There is also ACP code, which is excluded as a replacement workflow.

Native `strings` contains transcript and full-transcript log references. The
separate SQLite trajectory store has step, parent-reference, generation and
execution metadata operations. Therefore a transcript-only writer cannot yet
claim native continuation. No schema/import implementation is verified yet.
`go tool objdump` refused the stripped artifact (`no symbol section`); this is
a static-tool limitation, not a native failure.

Still required before implementation: an actual local existing-TUI delivery
mechanism; registration before any discovery inference; actual profile/path
selection and process/conversation binding; exit/switch timing; complete native
trajectory schema and importer; exact fixed Gemini request/response protocol.
No source-verified ordinary-terminal local delivery mechanism is established.
Do not infer it from internal method names, a guessed socket, transcript logs,
Remote Control, or MCP tool names. Continue bounded source/format investigation
before proposing any new interface. No native launch is currently authorized.

## Independent bounded source assessment — reviewer/1, 2026-11-30

Checkpointc6c0b78 is accurate as investigation, not adapter acceptance. Independently
fetched the official updater manifest; version1.5.20 URL/SHA512 match the recorded
pin. Rehashed the existing archive and extracted binary: archive94461381bytes/
SHA256561694715657ff8d3e790fd723de0a5e8be624e95f8b839f171cbafdf334ab9b;
binary263738080bytes/SHA25630fad8ef4f3c725f52933c111aaea17c601b9a775873369a6c08ed472cd36b64.
Archive has one regular antigravity member whose bytes equal the extracted file.
No installer, native binary, help/version or model was executed.

Re-read official [Remote Control](https://antigravity.google/docs/remote-control/):
interactive mode controls the current conversation through a reverse tunnel and
same-account web UI; the daemon is a separate headless workflow. Account feature
eligibility applies. This is no demonstrated local external API, and does not
authorize a substitute daemon or new conversation. Absence of a suitable local
mechanism is not yet proved; continued bounded source inspection is appropriate.

Official [authentication](https://antigravity.google/docs/install?tab=cli) confirms
modelProvider gemini plus nonempty GEMINI_API_KEY and GOOGLE_GEMINI_BASE_URL.
This supports investigating fixed local Gemini mocks, not their verified request/
stream protocol or a native pass. [Hooks](https://antigravity.google/docs/hooks)
place SessionStart before the first model invocation and describe Stop as loop
termination. Neither fact proves idle registration timing or process-exit cleanup.

Internal method names, transcript logs and trajectory-storage names remain leads,
not callable local transport/import contracts. No complete native schema/importer
or receiving-context proof was reviewed. Continue only necessary local control/
import/mock source investigation within approved026; report concrete gaps before
material interface/workflow changes. No product change, new framework, capability
claim, Native preflight acceptance or native launch permission from this review.

## Additional static leads after the checkpoint

The [official GitHub repository](https://github.com/google-antigravity/antigravity-cli)
at tree `461050d898841425e602823fafef8ca6148fea56` contains README/changelog,
issue templates, a demo, and statusline/title shell examples; its complete tree
contains no CLI implementation source. The official
[1.5.20 release](https://github.com/google-antigravity/antigravity-cli/releases/tag/1.5.20)
exists and its Linux ARM64 asset size matches the pinned archive. No source
license or runtime reuse is inferred from this documentation repository.

The pinned binary also embeds sidecar SDK code that invokes a native executable
with `agentapi send-message <conversationId> <message>` and retrieves conversation
metadata. It expects native-injected `ANTIGRAVITY_AGENTAPI_EXE`,
`ANTIGRAVITY_LS_ADDRESS`, and `ANTIGRAVITY_CSRF_TOKEN`; the binary retains
cmd/agentapi.HandleAgentAPI and sendMessageHandler.Execute names. This is a
concrete executable/control lead, stronger than an agent tool name, but **not
verified as available in an ordinary existing CLI TUI**. The sidecar code also
supports new-conversation, which is not the requested delivery workflow.

Next bounded source questions: whether ordinary CLI startup opens the native
local service, whether hooks receive these native values, and whether this
command delivers into its already selected conversation with verified admission.
Do not use an embedded fallback port, enable remote-control/account features,
start a replacement, invent a service, or execute this native subcommand under
source-only authorization. Native scope must include it explicitly if required.

### Independent existing-conversation control lead assessment — reviewer/1

Inspected the already verified1.5.20 binary as bytes only. Embedded SidecarApp
code at offsets219807000..219809500 has a distinct sendMessage(conversationId,
message) path invoking the supplied native executable's agentapi send-message
subcommand, and a separate new-conversation method. Metadata retrieval is also
explicit. This is a concrete existing-recipient mechanism lead rather than an
inference from an agent-facing tool name. The wrapper requires LS address/CSRF/
sidecar web-port environment and prefers the native-injected executable path.
No native command, endpoint or embedded fallback address was executed/probed.
No proprietary source excerpt is copied into this repository.

Official [Sidecars documentation](https://antigravity.google/docs/sidecars)
explicitly describes agentapi send-message to an existing conversation, but the
page is marked available on Antigravity App and describes native sidecar context.
Therefore embedded shared code and public command syntax do not prove an ordinary
agy TUI starts that service, hooks receive its native context, or a successful
response supplies admission/current-owner proof. This is an applicability gap
to verify, not a new requirement or a conclusion that CLI support is impossible.

Continue bounded native CLI startup/hook-context/control/import source inspection
within existing scope; preserve ordinary existing-conversation/no-new-agent target.
Any future exact native preflight must identify that actual context/mechanism and
include required native subcommands explicitly. Do not substitute App/headless
workflow, guess an endpoint, introduce a broker or invent authority. No interface
implementation, Native launch authorization or full adapter acceptance here.

### Independent current-docs configuration recheck — reviewer/1, 2026-11-30

Re-read official [Sidecars](https://antigravity.google/docs/sidecars),
[CLI reference](https://antigravity.google/docs/cli/reference),
[Hooks](https://antigravity.google/docs/hooks),
[Remote Control](https://antigravity.google/docs/remote-control),
[overview](https://antigravity.google/docs/overview?tab=cli),
[CLI changelog](https://antigravity.google/docs/changelog) and plugin guides.
The App-only Sidecars badge is not sufficient evidence of CLI impossibility:
the CLI v1.4.3 entry explicitly adds sidecar manifest validation, and the overview
includes cron sidecars in shared capabilities. Validation/shared marketing alone
also do not prove ordinary-TUI startup or endpoint injection. Preserve both facts.

The simplest documented sidecar configuration is a command/args manifest under
~/.gemini/config/sidecars/<id>/sidecar.json plus sidecars.<id>.enabled=true in
~/.gemini/config/config.json. Plugin sidecars are another documented location;
sidecars are disabled until enabled. projectId is documented for creating new
conversations, not as a prerequisite for sending to an existing ID. The documented
native-managed executable is agentapi. Prior experiments configured hooks, not
this enabled sidecar setup. Thus missing hook LS/CSRF does not settle whether a
properly enabled native sidecar receives context in an ordinary CLI.

Minimum next candidate is this exact native-managed configuration in disposable
state, observing whether the CLI starts it and supplies native endpoint/ownership
context. Do not insert guessed LS/CSRF values, add an external broker or replace
the recipient. A native experiment still needs an exact finite preflight/scope;
no execution was performed by this docs review. A new-conversation call is not
needed to test the existing-recipient configuration lead.

Remote Control explicitly supports an already active TUI through /remote-control,
with bidirectional browser/TUI synchronization, a reverse tunnel and same-account
browser sign-in. It is not documented there as an offline local agentapi setup;
no tunnel/account feature was enabled. CLI reference confirms --conversation,
interactive hooks and /exit; hooks document CLI discovery but no LS/CSRF injection
configuration or process-End event. Docs establish supported configuration leads,
not recipient admission or current pinned native runtime success. Avoid more
backend archaeology before assessing this simple enabled-sidecar lead.

### Independent official statusline lead — reviewer/1, 2026-11-30

Current [CLI statusline docs](https://antigravity.google/docs/cli/statusline/)
confirm a native settings.json statusLine command receives JSON stdin on state
changes and supplies visible stdout. Documented fields include active
conversation_id/session_id (empty before first conversation), agent_state,
pending_input_count, cwd and version. Invocation is throttled to300ms, bounded5s;
repeated failures can disable it. This is a simple current-TUI identity/activity
lead, not a new service or agent. Preserve existing command/output/settings.

Docs alone do not verify pinned1.5.20 payloads or switch/clear/fork timing. A
native current-ID/activity witness belongs in remaining meaningful lifecycle/
integration checks, not a new detector-only variant. EmptyID is not a registered
conversation, queued count is not admission confirmation, and statusline cessation
is not process End. No new Native, public interface or config changes from this
review; manager/developer may prepare minimal approved integration preserving
user configuration. TASK-026 remains incomplete.
