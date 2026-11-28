# Absent-backend startup: source-only ordering assessment

TASK-013 remains incomplete. Existing FEATURE-002 saved-session run and FEATURE-005 continuity requirements still apply when the backend is absent. Approved CHANGE-006 solved reconnect to an already-running matching service, not backend startup; this is not an exclusion from the requirement. No product edit/native execution/campaign in this assessment. Sourcebf3 behavior and current contracts examined after reviewer-accepted typed-absence/same-target restore component.

## Official native paths

Pinned0fd7e2829449b052abf0078666669302923d77af/OpenCode2.0.23 source; four narrowly fetched blobs and upstream LICENSE verified against the existing exact commit tree, recorded in source-manifest.json. Existing native-source files remain original references.

- native-source/packages/cli/src/commands/handlers/session/export.ts resolves ServerConnection before official client.session.export. There is no offline database export in this handler.
- native-source/packages/cli/src/services/server-connection.ts: explicit `--server` only connects; `--standalone` or disabled managed config starts a standalone server; managed resolve calls Service.ensure, including the no-existing-compatible-service branch. Thus CLI export is not a read-only workaround for an absent backend. It can start a service and cannot be used from product read/probe/preview.
- source/packages/cli/src/commands/handlers/service/start.ts explicitly calls Service.ensure(ServiceConfig.options()). This is the smallest official native startup command to consider for an actual authorized run; it is a mutation, not a harmless reader.
- source/packages/cli/src/services/service-config.ts derives registration file from actual Global.state/channel, reads actual native Global.config/service configuration and passes its env to the native serve command. Startup configuration can affect effective database. Existing saved origin records actual service-file/database/version, not a reserved config/data-root schema. Do not invent those fields or overwrite the native configuration to force a match.
- source/packages/cli/src/run/{index.ts,run.ts} and native session-target behavior do not provide an offline identity/prefix attestation. Earlier actual native evidence shows an absent requested SID can fall back to a fresh session on first input; invocation of `--session ID` alone cannot prove restore. Do not bypass verified readback to delegate the problem to the TUI.

## Product ordering that blocks an existing-interface-only implementation

works/src/git_harness/launch.py prepare selects target/harness then calls guard before adapter.launch. guard probes selected/retained/saved-context writers. synchronize then reads/checkpoints the authoritative source and validates the destination before another guard and construction of the LaunchRequest/LaunchPlan. This same prepare function serves `run --print` and actual run. interactive spawns only after those read-only checks plus final under-lock verification.

OpenCode origin.connect/read/probe require a verified running matching backend. When none exists they correctly remain unknown/exit5, not MissingHistory. Actual DB row absence cannot be attested without the official native API. Therefore Core exits before reaching either adapter.launch or the native TUI that would ordinarily ensure a service. An argv wrapper in the existing LaunchPlan is too late; changing launch() to start a service is both too late and would affect preview. Reusing configure/read/probe for startup changes their existing semantics. Smuggling a mutation authorization flag through opaque history_context or an inherited environment flag would not preserve those contracts.

No existing official offline read or current adapter operation found that can solve this ordering while keeping read/probe/preview non-mutating. Merely treating a dead backend or absent service file as MissingHistory or inactivity would contradict verified native-origin/retained-writer safeguards.

## Minimum behavior/contract decision to coordinate

For actual interactive run only, an adapter-owned startup phase must be reachable after target/launch selection is fixed and before the first native guard/read that requires a backend. Existing identity/lease/CAS protections must still cover the operation; all ordinary post-start activity/history/prefix checks must finish before spawning the receiving TUI. Preview/read/probe/sync remain non-starting. A startup failure or mismatched native database/service/version remains uncertain, with no fresh-SID fallback. Native-specific start/config/profile behavior must stay in its adapter.

This requires a deliberate shared ordering/adapter contract decision; current LaunchRequest is a pure plan request with cwd/registration/environment/SID and no actual-vs-preview mutation phase. Do not implement a new generic hook/field/protocol or a concrete common OpenCode branch without manager/reviewer/owner handling of a substantial interface/ordering change. This report identifies the minimum need, not an approved API design. Existing NativeSession.history_context can carry known origin evidence, so no additional profile reservation/side registry is justified by this assessment.

Before choosing the exact change, resolve the bounded profile question: actual native ServiceConfig may supply environment overrides. Only start/accept the intended persisted service-file/effective database; determine how the official startup command selects those with existing user config and the known caller profile, and fail rather than opening/using a different session/database. Do not claim arbitrary different caller profiles or all retained origins are startable from the current minimal saved locator. Retained writer checks must not be skipped to make one destination start.

## macOS requirement and feasibility boundary

Metadata-only mac-feasibility.json confirms current host Darwin. The locked2.0.23 npm dependency already lists Darwin optional binaries; no new pin is necessary merely to investigate that package. Product capabilities/helper startup are Linux-gated and witness.peer_identity requires SO_PEERCRED. This Python exposes LOCAL_PEERCRED, but not SO_PEERCRED/LOCAL_PEERPID/getpeereid. No numeric peer-identity constant or equivalent OS behavior was guessed.

Existing native isolation can construct a sandbox-exec network wrapper for Darwin, but the mandatory positive child syscall audit verifier currently requires Linux+strace. sandbox-exec and dtrace are installed, strace is not; tool presence is not proof that the required Darwin child audit/positive-denial controls work. No native client, socket credential call, sandbox/dtrace command or external network probe was executed. Actual Darwin native acceptance needs coordinated peer-identity and mandatory-isolation/audit feasibility work before a native lifecycle campaign. Mac support remains required/open; source or portable tests cannot replace it.

## Requested coordination

Review the minimum actual-run-only startup ordering/contract need and native profile/config question; route any substantial common-interface decision through the required owner-approved change process. Keep TASK-013 in work with this concrete blocker; do not mark all native requirements complete or start another task on the assumption that backend absence is out of scope. While that decision is pending, the exact-source/macOS feasibility findings can support manager coordination without product changes or replaying completed native oracles. Preserve owner AGENTS.md/LICENSE.
