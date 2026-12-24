# OpenCode integration

## R1 - Native integration

Keep the existing project-local OpenCode TUI plugin and local official session
API. Configure actual cli.json/plugin discovery in each launch directory. Obtain
selected conversation/root and local endpoint from the running native plugin;
check/message do not launch a server. Native --session resume and official
export/import remain inside this adapter. Do not write shared native databases
or use a native release/binary allowlist.

Use a direct current-root/plugin query and simple local owner record instead of
activation enrollment, challenges or a separate proof ledger. Verify root and
its descendants using actual native metadata. Viewing a child preserves the
root private generation, endpoints and workers; messages still address the root. Background
child creation does not register a new agent. An unrelated verified root switch captures
and retires the old private generation and its workers before admitting a fresh private
generation for the new root. The public agent_id remains unchanged under FEATURE-002.
Returning later is a new private generation, never a revived cleanup receipt. Unknown ancestry means unknown, not an arbitrary root choice.

Use the existing native prompt/follow-up API for delivery to that root. Preserve
real admission results, idle/busy semantics and uncertainty without retry. Root
view selection alone proves neither writer inactivity nor model consumption.
If native shutdown cannot be observed, document explicit stop/reconciliation.
A stale callback may stop only its original workers; it cannot act on the newest
registration. Same-process switches follow observed actual root changes.

Capture native origin/database/service location in ignored local history bindings,
never portable metadata or credentials. Resume/export/import using the actual
receiving profile and official APIs/standalone export/import as appropriate.
Verify readback, imported context/new turn and suffix. A scoped history helper
is allowed only for an actual sync/materialization; it is not a running owner or
a service started by probe/message. Distinguish absent history from generic CLI/
HTTP failure, and preserve strict read-only preview limitations.

## R2 - Acceptance

Record exact tested harness version, OS, supported features, commands and reproducible evidence. Use sanitized fixtures and isolated native sessions. Test register, check, message, run, stop and history import/export. Fail closed when identity, liveness or delivery safety cannot be established. Document unsupported features; do not advertise unverified behavior.
## R3 - Package boundary

Implement the common Harness interface in harnesses/opencode/adapter.py. Keep native discovery, probe, launch, delivery, history read/write and configuration inside this package. Include plugin.ts and any required harness-specific helper resources in the same package. Use the common portable event model. Do not modify the common services to handle this harness. Verify that the wheel contains the resources and the configure method installs them at the native paths specified above.

