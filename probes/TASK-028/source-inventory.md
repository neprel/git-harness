# TASK-028 source and artifact inventory — developer/1

Inventory only; no implementation, client invocation, installation, hosted dispatch
or support claim. Product source is the accepted `fcfddb3830275cbb54218fa3618add2afcc35ab9`
checkpoint. CHANGE-011/TASK-028 independent specification review is pending.

## Official artifacts

[Reproducible inventory](inventory_artifacts.py) and [recorded facts](artifact-inventory.json)
check existing integrity-locked npm archive URLs with HTTP HEAD and read official
release/Node metadata. Nine npm URLs returned200. Binary bytes/hashes and actual
macOS behavior have NOT been verified. No installer was executed.

| Existing pin | macOS ARM64 and Intel source | Inventory result |
|---|---|---|
| Codex0.165.0 | Existing lock has `@openai/codex` aliases0.165.0-darwin-arm64 and0.165.0-darwin-x64 | Both archive URLs200; committed npm integrity retained |
| Claude2.1.295 | Existing lock has `@anthropic-ai/claude-code-darwin-arm64` and `-darwin-x64` | Both archive URLs200; committed npm integrity retained |
| OpenCode2.0.23 | Existing lock has `@opencode/cli-darwin-arm64` and `-darwin-x64` | Both archive URLs200; baseline variant is not required for this inventory |
| Pi0.80.6 | Existing `@earendil-works/pi-coding-agent` JS package plus locked clipboard0.3.9 darwin-arm64/darwin-x64 | Main and both optional archive URLs200; Node/native-addon execution unverified |
| Antigravity1.5.20 | [Official release](https://github.com/google-antigravity/antigravity-cli/releases/tag/1.5.20) assets `agy_cli_mac_arm64.tar.gz` and `agy_cli_mac_x64.tar.gz` | Release API advertises85,995,047B/SHA256361b26b1… and91,584,652B/SHA25657f24d70…; full values in JSON, not independently downloaded |
| Node22.19.0 | [Official checksums](https://nodejs.org/dist/v22.19.0/SHASUMS256.txt) list darwin-arm64 and darwin-x64 tar.gz | Exact official hashes recorded; current provisioner already pins ARM64 archive but not x64 |

The official Antigravity installer was read, not executed; its SHA256
62966c07365423bd4dc209355060744058fb30d60f5323e2d360e39de64e5042 matches
retained TASK-026 source evidence. Release API assets establish the exact old
version without guessing updater URLs or upgrading pins.

## Free hosted choices

[GitHub's runner reference](https://docs.github.com/en/actions/reference/runners/github-hosted-runners)
states standard runners are free/unlimited for public repositories and each
standard macOS runner is a fresh VM. It lists `macos-latest`/`macos-15`/`macos-26`
as ARM64 and `macos-15-intel`/`macos-26-intel` as Intel. Either architecture has
matching official client artifacts above. This is a runner choice, not a required
all-architecture matrix or permission for larger/paid runners. Record the selected
actual OS/CPU in future evidence. Capacity is not guaranteed: fcfCI two ARM jobs
were never acquired and were cancelled, with GitHub capacity annotations saved
under TASK-016/hosted-mainfcf/cancelled-macos-jobs.json. No rerun was requested.

## Minimum source gaps

| Area | Existing source fact | Necessary equivalent; behavior remains unverified |
|---|---|---|
| Provisioning/test entry | `scripts/provision_native.py`, `tests/support/provisioning.py` select Linux paths/ELF183/ARM addons; native capsules require Linux Docker/strace | Select the actual macOS pinned package/Node/addon and host OS test entry; preserve the same scenario/assertions, no container substitute |
| Codex | `adapter.py`/`registration.py` gate Linux ARM; `api.peer_credentials` needs SO_PEERCRED; `runtime._fd_owned` reads `/proc/PID/fdinfo` to bind actual writer locks | Darwin peer-process and actual writer/activity observations, preserving exact owner/SID/lock semantics; merely enabling platform is insufficient |
| Claude | `supervisor.supported_platform` gates Linux ARM; `metadata.process_key` and `import_activity` use `/proc` identity/namespace; Channels fixture reads `/proc/PID/fd/0` | Observe real Darwin metadata/process/TTY/lifecycle equivalents at the existing pin; no invented Linux pidDomain or inferred idle |
| OpenCode | Adapter/registration gate Linux; `witness.peer_identity` requires SO_PEERCRED PID+UID | Darwin native backend binding through the same existing local witness/API contract |
| Pi | `native.supported_platform` gates Linux ARM; Node executable hash is Linux-specific; `protocol.peer_identity` requires SO_PEERCRED | Pin the Darwin Node/native addon and verify same extension/owner/context/delivery outcomes with platform-equivalent peer observations |
| Antigravity | `native.SUPPORTED` and executable PIN bind Linux ARM binary; current/runtime hashes must match that pin | Verify official Mach-O binary and actual hooks/status/queuedMessage/history behavior; retain best-effort and displayed-versus-persisted limits unless actual proof changes them |
| Test observation/isolation | `native_isolation.run_audited_client` hard-requires Linux strace; capsules assert Docker/aarch64; Codex cleanup uses pidfd; Channels shutdown proof parses Linux syscalls | Existing `sandbox-exec` loopback confinement path exists, but hosted availability/actual denial and functional lifecycle/cleanup need verification. Use OS-appropriate observations for the same function, not identical syscall syntax |

Shared boot proof (`session.py`) and activation namespace already include Darwin
branches; they need no speculative new registry or platform abstraction. The
existing macOS portable suite is not proof these native gaps work.

The concrete blockers before claiming parity are real Darwin identity/activity
observations and existing private network confinement on the chosen free hosted
image. Report any missing OS facility or material interface/dependency correction
to manager. No new command, transport, history schema, dependency, security
framework, timeout policy or all-architecture requirement is proposed here.
