# Delivery and adapter architecture

## R1 - Adapter contract

Use a small explicit registry in harnesses/__init__.py. Define one common typed Harness protocol in harnesses/base.py. Each harness MUST implement this interface in its own package. Define typed requests, results and capability declarations in the common contract. The following method names and responsibilities are required; define concrete argument and result types in TASK-002.

| Method | Responsibility |
|---|---|
| discover | Discover the native session ID, launch target and live endpoints. Parse native hook input if applicable. |
| probe | Check native session identity, reachability and activity without launching a harness or invoking inference. |
| launch | Return native executable arguments, working directory and environment for a new or saved session. Do not launch in this method. |
| send | Submit a message and return a defined delivery result. |
| read_history | Read native history into the common portable event model. Return supported complete records, their native identities/times, provenance and losses; no persistent read collection. |
| write_history | Materialize portable events as a new native session. Return the verified native session ID, imported event identity information needed for deduplication, and losses; no read-progress checkpoint. |
| configure | Plan and install native integration resources. Preserve unrelated user configuration. Support dry-run. |
| configure_options | Declare additional harness-specific CLI options where necessary. Return no options if none are needed. |

The typed LaunchRequest carries the canonical registration_path from the selected Target.path in addition to launch_directory, environment and optional session_id. Keep registration-path selection distinct from launch cwd and preserve the exact selected canonical file, including configured directory/filename overrides and aliases. Follow FEATURE-002 R1: one configured registration per target folder. This internal interface addition is owner-approved. The owning adapter may carry the exact selected file in one private child-startup value using existing LaunchPlan.environment. Consume it as an already selected canonical file, not as a directory prefix to complete again. It supplies selection, not ownership authority; retain the selected target and simple native selection association under FEATURE-002. Do not add a prepare-time predecessor requirement to a fresh empty target. Build a child environment copy, strip inherited adapter-owned selection through the existing identity_environment mechanism, and write the fresh value for this launch. Do not mutate the parent environment or add a public environment alias for --target. Ordinary native startup without a Core handoff retains configured DIR/FILE lookup; invalid/conflicting handoff must not silently register a default target. No new handoff file, registry, broker or public option is required.

ProbeRequest carries optional registration_path: Path | None = None after
expected_input. Core forwards its already selected canonical Target.path wherever
available, without harness-name branches, a second suffix completion or ambient
cwd/default lookup; unknown internal selection remains None. The owning adapter
independently verifies SID/native-origin association with the selected native session/read origin and actual current native activity. The selector
is a path, not evidence that a runtime is live or a callback is current. Missing, foreign,
changing or unresolved evidence stays unknown; owned selection must agree. Existing
constructors remain compatible; equality/asdict include this optional field.
WriteHistoryRequest is unchanged. This is the accepted CHANGE-009 interface delta.

Declare supported capabilities; tested-version observations are informative evidence, not an application-version allowlist. Implement each interface member or return the defined unsupported result. Do not guess missing capabilities. Keep native paths, environment variable discovery, API requests, hook payload parsing, native history formats and lifecycle resources inside the harness package. Keep common storage and synchronization direction in history.py, not in individual harnesses. Keep common delivery policy in delivery.py. Keep tmux in tmux.py as a shared fallback, not a harness. Do not use argparse or CLI exit codes in harness implementations. Use safe command arrays, bounded timeouts and strict input validation.

NativeSession may carry optional opaque history_context. The owning adapter
validates its native origin and captured read context; common code preserves it
without parsing native data. It is a history locator, not current-owner authority.
The persistence boundary follows FEATURE-005 R4: preserve this opaque native
context in machine-local bindings, not in portable history metadata. A portable
snapshot without a receiving local binding is input for a new local materialization;
it is not a request to read or resume the remote native source. Core passes the
current receiving target/profile to the owning writer and leaves native origin
validation and native formats inside the adapter. Local bindings and
imports retain content/provenance validation and no-duplicate behavior under FEATURE-005 R4; no persistent import-progress framework is introduced.
ReadHistoryRequest.dry_run defaults to false and conveys strict preview intent.
Propagate public sync/run preview intent through reads and recovery. Actual run's
internal canonical verification may explicitly permit scoped native reading while
keeping canonical storage read-only; this does not authorize import during that
verification. No START_BACKEND capability or adapter startup method is required.

