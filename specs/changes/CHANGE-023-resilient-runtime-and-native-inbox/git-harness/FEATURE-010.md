# Pi integration

## R1 - Native integration

Use project-local .pi/extensions/git-harness.ts. Verify extension discovery at actual launch directory; document symlink or explicit extension loading for nested roles. Use session_start/session_shutdown, distinguish reload from quit and replacement. Obtain ID from session manager and native file path if needed for resume. Resume with `pi --session ID` or verified native file argument. Implement local Unix socket inside extension (no extra daemon) with restrictive directory/socket permissions, bounded framed requests and expected agent_id validation. Use documented sendUserMessage followUp with prompt expansion disabled where supported. Return accepted/exit0 after completed supported Native submission under FEATURE-003; a successful void API call can qualify without another acknowledgement. A failed or partial/unknown call is not success. Probe without inference. Publish socket endpoint during init, close owned socket on shutdown; preserve the actual same-process/session worker association during verified reload or explicitly stop/recreate its triggers, without persistent owner/activation generations or a receipt ledger. Read/write native JSONL tree via reference adapter or SDK; retain active branch and report omissions. Test idle/busy delivery, lifecycle, socket reuse, nested discovery and resume. Do not claim Windows socket support until tested.

## R2 - Acceptance

Verify current latest Pi on Linux Docker and hosted macOS in private mock-backed
sessions. Preserve direct extension sendUserMessage(followUp) delivery inside
the already open native TUI. No separate RPC/headless process counts as attach.
Native sendUserMessage is asynchronous/void: report completed supported Native
submission under FEATURE-003/common short output, not model completion. Do not
invent a receipt or retry/fallback after partial/unknown submission. Demonstrate
actual idle/busy receiving turns separately from sender status. Built-in Pi never
uses terminal/tmux delivery; future terminal adapters have separate limits.

Same-SID extension reload retains the actual local process/session association
and workers,
replacing only its owned endpoint. A changed SID must be observed before new
registration; a delayed old callback cannot touch new workers. Follow Native
discovery/current in-process association, without activation
enrollment, persistent ownership generations, lease admission or replacement proof
ledger. Verify current session discovery and ordinary nested extension loading.
After the live-session advisory, use Native same-file/session resume semantics;
do not automatically fork or invent synchronized multi-process contexts. Separate
Pi processes can retain different in-memory leaves; preserve Native branch data
and report conflicts rather than merge them silently. Native refusal is not
bypassed. A shared-view mode, where supported, detaches without stopping other
views; do not advertise such a mode from unverified same-SID launches.

Verify import/export through the common history model, native prior context and
new completed turn, canonical suffix/projection/no-op, normal managed post-exit
checkpoint and captured actual-worker cleanup. Scheduled/final/cold synchronization
follows FEATURE-005 R5; a superseded managed parent cannot overwrite selection or
continue publishing another selected source. Normal appended imported history is
not a liveness failure. Capture required native origin locally; endpoint loss
or unavailable old process/boot proof alone is not proof history is absent and
does not veto a requested launch. Durable source reads use saved native origin
and branch/cursor/provenance context independently of live action eligibility.
Missing essential context remains a clear command error. Exact build/hash/module observations are report provenance, not
runtime allowlists. Preserve TASK-014/028's historical evidence unchanged.

## R3 - Package boundary

Implement the common Harness interface in harnesses/pi/adapter.py. Keep native discovery, probe, launch, delivery, history read/write and configuration inside this package. Include extension.ts and any required harness-specific helper resources in the same package. Use the common portable event model. Do not modify the common services to handle this harness. Verify that the wheel contains the resources and the configure method installs them at the native paths specified above.
