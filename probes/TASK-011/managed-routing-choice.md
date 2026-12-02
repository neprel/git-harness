# TASK-011 source choice: native managed queue versus embedded terminal

Source-only assessment requested by manager. No service/backend/TUI started,
no native test authorized/executed here, no mode/default/public change. Statements
about unavailable channels are limited to the inspected pinned0.165.0 paths.

## Native managed queue is a real existing route

Earlier native-tui-queue3/native-busy evidence already demonstrates actual local
provider idle wake/busy behavior, with qualified owned updater cleanup. It is not
merely queue acceptance. cli/src/queue_cmd.rs delegates to
`tui/src/session_queue_commands.rs`; that code submits existing native
`thread/queue/add` with exact thread_id, text input and client_user_message_id.
A backend-directed message does not need current foreground TUI or empty composer.
It still needs exact registered backend PID/birth/peer, SID/root/cwd/home, current
loaded/direct-input/activity checks, required ownership and delivery result guards.
Existing private readonly /rpc client has verified peer/version/home/read checks,
but does not implement queue admission. CLI queue's implicit startup path cannot
be assumed safe during delivery; use a proved existing endpoint/API without
launch/fallback, rather than blindly invoking default queue discovery.

## Why inline hooks do not currently carry Core selection through the TUI

- core/config.schema.json7966-7972 confirms native inline hooks exist. This does
  not prove each TUI invocation forwards them to an already running daemon.
- tui/src/daemon_startup.rs90-125 rejects unrecognized -c keys, custom loader and
  strict/bypass choices from implicit managed reuse. Its allowlist permits a few
  boolean tui/features values, not hooks or arbitrary selected-file strings;
  --profile also excludes reuse. Configuring hooks inline for this route changes
  the chosen backend mode or errors rather than proving managed per-launch routing.
- tui/src/app_server_session.rs1968-2049 forwards a SessionFlags allowlist into
  thread parameters. It omits hooks, even when an explicit remote connection
  avoids the implicit-daemon choice. Generic thread/start.config in the wire type
  is not evidence the ordinary CLI forwards an arbitrary hooks field.
- hooks/src/registry.rs78-99 snapshots std::env::vars_os in the actual executing
  backend and retains it on reconfiguration. command_runner.rs447-495 replays that
  snapshot plus handler env, not the later TUI's environment. A private selected
  value left in a reused daemon is not the later Core invocation's selection.
- Fixed per-project native hook files cannot distinguish two Core files sharing
  the same native cwd unless an independently bound selection channel exists.
  Do not invent one by reading today's descriptor or choosing a default fallback.

## Existing per-client socket/address controls

Official CLI main.rs975 accepts `--remote unix://PATH` (also websocket forms).
TUI lib.rs1054-1097 chooses an explicit Remote/LocalDaemon endpoint with no embedded
fallback for explicit default-daemon connection. app_server_connection.rs connects;
it does not ensure a new server at that arbitrary address. Native resume can use
that connection; it does not itself establish who started or owns that backend.

Native `codex app-server --listen unix://PATH` exists (CLI main.rs577-602 and
app-server-transport transport/mod.rs). It starts a standalone native service;
using it would require separately starting/owning/cleaning that backend then
connecting a TUI, not merely adding a proven per-client ensure flag to the current
single-TUI LaunchPlan. We have not done that or assumed its session/lifecycle proof.

Managed `codex app-server daemon start` has no socket option (main.rs659-713).
app-server-daemon/src/lib.rs::Daemon::from_environment352-368 resolves CODEX_HOME
then app_server_control_socket_path; transport/mod.rs67-73 derives its fixed
app-server-control path below that home. No per-client custom-socket ensure or
startup env override is present in these inspected entry points. `--sock` belongs
to the proxy connector, not daemon start. The separate custom --listen capability
is real; claiming its TUI-owned environment/automatic lifecycle is still unproved.
No CODEX_HOME clone, broker, custom service launcher or native process census is
implemented or proposed as an already authorized workaround.

New official source blobs/licenses and exact Git/SHA manifest are retained in
managed-routing-source/. Initial guessed transport.rs source URL returned404;
actual module is transport/mod.rs and its verified source is retained. This was
source retrieval only, never a native launch or an endpoint experiment.

## Manual native tool context is a candidate, not current support

