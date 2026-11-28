# TASK-011 embedded route source assessment

Source-only assessment of existing Codex0.165.0 at360319d8, requested by manager
following the readonly installed-product checkpoint. It does not select a new
product default or authorize another native launch.

## Established source facts

- `tui/src/daemon_startup.rs` exclusion explicitly recognizes `--no-daemon`;
  explicit embedded launches do not discover or start a managed daemon.
- `tui/src/lib.rs` start_app_server passes Embedded to
  start_embedded_app_server, using InProcessAppServerClient::start. The embedded
  session source is cli. This differs from the managed native TUI metadata source;
  no single source string is a universal TUI filter.
- `tui/src/app_server_connection.rs` Embedded rejects remote connection:
  "embedded sessions have no remote connection". The currently implemented product
  UDS RPC client therefore is not an established embedded reachability path.
- `hooks/src/registry.rs` Hooks::new reads std::env::vars_os from its executing
  native process. `command_runner.rs` replays the snapshot for hook commands.
  Embedded execution is a source-supported candidate for actual TUI caller-env
  inheritance; PID ancestry and exact selection need native observation.
- `tui/src/session_queue_commands.rs` explicitly rejects --no-daemon queue without
  an explicit remote endpoint, to avoid a separate server writer. Therefore the
  embedded route must not run ordinary codex queue as a presumed native transport.
- `core/src/session/handlers.rs` shuts down session runtime/async hooks before End,
  then shuts down live persistence. SessionEnd still only supplies SID/cwd/path/
  reason. No new callback-generation field is invented by embedded mode.

## Minimum possible scope and limits

A bounded source-supported experiment can observe one explicit embedded new TUI
and a later normal same-ID resume in a fresh TUI process, using private generated
selection markers and read-only Start/End recorders. Verify actual native parent
PID/birth/executable, recorded launch cwd/selection/SID, native history prefix,
normal exits and no managed daemon. This would establish only process/environment
facts and native resume for that route. It must not claim integrated registration,
immutable callback pairing or safe message admission from those facts alone.

Before product launch/configuration chooses this mode, the manager must assess
whether it is an approved implementation detail or requires an owner decision.
Do not silently alter ordinary managed-mode launches. No such change is made here.

Safe tmux delivery is also unproved for embedded mode: shared transport ownership
and pane existence are insufficient. The adapter needs a current exact session,
activity/approval and input-buffer attestation under FEATURE003 before reporting
safe_terminal. Existing readonly managed RPC does not supply embedded state.
Absent that evidence, delivery remains explicitly unsupported/deferred, never
blind terminal injection or a queue through a separate server. This is a limitation
map, not proof that no supported native interface exists.

Same-process session switch/resume and delayed old End still require the existing
FEATURE006 runtime guard. Exact TUI PID can distinguish separate TUI processes,
but does not by itself distinguish multiple backend lifetimes inside one TUI.
Retain the falsified inode finding; no new broker, generation framework, lock
mutation or common contract extension is proposed.

## Proposed next bounded objective (not executed)

After readonly evidence assessment, coordinate exactly two explicit --no-daemon
TUI launches (new then same-ID resume), same pinned image/audit/fixed mock provider,
only synthetic markers and fresh private homes, normal trust consent, no config
bypass. Record actual hook stdin/environment/parent process, native version and
prefix, optional existing control endpoints without starting a server, and normal
shutdown. Use existing invoke/outer bounds; do not increase timeouts or add queue/
tmux/lifecycle mutation scenarios. Prepare exact frozen fixture and original
reviewer preflight only after manager agrees this concrete objective.