Use package-relative resources (importlib.resources). Build hook configuration fragments as Python dictionaries in the owning adapter. Put TypeScript extensions/plugins and other executable native resources in their own harness package. Do not ship JSON hook or settings templates. Do not use a central harness template directory. A harness may split private native conversion or transport code into additional modules inside its package, but adapter.py implements the complete common interface.

Add a fake harness in tests. Prove that a new harness needs only its implementation package and registry entry for common operations. Harness-specific CLI options, if necessary, are registered through a harness-provided option declaration, not a conditional block in cli.py. Validate the public CLI behavior against FEATURE-001. No changes to watcher, timer, common history storage, delivery routing or CLI dispatch are permitted for a new harness.

## R2 - Message

Address the actual registered existing native TUI, not a replacement ACP or
headless conversation. All five built-in integrations MUST use native messaging;
Claude MUST use its local native Inbox Socket. Missing, disabled, unsupported or failed
built-in native delivery never permits screen-based input injection or tmux fallback.
Shared tmux is reserved for future adapters declaring no native SEND capability,
after definite non-delivery and only under the existing safe submission contract.
Possible native admission followed by uncertainty forbids fallback/retry.
These rules apply to every harness and to user-launched configured TUIs as well
as optional Git Harness run workflows. Record unsupported attachment modes
explicitly; do not present a new agent as a successful existing-session attach.

Read one positional text argument or all stdin; reject empty input or ambiguous inputs. Preserve multiline text and Unicode. Resolve the latest selected harness only. Refresh the actual native recipient and connection; do not require historical ownership/activation receipts. Use the native transport for built-in integrations. Only a future adapter without declared native SEND capability may use verified shared tmux fallback after definite non-delivery; an unavailable/unsupported result from a native-capable adapter does not change that declaration. Do not fall back after uncertain acceptance. Return accepted, unavailable, unsupported, deferred or uncertain internally, and map to common exit codes (deferred: 3 with reason). No infinite retries or automatic resume. Do not interpret text as shell commands. For background triggers use the shared delivery function, not a new CLI process. Serialize deliveries to the same runtime as needed. Do not bypass permission prompts. If a transport cannot prove safe queuing or safe idle state, defer or fail rather than inject terminal input.

### Sender and reply routing

Accept optional `--from PATH` on the message command only. Resolve PATH with the same rules as `--target`, relative to the caller's working directory. Apply FEATURE-002 R1 smart completion of an omitted configured registration suffix, including for a missing candidate. Completion does not create the sender registration. Require a valid sender registration; do not require a live sender. Reject invalid sender targets before delivery. Use the absolute resolved registration file path as `from`. Send a JSON object with exactly two fields, `from` and `message`. Preserve the original message text in the `message` field, including Unicode and line breaks. Example:

```json
{
  "from": "/workspace/agents/platform-backend-developer/1/.harness/agent.json",
  "message": "The task is ready for review."
}
```

If `--from` is absent, send the original text without an envelope. The recipient can use the `from` value as `--target` to reply. Treat `from` as routing information, not authenticated identity. Do not send an automatic reply. Use the same envelope for all transports. Do not change watcher or timer event formats.

## R3 - tmux

Retain this shared transport for future adapters without native SEND capability; do not implement a new future adapter or a fallback-policy registry now. Built-in check/message/delivery readiness must not call Claude composer/screen/geometry parsing or terminal paste/Enter. Native session/process activity and current native inbox/API connection supply the owning adapter observations; absent/denied/not-initialized native messaging gives a meaningful unavailable/not-enabled result without a terminal attempt. This policy does not remove native process/TTY ownership proof, interactive run PTYs, registration metadata, existing MCP run tmux windows or native UI testing; none of those is a message fallback.

