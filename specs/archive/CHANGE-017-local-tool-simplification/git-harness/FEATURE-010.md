# Pi integration

## R1 - Native integration

Use project-local .pi/extensions/git-harness.ts. Verify extension discovery at actual launch directory; document symlink or explicit extension loading for nested roles. Use session_start/session_shutdown, distinguish reload from quit and replacement. Obtain ID from session manager and native file path if needed for resume. Resume with `pi --session ID` or verified native file argument. Implement local Unix socket inside extension (no extra daemon) with restrictive directory/socket permissions, bounded framed requests and expected agent_id validation. Use documented sendUserMessage followUp with prompt expansion disabled where supported. Return accepted only after successful admission. Probe without inference. Publish socket endpoint during init, close owned socket on shutdown; preserve owner during verified reload or explicitly stop/recreate triggers. Read/write native JSONL tree via reference adapter or SDK; retain active branch and report omissions. Test idle/busy delivery, lifecycle, socket reuse, nested discovery and resume. Do not claim Windows socket support until tested.

## R2 - Acceptance

Verify current latest Pi on Linux Docker and hosted macOS in private mock-backed
sessions. Preserve direct extension sendUserMessage(followUp) delivery inside
the already open native TUI. No separate RPC/headless process counts as attach.
Native sendUserMessage is asynchronous/void: successful local invocation remains
UNCERTAIN (exit5), with no invented receipt, retry or fallback. Demonstrate actual
idle/busy receiving turns separately from sender status. Unsupported tmux layouts
remain explicit limitations.

Same-SID extension reload retains the local process/session label and workers,
replacing only its owned endpoint. A changed SID must be observed before new
registration; a delayed old callback cannot touch new workers. Follow the simple
process/session identity model, not optional activation enrollment. Verify current
session discovery and ordinary nested extension loading.

Verify import/export through the common history model, native prior context and
new completed turn, canonical suffix/projection/no-op, normal managed post-exit
checkpoint and original-owner worker stop. Normal appended imported history is
not a liveness failure. Capture required native origin locally; endpoint loss
alone is not proof history is absent. Missing essential context remains a clear
command error. Exact build/hash/module observations are report provenance, not
runtime allowlists. Preserve TASK-014/028's historical evidence unchanged.

## R3 - Package boundary

Implement the common Harness interface in harnesses/pi/adapter.py. Keep native discovery, probe, launch, delivery, history read/write and configuration inside this package. Include extension.ts and any required harness-specific helper resources in the same package. Use the common portable event model. Do not modify the common services to handle this harness. Verify that the wheel contains the resources and the configure method installs them at the native paths specified above.
