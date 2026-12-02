# TASK-011 private embedded registration component

Product commit: `a7ba0dc`. Public Codex Adapter remains unchanged and unsupported.
This component has synthetic/portable and installed-helper verification only; no
native process has executed this new helper. Existing native observations verify
the facts used by its conservative discovery candidate, not this integration.

## Implemented behavior and traceability

- FEATURE-007 R1/R2 and FEATURE-002 ownership: the private SessionStart path accepts
  only the pinned Linux ARM executable observed in the reviewed explicit embedded
  new/resume probes (`249c4f3`, independent `2dc8398`). Verify the actual direct
  parent PID/birth/liveness/uid/executable SHA, native cwd, explicit --no-daemon
  argument form, startup/resume SID, home, and bounded native rollout root.
  Reject ordinary managed/reused-daemon context, unknown arguments/build/platform,
  mismatched native metadata, and unavailable facts. No process-name inference,
  new native client, network connection, registry, generation or common API.
- Reuse existing Core `session.register` and legacy RuntimeOwner. An empty first
  target needs no predecessor or launch intent. Repeated same-process/SID start
  retains its label; a different SID cannot replace a live registration. Optional
  activation ownership is disabled. Returning A is not a new activation proof.
- FEATURE-002 target contract: private `launch_environment` copies Core's exact
  canonical `registration_path`, preserving its separate native launch cwd and
  parent environment. Hook discovery compares that private handoff with the actual
  native parent's snapshot. Invalid/conflicting handoff refuses before mutation;
  no fallback. Direct native startup uses existing configured DIR/FILE defaults in
  the actual nested launch directory. This does not wire a public launch plan or
  choose/change a native mode.
- FEATURE-006/007 config: private Python `hook_edit` builds `.codex/hooks.json`,
  using the existing isolated installed version/origin/source guard and selective
  command ownership. Preserve unrelated settings/events/groups/user commands/file
  permissions. Preserve native trust/feature configuration; do not auto-enable
  hooks or force terminal settings. Cold shell-quoted helper tests actually run
  installed Python; changed source digest refuses before dispatch. These tests are
  not a native Codex hook invocation or wheel-native configure acceptance.
- Reviewed process/End policy (`3b85b28`): native End has no original immutable Core
  label/receipt. The private entry attempts the history-sync guard then trigger-stop
  guard; both explicitly refuse. No descriptor lookup, history service or worker
  stop service is called. In particular, never substitute today's owner or invoke
  unguarded `stop_workers(expected_owner=None)`. Explicit stop/stop --gc remain
  user fallback, not evidence that automatic lifecycle acceptance passed.

## Native source evidence

The exact official pinned `protocol/src/shell_environment.rs` blob is retained
under `codex-source/0.165.0/`; URL/commit/blob/SHA in
`registration-environment-source.json`. Its exclusion list does not include the
new private selection name. Existing pinned hooks source confirms replay of the
native environment snapshot. Prior native probes used dummy selection keys:
inheritance of this actual production key still needs an installed native test.
Pinned `cli/src/main.rs` Subcommand declarations/aliases distinguish TUI prompt
arguments from native service commands, including `--no-daemon app-server`.
No source evidence is relabeled as actual execution of this component.

## Verification

71 focused checks passed (including real Core registration and cold isolated
helper guard); both new modules have all statements/branches covered in that
focused run. First 41 focused checks also passed; second expanded run 67 passed.
Full exact-source Mac/Linux/package results are recorded separately after finish.
No new native/TUI/tmux/inference execution is authorized or performed here.

## Remaining gates

Public discover/probe/launch/send/read/write/configure remain unsupported. Native
installed-helper/config/selected-file/Core proof, active prompt/modal/attachment
proof and postpaste ownership, delivery idle/busy, origin-persisted history routing,
and original End pairing/automatic cleanup remain unaccepted. Manual init from
CODEX_THREAD_ID is not implemented by this private SessionStart-only path. The
previous terminal parser is presentation-only. No task acceptance or default
behavior change is claimed.

Exact frozen `a7ba0dc` verification finished: **1959 macOS Python3.13.0 and
1959 Linux ARM Python3.12.12 portable checks pass**, five deliberately excluded
native tests each, no warnings. Actual branch percentages and all module metrics
are in `registration-verification.json`; both new modules cover all statements
and branches. Ruff,162-file format check,workflow lint,build and29 distribution
checks pass. All66 runtime files match committed source in wheel and sdist.
Isolated installed-wheel selective hook merge/idempotency, real cold shell helper
and both End refusals pass; hashes/commands in
`registration-package-verification.json` and reproducible
`registration-package-check.py`. Wheel SHA256
`5c2d5d4e15f0befec0b60cd968a7d07c4457b4ef6850d0b8f2f7cfa53bed5f78`.
All executor checks ended and Linux container removed; native clients0. This
closes only this component's portable/package verification, not native integration
or TASK-011 acceptance.

## Pre-native integer serialization correction

Source-only cross-check of pinned config.schema.json HookHandlerConfig.timeout
(type integer/format uint64) plus discovery.rs Option<u64> found Start timeout15.0
from Python duration conversion. Old23890ce9 fixture never executed and is not
cleared; preserved in314c11b and registration-native-preflight-first-manifest.json.
Product8815d6a emits integer15; actual generated/JSON-parsed Start and End integer
types are asserted in the installed-command regression. This fixes native wire
compatibility without changing timeout/default/launch mode requirements.

160focused/1982Mac3.13+1982LinuxARM3.12.12 portablePASS/5native deselections/no
warnings, Ruff163format/build29dist PASS;67source-wheel-sdistbytes exact/actual
isolatedwheel config+coldhelper/history checks pass. Frozen new wheel813678b6 and
capsule1577cb81/controllerbe679172/generatorcbbf52f2 are bound to8815d6a andimage885
in registration-native-manifest.json. All executor checks/containers ended/native0.
See hook-timeout-verification.json. New fixture bounds22view/65audit/120outer are
explicitly manager-approved for installed-helper/Core work (old dummy recorder
18/55), with no failed native attempt or authorized retry/increase. Original
reviewer exactpreflight still required before either of TWO native views starts.