Discover pane ID from TMUX_PANE and socket from the actual tmux server. Verify live session association using more than pane existence (process identity and trusted registration evidence). Verify again before delivery. Use literal text and safe submission; never send Enter to an approval prompt or arbitrary shell. A successful tmux paste MUST be followed by a separate Enter key sent to the same verified pane to submit the message. Pasting alone is not completed delivery. Before sending Enter, verify that the paste has completed, runtime ownership is unchanged, the prompt contains exactly the expected pasted text, and the harness is ready for safe submission. Do not send Enter immediately without this verification. If the post-paste state or Enter result is uncertain, return uncertain delivery (exit 5); do not report acceptance or automatically retry. Report terminal submission accepted only after the Enter operation succeeds; this does not prove inference or task completion. Do not claim busy or idle from pane existence. No tmux dependency if native delivery works. No implicit fallback to another harness. Test custom sockets, pane reuse, stale descriptors, multiline payloads and approval state.

## R4 - Output

Default human results are short and common under FEATURE-001 R3. A completed supported native submission returns accepted/submitted0 and prints "Message sent." Absence of a correlated application receipt by itself does not change a completed submission into uncertain. A successful void native API call or complete supported socket submission can qualify. This is explicitly a submission result, not proof of native policy acceptance, model wake/completion or a reply. Preserve native inbound hold/refuse rules; known native rejection is not success.

Definite errors name the problem briefly, for example "Cannot send: no running session." or "Cannot send: messaging disabled." A partial/failed write or lost outcome that is genuinely unknown remains uncertain5 with a short result such as "Message status unknown." No automatic retry/fallback after possible submission. Do not append receipt/correlation/owner jargon or the old confirmation/retry sermon. Existing verbose diagnostics keep exact safe details; quiet suppresses routine success only. Existing result field names and exit categories remain; document accepted semantics consistently in CLI and MCP. Native-only routing remains, without a new receipt listener or broker.

## R5 - Local session and callback identity

Use current native discovery and the command's in-memory captured association. Remove duplicated Git Harness ownership generations/epochs, owner/activation ledgers, predecessor/launch/exit receipts and session-long launch leases. No renamed substitute file/registry or nonce protocol. Stable agent_id identifies the target; nativeSID/current endpoint/process association identifies the action recipient. Native shared backend views and independent native writers remain distinct.

Before delivery, callback mutation or worker cleanup, verify only the current operation-critical native selection and actual resource. Saved endpoints, copied descriptors, pane existence and old transcripts are not live proof. A changed recipient prevents that action, not future ordinary launch forever. Check remains read-only/observational. Short publication locks may serialize actual file writes; do not hold them while waiting for native exit, export/API calls or another worker's final collection.

Callbacks must not adopt today's selection or cleanup handles from logical agent_id/SID equality. Capture exact worker IDs/process handles created for that invocation; terminate/remove only those actual workers after identity/exit checks. An old callback cannot reselect an old view or stop successor workers, including A-to-B-to-A. Use native current selection and existing resource association, not another persistent epoch scheme. Preserve stopped/reused-PID and unknown-resource refusal for actual signals.

Older native conversation locations remain readable independently of whether their old process lives or any owner receipt exists. Reboot/missed exit is ordinary recovery, not an admission conflict. Live native lookup is necessary for sending; validated durable native bytes/origin are sufficient for supported cold read. Never transfer copied remote process authority or guess a source profile.

### Pi managed launcher compatibility

Keep the direct declared npm-entry route and also support the observed managed installer launcher without requiring user PATH/environment overrides. Resolve the selected wrapper's symlinks and narrowly verify its known managed recipe/layout, version pointer and selected package-declared bin as bounded data. Do not interpret arbitrary shell programs, search other installations, add release/hash allowlists or execute the wrapper during read-only preflight. Unknown layouts or changed/missing essential inputs fail with a precise launcher/package diagnostic, not an ambiguous saved-origin error.

