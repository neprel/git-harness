# Git Harness

Deterministic CLI for local coding agent sessions. Product development runs
from this `works/` directory; project specifications and task records live in
the parent repository.

The CLI uses typed command and adapter contracts. All ten
commands provide help and validate arguments. `init` supports explicit registration
and verified adapter discovery; `check` reports availability without mutation.
`message` validates ownership and routes through the selected adapter, with
verified safe tmux fallback only after definite non-delivery. `stop` stops verified
trigger workers and preserves the harness/history. `stop --gc` finds this user's
watcher/timer processes across targets and collects verified orphan workers,
including those with removed registrations. Current workers are preserved;
unknown evidence is reported and skipped. `stop --gc --target PATH` restricts
cleanup to one target, and cannot be combined with stop selectors or hook mode.
It does not scan the disk for abandoned files. `sync` and `run` use shared
portable-history and interactive-launch operations through the adapter contract.
`prime` prints short usage. `config` preflights adapter-owned local integrations,
then installs managed instructions and ignore rules. With no verified configurable
adapter it returns unsupported without writing. See [configuration](docs/configuration.md).
`timer` provides monotonic intervals and timezone-aware cron schedules through
shared worker ownership and delivery; see [timers](docs/timers.md).
[Filesystem watchers](docs/watchers.md) batch matching changes, including hidden
paths, with bounded overflow/rescan and the same ownership/delivery checks. Shared [canonical history storage](docs/history.md)
supports durable checkpoints and recovery. OpenCode 2.0.23 has a Linux TUI
registration/probe configuration and native queued messages, tested on Linux
ARM64 with the installed wheel. Installed first-start `run` is also verified for
regular and nested project directories with default/custom registration names.
Linux history reads can checkpoint an enrolled session through its captured live
backend, including a former session after a TUI view switch. An unchanged repeat
adds no events. New managed bindings retain a noncredential origin and can read
through an already-running matching replacement service. In-memory history stays
bound to its original live instance; older bindings retain live-only access.
Unverified backend origins remain uncertain; a generic failed export is
not proof of missing history. An exact verified native absence response can
attest a missing SID. With a valid canonical copy, public sync restores a fresh
SID and reuses it; Core then loads that restored context and accepts a new turn.
Saved-session `run` is verified after normal view
exit while the captured backend remains alive: the same session loads its prior
context and accepts a new turn under a fresh Core activation. Native history
imports use a fresh session on a verified running managed service, with exact
readback, projection/loss accounting and durable candidate recovery. Installed
CLI import/recovery and a receiving native TUI with prior context plus a new turn
are verified with a synthetic source; this does not establish a native cross-harness
Core migration. With positively ended known backends, actual history commands can
use bounded native standalone helpers for the exact saved persistent database;
strict cold previews refuse before native initialization. Core run after a normal
backend stop is verified to resume the same SID and prior context, with a new
turn and normal native service startup. macOS native integration is not advertised.
See [configuration](docs/configuration.md) for the exact scope and TUI quit cleanup
limits. OpenCode and Pi integration resources are included in the installed package.

Codex 0.165.0 supports owned run/resume, native idle wake and busy queue, selective
hook configuration and history import/export on the verified Linux ARM64 native
build. Other platforms/builds and arbitrary managed native sessions are unsupported. See
[configuration](docs/configuration.md) for exact platform/build, trust and direct
native-session cleanup limits.

Claude2.1.295 supports owned run/resume, read-only observation, history import/
export and selective configuration on verified Linux ARM64. In an ordinary TUI
with explicit native Channels opt-in, messages use Channels first: possible
writes return `uncertain` (exit5); busy input defers (exit3), without a native
admission or queue claim. Normal direct End syncs enabled graph-v3 history and
stops the original owner's workers after the MCP child dies. Legacy graph-v2
streams retain ordinary history and refuse channel interpretation changes. Safe tmux fallback retains
the accepted idle120x40 manual composer checks and only follows definite native
non-delivery. `run` keeps its existing argv; it does not automatically enable
Channels. See [configuration](docs/configuration.md) and [history](docs/history.md)
for native consent, original receipt, clear and captured-profile boundaries.

