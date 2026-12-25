# OpenCode integration

## R1 - Native integration

Keep the existing project-local OpenCode TUI plugin and local official session
API. Configure actual cli.json/plugin discovery in each launch directory. Obtain
selected conversation/root and local endpoint from the running native plugin;
check/message do not launch a server. Native --session resume and official
export/import remain inside this adapter. Do not write shared native databases
or use a native release/binary allowlist.

Use a direct current-root/plugin query and managed in-process association, not a
persistent owner/activation record, enrollment/challenge, lease or proof ledger.
Verify root and descendants through actual Native metadata. Viewing a child keeps
the selected root and its workers; messages address that root. Background child
creation does not register a new agent. Observe a real unrelated root switch before
changing selection and reconcile only the captured prior session's actual workers;
public agent_id stays stable. Unknown ancestry is unknown for that action, not an
arbitrary root choice or a permanent launch prohibition.

After the FEATURE-003 advisory/Continue, use the chosen server's supported Native
same-SID resume/attachment. Multiple views of one server-owned session are distinct
from independent servers opening the same ID. No automatic fork or manufactured
new SID; an independent conversation is explicit. Closing/detaching one shared view
MUST NOT invoke SID-wide interruption/cancellation, stop the backend or terminate
other views. This replaces the previous managed normal-quit cancellation rule for
shared-view exit. Explicit user session interruption is separate and retains its
actual SID-wide Native scope; do not label it view-local cleanup.

Use the existing native prompt/follow-up API for delivery to that root. Preserve
real admission results, idle/busy semantics and uncertainty without retry. Root
view selection alone proves neither writer inactivity nor model consumption.
If native shutdown cannot be observed, document explicit stop/reconciliation.
A callback may stop only workers matching its captured actual process/session and
selected operation; it cannot adopt the newest selection. Same-process switches
follow observed actual root changes. No persistent cleanup generation is required.

Retain necessary durable native origin/database/service read context locally,
never credentials or duplicated live-owner proof. Cold export/read must not require
the old process, endpoint, boot or exit receipt to remain provable. Endpoint failure
is not proof of absent durable history. Resume/export/import using the actual
receiving profile and official APIs/standalone export/import as appropriate.
Verify readback, imported context/new turn and suffix. Preserve prior source data
and report unsupported or conflicting branches without silently merging them; a
superseded parent cannot republish itself or synchronize a different selection.
A scoped history helper is allowed only for an actual sync/materialization; it is
not a persistent service or a runtime started by probe/message. Distinguish absent history from generic CLI/
HTTP failure, and preserve strict read-only preview limitations.

## R2 - Acceptance

Record exact tested harness version, OS, supported features, commands and reproducible evidence. Use sanitized fixtures and isolated native sessions. Test register, check, message, run, stop and history import/export. Refuse an action when its required current identity, liveness or delivery safety cannot be established; do not reuse historical uncertainty as launch/durable-read admission. Cover same-server shared-view detach preserving another view/session, explicit interruption scope, cold reads, current-selection isolation and Native resume/refusal without automatic fork. Document unsupported features; do not advertise unverified behavior.
## R3 - Package boundary

Implement the common Harness interface in harnesses/opencode/adapter.py. Keep native discovery, probe, launch, delivery, history read/write and configuration inside this package. Include plugin.ts and any required harness-specific helper resources in the same package. Use the common portable event model. Do not modify the common services to handle this harness. Verify that the wheel contains the resources and the configure method installs them at the native paths specified above.