Launch the verified wrapper as an argv executable, forwarding explicit extension/resume arguments so its own managed Node/PATH/install-root choices remain effective. Independently verify the actual resulting Node/package/parent/UID/cwd/profile/extension using the existing native checks. Wrapper pathname or installer metadata alone is not runtime authority. Direct-entry installations and custom target/profile selection retain behavior.

### Existing native lifecycle

Preserve each client's established launch, resume and exit behavior while removing redundant Git Harness ownership files. A selected SID or saved endpoint is not liveness. Retain exact current recipient checks before sends and exact process/resource checks before signals. Keep the current command's native association in memory. No new shared-daemon, backend census, thread-creation or cross-view arbitration architecture is required.

The existing scoped Codex managed backend route remains; do not require the native daemon or an API-created zero-turn conversation. OpenCode normal managed exit retains the existing bounded, captured-session interruption with resume=false before its final collection when necessary; it is SID-wide, not view-local, and never stops the shared service or other SIDs. Keep actual target/SID/backend association, one bounded call, actual inactivity confirmation and no retry after unknown admission. A superseding selection cannot authorize an old finalizer to interrupt its successor. Direct launch, ordinary stop/GC and later history reads acquire no cancellation authority. Do not reintroduce receipts/generations to implement these checks.

Supported read-only history collection is independent of current writer liveness under FEATURE-005. Removing an old process record does not justify changing native cancellation or inventing a new attachment mode.

## R6 - Contract-based harness compatibility

Support required interfaces on Linux and macOS without native release/CPU
allowlists, package-origin checks, binary hashes or module-count gates. Keep
native releases/artifact integrity observations in test reports. Reuse normal
OS process/session identity and native API fields needed for the operation.
Do not execute a configured historical command to attest its origin.

Ignore unknown native fields. Missing nonessential fields use an existing
suitable value/default or are omitted; do not invent data. Retain content-free
warnings through existing diagnostics, deduplicated per harness/operation/field
for the current command or long-lived helper. Do not persist a warning registry.
Missing essential recipient/action/history data ends only that command with a
clear named error. Preserve required content, native consent, true delivery
outcomes and internal portable-format validation.

Keep normal output free of nonfatal warnings; preserve structured JSON warnings
and existing verbose output. Required config setup actions are concise normal
results under FEATURE-006, not a dump of adapter warnings. Read-only commands and
previews do not create or modify logs.

During interactive run, append Git Harness Python diagnostics to the selected registration directory's diagnostics.log from Core and every owning helper,
including existing owning helpers. Honor configured directory/file names
and explicit registration-file targets. Keep private file permissions, append
preservation and readability during/after run. Do not redirect native terminal
file descriptors or filter native UI output. If an adapter still owns a backend,
its stderr may use that same diagnostic destination; native TUI I/O is inherited.
Diagnostics are not portable conversation history.

Diagnostic-open/write/flush failure does not prevent ordinary native launch or interrupt native lifetime/history/cleanup. Keep the limitation in available verbose/structured diagnostics; do not create another log registry, owner proof or startup veto. Do not retry/buffer indefinitely,
create a new log service or inject diagnostics into an active TUI.

All generated hook/plugin callbacks and owning helper entries use direct quoted
module invocations. No inline GUARD programs, installation-version/hash admission
checks or hidden equivalents, including non-hook helpers. Keep ordinary argument
validation; do not require fixed parent argv lengths or fingerprinted ancestry.
Do not weaken recipient selection, no-retry-after-uncertainty or native trust.

Native verification uses latest clients only in isolated Linux Docker or hosted
macOS, private generated state and local mocks under FEATURE-011. Never invoke
the owner's installed clients, including help/version, or access their real
profiles, transcripts or credentials for tests. No paid inference.
