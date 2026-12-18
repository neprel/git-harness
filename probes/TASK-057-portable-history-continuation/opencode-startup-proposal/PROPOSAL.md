# TASK057: one existing OpenCode startup diagnostic

Developer/1, 2026-12-17. Read-only proposal requested by manager after the bounded Git fixture increment. No build, acquisition, Native execution, signal, CI or owner-state access is authorized by this document. Git fixture source receipt is `646dc0e0e8a5eb63da282d75cfa18377b8d0204284390c09c0b0cde7b90ef004`; its independent review is pending. Runtime remains the accepted R3 implementation. TASK057 stays WORK.

## Exact scope and identity prerequisites

Run ONE existing `tests/native/test_opencode.py::test_launch_configuration_and_nested_targets` on isolated Linux/aarch64 Docker using the unchanged foundation Dockerfile and supported `NATIVE_CLIENT=opencode` provisioning branch. Preserve all four existing cases, assertions, existing local provider and syscall confinement audit. No full cycle, other OpenCode node, retry, hosted CI, new instrumentation, wrapper, observer, scenario, dependency, timeout or source change.

After manager sequences execution, freeze the reviewed current full440 source map. Build a fresh installed wheel in the unchanged Docker recipe; record wheel SHA256, image identity, manifest, exact latest OpenCode version/archive integrity/executable hash and pinned Node identity. Compare all112 installed runtime/resource bytes with frozen source and wheel using read-only file inspection, without invoking a Native executable for version/help. Old 1.0.5 archives/images do not qualify this implementation. Do not overwrite works/dist or rebuild release archives for this diagnostic. A failed prerequisite blocks Native execution.

Proposed commands from works/, NOT executed:

```sh
docker build --no-cache --build-arg NATIVE_CLIENT=opencode --file tests/native/Dockerfile.foundation --tag git-harness-task057-opencode-startup:diagnostic .
docker create --name gh-task057-opencode-startup --network none --dns 127.0.0.1 --init --cpus 2 --memory 2g --pids-limit 256 --cap-drop ALL --cap-add SYS_PTRACE --cap-add NET_BIND_SERVICE --add-host api.anthropic.com:127.0.0.1 --add-host platform.claude.com:127.0.0.1 --security-opt no-new-privileges --workdir /workspace/works --entrypoint /usr/local/bin/uv git-harness-task057-opencode-startup:diagnostic run --locked --offline --no-sync pytest -o addopts= -m native tests/native/test_opencode.py::test_launch_configuration_and_nested_targets --native-client opencode --native-manifest /opt/native/manifest.json --basetemp=/tmp/task057-opencode-private --junitxml=/tmp/task057-opencode-private/junit.xml --native-progress-report=/tmp/task057-opencode-progress.json
docker start --attach gh-task057-opencode-startup
```

Use a unique unused owned container identity; an existing name is a blocker, not permission to remove it. Acquisition is data-only in the existing build; Native runs only in network-none execution with dummy credentials/local mocks and existing denial/audit controls. No host Native executable or owner profile/config/history/credentials are mounted or used. Standard pytest basetemp survives test return in this retained container. The private Native workspace is an existing TemporaryDirectory and may disappear on return; collect necessary existing files while it still exists. Raw container artifacts and Docker output remain private; copy to a fresh host directory mode0700, preserving raw bytes/hashes, before container removal. No provider payload or transcript is placed in shared probes.

## What startup actually means

`cases_controller.py` writes progress `startup` before pty.fork. Each of first-explicit, second-explicit, default-directory and custom-directory uses that same coarse phase. Before `readiness`, it waits in this order:

1. A cases.jsonl row for the current label containing BOTH `pid` and `directory`; then validates directory, native parent PID and selected registration environment.
2. Literal TUI bytes `Ask anything` AND `Build` in the existing in-memory transcript.
3. Echo of the fixed `LAUNCH_INPUT_<label>` after typing it; then sends Enter.
4. The selected registration file exists.

The existing plugin records `context.location?.directory`. JavaScript omits an undefined value from JSON, so a row with pid but no directory would keep predicate1 waiting. This is a testable hypothesis, NOT a diagnosed API defect or authorization for a compatibility change. Hosted run50010360696 was cancelled at coarse startup; its exact call/cause remain unknown.

## One read-only evidence capture if waiting

Inspect only this diagnostic-owned container and its existing files: progress JSON; pytest basetemp opencode-evidence/cases.jsonl, provider-count.json and native.trace; the exact temporary workspace's Core launch/diagnostics records and existing Native logs; and owned process PID/birth/parent/cwd/status. Read only the nonsecret current-case and selected-target classifications from those owned process environments; do not export a full environment. Record which four-case label is current, presence/absence of directory key, routing/registration state and provider request count. provider-count.json is written atomically only after an existing _chat call; absence alone is not a fabricated zero-count proof. The network trace covers connect/send destinations, not Python stack or TUI contents. No PTY reads, debugger, stack attachment, extra trace, global process census, live observer or wrapper.

The plugin's route rows and provider counts can narrow the state, but a valid pid/directory row plus home route cannot distinguish the literal-TUI wait from fixed-input echo. Report that limitation. Do not equate elapsed time, a coarse phase or lack of provider activity with an exact blocked call.

The raw transcript exists only in the controller's bytearray until existing cleanup. Per-case .tui.bin is written after normal case cleanup; controller.json and failed-case.tui.bin are written near the end of the outer finally. Captured stdout/stderr likewise return through run_audited_client only when its controller/tracer returns. Persistent basetemp does NOT make that in-memory frame visible while blocked.

## Proposed interruption and cleanup boundary

Manager must sequence this diagnostic's interruption as part of an execution grant. After capturing the existing live artifacts above, one SIGINT to the exact verified diagnostic Python cases_controller PID (never the Native TUI or a host process) can request Python's existing finally cleanup. If cleanup completes, preserve failed-case.tui.bin/controller.json and the existing failure stderr/traceback; KeyboardInterrupt may identify the original wait line. This is an interruption diagnostic, not a successful test result. No repeated signal or retry is implied.

Cleanup itself calls exit_tui, whose /exit echo and process-exit waits are unbounded. It may block before transcript/controller publication, and the final traceback may therefore remain unavailable. In that case preserve all available private state, label the attempt INCOMPLETE and the exact original call UNKNOWN, and use only separately sequenced owned-container TERM/KILL/removal cleanup after evidence export. Do not add instrumentation to force an answer. Verify owned container absence; preserve private artifact location, modes, hashes and any cleanup limitation.

If the single node completes normally, require its existing four-case/provider/network/lifecycle assertions and record that it does not reproduce the hosted wait. If it fails, record the first concrete failure and whether controller/provider/native execution had begun. Either result must distinguish observed facts from hypotheses and must not trigger a full cycle or CI automatically. Return the bounded finding to manager before any product or fixture correction.
