# TASK-053 one Linux default-import diagnostic

Developer/1, 2026-12-17. Actual result: **FAIL, one test in 0.50 seconds**, before any audited controller or managed Claude invocation. The failure is `KeyError('elf_machine')` at `tests/native/claude/import_capsule.py:158`. This is a diagnostic preparation/fixture compatibility failure, not a reproduction or explanation of the prolonged hosted execution. No retry or correction was performed.

## Exact execution and payload

Source remained HEAD `bb25f110fb047c02ea9687bfb56afdcdfe5458b2`, canonical440 `a8b1803affcdbd28b784d27bd9d213304bc6fb9a0a8dbefdbf152acfe57ee31a`. The unchanged `tests/native/Dockerfile.foundation` was built once with `--no-cache --build-arg NATIVE_CLIENT=claude`. Its installed current wheel SHA256 is `9e6852e3b89a28bcc87443805804f92469cf5f5d09b806c388ba60ce27cbc94b`, identical to candidate1.0.5. All112 installed runtime hashes and all112 wheel runtime/resource files match frozen source. No source substitution or candidate replacement occurred.

Latest provisioning resolved Claude `2.1.351`, npm `@anthropic-ai/claude-code`, Linux aarch64. Executable SHA256 `32892dd1415644a5d5ddf9ff3ff0a362ae8f33d93f35a6bbd01abbe520e3b8d9`; npm lock SHA256 `76ad2adff4b40add18a326f23762235d9b7b90c0d0e906377c9a59258d573090`; Node22.19.0. Data-only inspection of the retained executable confirms ELF64 little-endian, e_machine183; it was never executed on the host.

The only test selection was:

```sh
uv run --locked --offline --no-sync pytest -o addopts= -m native tests/native/test_claude.py::test_imported_core_context --native-client claude --native-manifest /opt/native/manifest.json --basetemp=/tmp/task053-private-evidence --junitxml=/tmp/task053-junit.xml
```

It ran inside one private unmounted Linux ARM64 Docker container, Python3.12.12/pytest9.2.0, network none, loopback DNS, init,2CPUs/2GiB/256PID limit, capabilities dropped except SYS_PTRACE/NET_BIND_SERVICE, no-new-privileges, and the two established canonical Claude names mapped to loopback. No host Native, credentials, owner files, model service, custom instrumentation, observer, dependency or timeout was added. Existing fixture mocks and audit code were unchanged.

## Concrete first failure

Loopback/egress isolation passed: child loopback connected; IPv4, IPv6 and DNS attempts each returned ENETUNREACH101. `verify_client` verified executable/lock hashes without invoking a client. The next report-field comprehension reads Linux keys including `elf_machine`; the single-client manifest lacks that key. It raises before fixture Workspace creation, audit positive control, local provider, imported seed, controller or managed Native startup. Report `audited_root_invocations=0`; no inner phase, provider request or tmux association was established. The first cause is not a clock threshold or Native initialization failure.

Source explains the mismatch: `scripts/provision_native.py` adds Linux Claude `elf_machine` only in its `elif args.client == "all"` branch (lines107–114). The `--client claude` record contains platform/architecture and integrity fields but no `elf_machine`. Both ordinary and imported Claude capsules expect the field on Linux. The actual binary header is correct; the absent manifest field is the observed failure. No requirement or implementation correction is authorized by this result alone.

An initial host-side metadata summary also indexed the same missing key and raised KeyError; it did not modify the manifest or retry the test. The independent fixture report/JUnit establishes the actual test failure above.

## Comparison with required hosted CI

Hosted CI50010360696 functional Linux provisioning uses `NATIVE_CLIENT=all`; that path supplies the field. Its prolonged nonterminal step therefore cannot be attributed to this single-client manifest failure. No hosted inner-case phase or cause was established here. This diagnostic selected one imported-context test directly; hosted acceptance dispatches the required composed selections, with multiple cases and different private state. The diagnostic had no report bind mount; hosted workflow mounts only its report directory. No CI status query, retry, cancellation or second watcher was used.

The already-downloaded Claude *foundation* artifact for50010360696 records the same2.1.351/npm-lock but Linux x86_64 executable `cfd667c3c11e5d8678bc2230a69553bd3941332fb163b201dca7187584440850` and x86_64 Node artifact; this differs from this ARM64 diagnostic. That artifact is a separate version gate, not the functional Linux job's client attestation. Functional-client identity is not inferred from it.

## Evidence and cleanup

Private raw manifest, build/execution logs, JUnit, fixture report, built wheel, data-only client copy and container identity were retained under mode0700 `/tmp/gh-task053-import-diagnostic-x9w_kwas`. Raw files are not copied into probes or messages. The safe verification receipt records their checksums and bounded facts only. The client copy is mode0400. The owned container exited1 naturally, was removed with existing Docker cleanup, and absence was verified. No emergency process stop was needed. The uniquely tagged diagnostic image remains local as retained build evidence; no owner image/process was changed.

All440 frozen source hashes, product/workflow/index state, root LICENSE and candidate package pair remain unchanged. Existing research/failed/successful evidence is preserved. TASK053 stays WORK; hosted acceptance and original owner-state recovery remain separate unresolved boundaries. Report this first failure before any correction; one authorized attempt is exhausted.
