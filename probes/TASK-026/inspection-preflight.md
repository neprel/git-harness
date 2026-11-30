# TASK-026 finite offline CLI inspection preflight

**PREPARATION ONLY. No native execution is authorized or recorded.**
Owner-approved CHANGE-010/TASK-026 source investigation; manager requested one
coherent finite help/startup inspection. Original reviewer must assess the exact
manifest, then manager must authorize its execution. No automatic retry.

## Inputs and prerequisites

- Official Linux ARM64 CLI 1.5.20 pin and provenance are in source-checkpoint.md.
  Binary SHA-256: `30fad8ef4f3c725f52933c111aaea17c601b9a775873369a6c08ed472cd36b64`.
  Host data file: `/tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity`.
  It is never executed on the host.
- Existing private Python QA image:
  `sha256:91efc2935becd03542da0ae3fce08cde1f31ffbebe845375228f62d9b266bddb`.
  Docker inspect verifies arm64. No new image, OS package, dependency or build.
- ELF needs the AArch64 loader and standard glibc libraries: resolv, pthread,
  m, dl, rt and c. Static version requirements extend through GLIBC_2.26.
  Do not use ldd or invoke the client to check prerequisites during preparation.
- Reuse tests/support/native_isolation.py and workspace.py, plus their two
  package __init__.py files. No product package, wheel or adapter is under test.
- Exact source bytes and command/time/output bounds are frozen in
  inspection-manifest.json. Copy only those files and the manifest into a new
  private container. Before execution verify every input and binary hash again.

## One finite execution, if subsequently authorized

Use the existing TASK-027 Docker runner sequence with this smaller input set:

1. `docker create` with the image above, `--platform linux/arm64 --network none
   --init --cpus 2 --memory 2g --pids-limit 256 --cap-drop ALL --cap-add SYS_PTRACE
   --security-opt no-new-privileges --workdir /workspace/works --entrypoint
   /bin/sleep`, argument `infinity`. Start it and inspect: Mounts must be empty,
   NetworkMode must be none, and actual Image must equal the pin. No host mounts,
   DNS mappings, proxy, account state or published ports.
2. Copy a tar containing only manifest-listed source paths to /tmp; extract
   under /workspace using `tar --no-same-owner`. Create /opt/task026, copy the
   already verified data file to /opt/task026/agy, chmod that copy 0700. No native
   process is started by these steps.
3. Execute exactly once, with an outer timeout of 60 seconds:
   `docker exec CONTAINER env -i HOME=/tmp
   PATH=/workspace/works/.venv/bin:/usr/local/bin:/usr/bin:/bin
   uv run --locked --no-sync python -I -B
   /workspace/probes/TASK-026/inspect_cli.py --capsule`.
   Existing fail-closed runner verifies actual child IPv4/IPv6/DNS denial and
   positive child loopback tracing before Native. No disabled audit or empty-
   trace inference. Actual network trace is content-free (-v -s0).
4. Copy only /task026-evidence into a **new** probes/TASK-026/inspection-result
   directory. Preserve failures and export status. In finally remove the known
   container with `docker rm --force`, record its exact exit and verify removal.
   Record all Docker argv/exits in driver.json. If any native launch was attempted,
   this scope is consumed; no retry, help variant or new native command is inferred.

Native commands inside the audited controller are exactly:

| Order | Native argv | Limit |
| --- | --- | --- |
| 1 | `/opt/task026/agy --help` | 8 seconds; stdin /dev/null |
| 2 | `/opt/task026/agy agentapi --help` | 8 seconds; stdin /dev/null |
| 3, conditional | `/opt/task026/agy` | One ordinary PTY; at most 12 seconds |

A timed-out/forced help aborts subsequent commands. A completed nonzero help is
an observed result, not permission to guess commands. The third command occurs
only if the first help completed zero. It examines the existing approved
ordinary-TUI workflow; it does not implement delivery via a replacement.

The PTY has a controlling terminal and fixed 40x120 geometry, no tmux. After six
seconds it samples actual PID/birth and that process's listener metadata and
sends **one EOF control character**. No Enter, prompt, slash command, permission
selection, consent automation, agentapi invocation or message is sent. Failure to
exit is recorded as forced cleanup and a nonzero inspection result. No normal
exit or support claim follows from fixture cleanup. Known private groups are
reaped after each command; Docker finally cleanup confines remaining descendants.

## Private configuration and evidence bounds

Each environment is a generated HOME/work/XDG/temp root with a fixed OS Python
PATH, no inherited account/keyring/proxy/native variables. Before the optional
TUI only, set documented `modelProvider: "gemini"` in its private CLI settings,
`GEMINI_API_KEY=task026-local-dummy`, and documented GOOGLE_GEMINI_BASE_URL to
`http://127.0.0.1:9`. This deliberately **closed test provider endpoint** serves
zero responses; it is not a guessed native control address. No provider or
account endpoint is allowed. Any attempted outside destination makes audit fail,
even though Docker already denies it. No model prompt or model reply is supplied.
Do not add a mock response/endpoint, trust exception or account flag in this run.

Generate the documented workspace `.agents/hooks.json` schema with SessionStart
and Stop command handlers, timeout2s. The helper records only selected native
conversation/workspace/path fields, its PID/parent PID and booleans for presence
of native LS_ADDRESS/CSRF_TOKEN/AGENTAPI_EXE. No environment values, lastUserInput,
raw hook payload, token or native profile is exported. Up to8 helper records.
CLI documentation says app_data_dir defaults to ~/.gemini/antigravity-cli;
actual filenames/metadata remain to be observed, not assumed from App examples.

Per-file output/trace limit2MiB; terminal bytes are bounded to64KiB and exported
only as length/hash. Help output token-bearing lines are omitted before export.
Private profile evidence is relative filenames/sizes only (up to128), not file
contents, transcripts or SQLite rows. No native credential/history directory is
copied. Controller/audit limit40s; Docker command limit60s. A bound violation is
a failed/partial observation, never truncated passing evidence.

## Interpretation

This can establish actual help/agentapi command availability and observe ordinary
startup hooks/listeners/private files without inference. No hook means absence
in this bounded observation, not universal proof of no interface. A listener or
agentapi help is not proof of existing-TUI delivery, current ownership, queue
admission or import. Stop is not inferred to mean process exit. No Core worker,
timer, canonical history, receiving context, adapter, route, native CI or release
acceptance is claimed. Retain actual unknowns and report missing prerequisites
before any image/config/interface expansion.