| Harness | Verified native version/platform | Delivery scope |
| --- | --- | --- |
| Codex |0.165.0, Linux aarch64 | Owned native idle wake/busy queue |
| Claude |2.1.295 glibc, Linux aarch64 | Explicit Channels idle native delivery with uncertain admission; busy refusal; verified idle safe tmux fallback |
| OpenCode |2.0.23, Linux aarch64 | Configured owned native queue |
| Pi |0.80.6, Linux aarch64 | Existing TUI idle/busy follow-up; always uncertain admission (exit5) |
| Antigravity |1.5.20, Linux aarch64 | Configured existing TUI native idle/busy delivery; narrow safe tmux fallback |

Support is limited to the listed versions and configured modes. Portable CI runs
on Linux and macOS with Python3.11/3.12/3.13; native acceptance runs in isolated
Linux ARM64 Docker containers. History verification combines twenty synthetic
Core/codec directions, per-adapter native proofs and one all-five native Core
cycle, not twenty native pair runs. Native test fixtures provision Node22.19.0.

Antigravity uses its pinned standalone artifact, configured native status command
and local hooks. It supports exact-ID resume and native history transfer with
explicit losses. Ordinary no-worker checkpoints are best effort: both initial
registration and an observed missed registered attempt can leave context only in
Native history until explicit sync or a later paired turn. See
[Antigravity setup and limitations](docs/antigravity.md), including the exact
terminal layout and unobserved automatic-compaction identity boundary.
Displayed trigger replies can be absent from Native persisted history and therefore
from portable history; this is not a lossless copy of everything shown in the TUI.

```sh
uv sync --locked --dev
uv run --locked git-harness --help
uv run --locked python -m git_harness watcher --help
uv run --locked pytest
uv run --locked ruff check src tests scripts
uv build
uv run --locked python scripts/verify_distribution.py
uvx --from ./dist/git_harness-1.0.0-py3-none-any.whl git-harness --version
```

Installing `git-harness` also enables native `git harness` through Git's external
command discovery. Both forms work outside a Git repository. No Git alias or
additional wrapper is installed. For example, after `uv tool install git-harness`,
run `git-harness --version` or `git harness --version`.

Python 3.11 or newer is required. The runtime dependencies are watchdog,
croniter, unique-namer and psutil; there is no model SDK or inference dependency.
Tests, coverage and lint tools are development dependencies only. No publication
is authorized by a local build.

Run `git-harness COMMAND --help` for each command's options and defaults.
Target commands default to `--target .` and a `15s` operation budget, except
`stop` which defaults to `5s`. `config` and `prime` reject target options.
`--verbose` and `--quiet` conflict. Durations require ms, s, m or h; only
`--unavailable-timeout` accepts zero and `never`. Watcher paths are required;
timers require exactly one interval or five-field cron expression.

The only package-defined public environment settings are `GIT_HARNESS_DIR`
(`.harness`), `GIT_HARNESS_FILE` (`agent.json`) and
`GIT_HARNESS_HISTORY_MAX_SIZE` (`256K`, 262144 bytes). Empty/invalid settings
fail with exit 2. Names must be single components; history sizes are positive
integer bytes or K/M binary units. Values are snapshotted at CLI startup.
Native discovery defaults are intentionally unresolved until execution has
verified a session; no endpoint, native ID or local timezone is guessed by
the parser.

`run` returns the interactive child's exit status (signal exits use 128 + signal).
Its timeout bounds init confirmation, not the interactive child's lifetime.

Exit codes for other operations: 0 success, 1 failure, 2 invalid arguments/configuration, 3 confirmed
unavailable or deferred, 4 unsupported, 5 timeout/uncertain delivery, 6 conflict.
Transport acceptance does not prove that a receiving agent processed a message.

See [configuration](docs/configuration.md), [workers](docs/workers.md), [delivery](docs/delivery.md), [registration](docs/registration.md), [interfaces](docs/interfaces.md), [testing](docs/testing.md) and
[third-party notices](THIRD_PARTY_NOTICES.md). Portable model adaptation retains
session-migrate's MIT notice; native converters are not runtime dependencies.

The repository-only test foundation supplies synthetic native histories,
fake time/executables/processes and a deterministic loopback protocol provider.
Tests, provider, provisioning scripts and native locks are excluded from both
wheel and sdist. The explicit native entry point fails closed on missing
isolation or prerequisites; see the testing guide for candidate pins and the
current macOS/Linux verification limits. No native support claim follows from
the portable suite or a version-only gate.
