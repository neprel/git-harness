# Exact offline inspection preparation

Source e6340d1; inspection-manifest.json SHA-256:
`3e8961f17796b0490c86293528b589cdce293c2d750aa0db7a36d0c24ee7f3b7`.
See inspection-preflight.md for exact commands, conditions and limits.

PREPARATION ONLY: Native0, zero model replies, no accounts, native binary never
copied into the preparation containers. No runtime/product/registration change.

Verification from works/:

```sh
uv run --locked pytest ../probes/TASK-026/test_inspect_cli.py --no-cov -o addopts='' -q
uv run --locked ruff check ../probes/TASK-026/inspect_cli.py ../probes/TASK-026/test_inspect_cli.py
uv run --locked ruff format --check ../probes/TASK-026/inspect_cli.py ../probes/TASK-026/test_inspect_cli.py
```

Final:9 fake-boundary checks pass on macOS3.13 (0.03s) and existing private
Linux ARM64 image91ef (0.05s); Ruff/format and git diff --check pass. Final Linux
input hashes match manifest/current bytes; all preparation containers removed.
preparation-linux.json records the exact source hashes, commands, output and
removal. Initial8-check preparation and the9-check source before moving the
birth lookup inside cleanup are separately preserved. Initial lint formatting
findings were corrected before final checks. One Git add was attempted from
works/ with root-relative paths and refused; no file was staged by that command.

Checks exercise import/host refusal before process launch, exact argv/private
stdin and timeout without retry, changed-source binding refusal, conditional
zero-prompt TUI policy, no secret/user-content export, and a single EOF-only
terminal action with forced cleanup retained. All Native subprocess/PTY
boundaries are faked in these checks. They do not establish actual CLI behavior.

Docker image/loader/strace/Python/uv/psutil prerequisite inspection used only
Python/OS tools, without Native lookup or execution. No TLS/tmux dependency is
needed for this non-model metadata inspection. Artifact ELF dependencies and
normal Gemini provider configuration remain source/documentation evidence;
actual startup prerequisites are not claimed verified by running the binary.

Original reviewer exact source preflight and manager finite execution scope are
still required. Do not invoke any Native --help, agentapi or TUI yet. The closed
local provider endpoint returns no responses; a missing command, outside-network
attempt, output bound, timeout, hook absence or forced TUI quit remains an actual
qualified result and cannot authorize a retry or configuration expansion.

## Exact independent preflight review — reviewer/1, 2026-11-30

PASS sourcee6340d1/evidencee13de65, manifestSHA256
3e8961f17796b0490c86293528b589cdce293c2d750aa0db7a36d0c24ee7f3b7.
Independent9fake-boundary tests pass0.04s; Ruff lint/format2files pass. All7
manifest input hashes equal current bytes and exacte13de65 Git bytes. Read-only
Docker inspect confirms image91efc293 is Linuxarm64. Earlier independently
verified native pin remains30fad8ef; executor privateLinux9fakes/preparation
removal evidence inspected. Reviewer starts no container or native binary.

Reviewed exact controller/capsule/common isolation source and prescribed Docker
sequence. Finite scope: --help and agentapi --help,8s each, private DEVNULL stdin;
optional one empty ordinaryPTY only after firsthelp0 and no prior forced/timeout/
outputlimit. At most one EOF after6s,12s observation, no prompt/Enter/message/API
call/remote-control/model response. Help nonzero is observed, not permission for
a guessed variant. Actual native startup/loader/prerequisite behavior remains
subject to this qualified observation, never claimed proved by fake tests.

Existing common guard requires real child IPv4/IPv6/DNS denial and positive
grandchild loopback trace before launching the controller; attempted external
destinations fail even if denied. Networknone/no mounts/normal dummyGemini config
and closed loopback provider are within finite inspection scope. No proxy/TLS
exception/account grant/App-only substitute or new native control endpoint.
Per-file2MiB/terminal64KiB/file128/hooks8 bounds and40s audit/60s outer limits
retain partial/failure results. Owned private process groups are reaped and the
known container is removed in finally. Export metadata/help only, no CSRF values,
raw terminal/profile/history. Forced exit remains forced; Stop is not process-exit
proof. No supported native interface, delivery/import or adapter acceptance here.

This source preflight is ready for the manager's separate ONE finite execution
authorization against these exact bytes. It is not execution permission from
reviewer; no retry or broader native command is inferred. Preserve actual unknown/
missing prerequisites and original result on failure, and return for review.

### Focused copy-prerequisite correction review — reviewer/1

PASS40fe20d, copyfixmanifestSHA256
6d268d56b4ce27dd3ab66bae458ec480a328b8bfaa35643bc2916099db7089ec.
Verified all4 bindings, unchanged original3e8961f1 manifest and its7 source
inputs, and original failed-driver SHA256c67bf2d77d5edaf48bd0730b7339f14963817eee7895df0f0834423400b9ae42.
The sole setup change stages one fixed regular tar member opt/task026/agy with
mode0700 and extracts --no-same-owner instead of raw docker cp ownership.
Same chmod, native pin, image, caps, no mounts/networknone, controller/commands/
profiles/time/output limits and cleanup remain as previously reviewed.

Reviewed both syntheticUID501 and actualELF-as-data command records: exact91ef
image/cap-dropALL+SYS_PTRACE, root-owned0700 after extraction, chmod succeeds,
actualdata SHA25630fad8ef matches pin. Only Python/OS tar/stat/read/hash commands
executed, no Native entrypoint. Independently confirmed both preparation
containers absent with Docker inspect. This evidence closes the transfer
prerequisite; it does not verify loader/client/startup behavior.

No repeated unchanged9checks/fullsuite/build are necessary. Corrected finite
inspection is ready for separate manager ONEexecution scope using fresh
inspection-result-copyfix. No native retry authorization, capability/image
expansion or adapter acceptance from reviewer; original setup failure preserved.