protocol/src/shell_environment.rs150-172 applies shell policy then overwrites
CODEX_THREAD_ID with the supplied native thread ID. app_server_session's forwarded
allowlist includes shell_environment_policy, but hook runtime does not consume
that tool policy. Neither fact proves automatic SessionStart receives the Core
selected file. The exact native tool execution path/context must be tested before
manual init is enabled; never mutate shell state to manufacture a proof.

A minimal separable candidate is **manual/independently selected Core target plus
verified managed SID/backend**, then native queue to that exact backend. That
could use the existing manual-init/target contract, actual native tool context and
readonly peer/thread checks, with no foreground/composer requirement and no new
common API. It needs a concrete private helper and objective native proof before
support claims. Legacy Core still refuses another SID while its backend owner
lives; per-thread state is not permission to bypass that guard, and unknown reload
need not create a generation/registry. Unpaired End must keep refusing mutation.

## Decision boundary

Currently proved islands are embedded exact-selected-file registration and managed
native queue wake. Embedded terminal submission remains unproved; automatic
arbitrary Core-selected-file handoff into a reused managed backend remains unproved.
The source-only per-launch socket check does not close that gap with one existing
ensure flag. A new native endpoint-launch lifecycle would be a separate mode/
implementation decision and needs its own actual proof, not an inferred shortcut.
Manager should select either the existing manual-managed candidate for separable
progress or a concrete reviewed mode/support-boundary proposal; no owner waiver
of safety or automatic cleanup is inferred. Stop adding unknown-only terminal
validators. No new native campaign or default change is authorized by this document.

## CHANGE-008 executor source consistency check

Manager requested checking the concrete proposed change, not independent approval.
The proposal matches inspected native commands, explicit endpoint/no fallback,
preserved actual home/cwd/config, existing Core socket persistence and descendant
child/lease/CAS contracts. Original receipt capture can use register's returned
label plus the independently verified original backend PID/birth/runtime ID;
no current-label reconstruction or new common/persisted interface is required.
Standalone server signal/drain support exists; endpoint peer/routing is not owner
or writer authority. Embedded argv guards must remain separate. No confirmed
source contradiction prevents presenting this as a conditional mode option.

Three points must remain clearly qualified:

1. Register-before-first-turn means a bootstrap that does not require inference or
   an initialization prompt, with idle-before-input acceptance. Native thread
   creation precedes the TUI's optional initial message in inspected source, but
   the supervisor's readonly root observation/register can race fast foreground
   user input. Source alone does not prove an absolute input barrier. If the change
   intends a mandatory ordering against every input, that needs a concrete native
   barrier/proof; do not silently invent PTY/input interception or claim source
   establishes it. Ambiguous/no root must refuse rather than manufacture a turn.
2. Final sync before native drain is not automatically the final durable record.
   Preserve the proposal's explicit ordering verification: graceful native thread
   shutdown/flush and the final captured-origin read must be settled before calling
   a final checkpoint successful. On failure still attempt original-owner worker
   stop and bound only owned child cleanup; forced outcomes remain qualified.
3. Two supervisor-owned root children do not imply the native harness has no normal
   tool/worker descendants. Keep the intended fixed backend+TUI composition and
   explicit owned cleanup scope, not a false global child-count or writer claim.
   Existing per-home startup lock is not a lifetime native writer exclusion.

Cold/bare-descriptor origin is also correctly a gate: while backend lives its
verified process/peer and preserved actual home can supply origin; startup/final
captured context can feed existing history_context checkpoint storage. Actual
persistence/recovery must be demonstrated before claiming cold run support, rather
than adding speculative fields. The startup receipt is not native SessionEnd data.

No implementation/native run/default change or approval follows from this check.
Private owned-pane component is frozen at b3fce6f and submitted be6587d, with no
more validators. All executor checks/containers/native resources are ended/clear.

D1 persistence selection is now explicit in codex-mode-cleanup-decision.md:
reuse private descriptor-keyed owner proof with bounded committed-source context
slots. No new NativeSession Target path or Codex file. This replaces the earlier
proposal's deferred choice; exact fields/public-private boundary/code points,
commit/crash retention and no-checkpoint/harness-switch/cwd cases are stated.

D1 current CHANGE-008 recheck: chosen B is source-feasible with no interface field.
Exact serialized slot is six keys {target,descriptor,boot,owner,launch_directory,
history_context}; harness/SID/needed endpoints derive from map key/original
snapshot. Both legacy and enrolled-other-harness proof publication need carry-
forward before their existing proof/intent digests are sealed. Existing owner and
explicit user-stop paths must not acquire any origin-validation dependency.
