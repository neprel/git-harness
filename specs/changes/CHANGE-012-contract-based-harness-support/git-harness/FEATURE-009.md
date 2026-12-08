# OpenCode integration

## R1 - Native integration

Use project-local TUI plugin, proposed .opencode/plugins/git-harness/tui.ts; verify required cli.json/plugin loading syntax against the actual native interface. Observe active session route and dispose/cleanup lifecycle; session.created/deleted are not equivalent to resume/exit. Obtain session ID directly from plugin; manual init can use OPENCODE_SESSION_ID only if verified. Resume with native --session option. Use documented session API with queued follow-up delivery; do not start a service during probe/send. Support verified server endpoint via opencode.url. Validate the actual required API paths and request/response bodies; do not choose or reject them through a release-version allowlist. Use official export/import, not direct writes to shared database. Test session switch, resume, TUI exit, server remaining alive, nested plugin discovery and external delivery. If TUI cleanup cannot be verified, document limitation and rely on explicit stop/reconcile.

The registered OpenCode session is the verified main/root conversation. Explicitly viewing one of its verified descendants in the same TUI keeps the same root activation, agent_id and endpoints; do not stop/recreate its watcher or timer merely because the viewed session is a child. Check and message continue to address the root SID, never the child SID. Background child creation/update events and explicit child views do not create separate registrations. When initially viewing a child, only its verified root may become eligible for registration under the normal target/ownership rules.

Switching to an unrelated verified root uses the existing retire/cleanup/new-registration behavior. Returning to a retired root requires a fresh activation; do not revive its old token. Determine root/descendant membership from actual native session metadata; unavailable or incomplete ancestry is unknown, not evidence that the viewed SID is a root. Keep native logical writer/history activity separate from this UI eligibility policy.

OpenCode history context captures a noncredential managed origin: native
service-file locator, effective database identity and mode, using adapter-private
versioning. Preserve existing v1 live-instance behavior; never infer missing old
origin. Reconnect to a replacement only after verifying its actual process and
origin. Credentials are obtained fresh in memory and never persisted. In-memory
history remains bound to its exact original live instance. Reuse the official
session export/import --standalone approach for cold persistent history under
FEATURE-005's scoped-operation and strict preview rules. Export to a private
regular file and verify imported history through official readback. Do not encode
a fictional live managed backend in a scoped CLI receipt. Generic CLI/HTTP errors
are uncertain; only an exact verified native absence attestation is MissingHistory.

## R2 - Acceptance

Record exact tested harness version, OS, supported features, commands and reproducible evidence. Use sanitized fixtures and isolated native sessions. Test register, check, message, run, stop and history import/export. Fail closed when identity, liveness or delivery safety cannot be established. Document unsupported features; do not advertise unverified behavior.
## R3 - Package boundary

Implement the common Harness interface in harnesses/opencode/adapter.py. Keep native discovery, probe, launch, delivery, history read/write and configuration inside this package. Include plugin.ts and any required harness-specific helper resources in the same package. Use the common portable event model. Do not modify the common services to handle this harness. Verify that the wheel contains the resources and the configure method installs them at the native paths specified above.

