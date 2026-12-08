# TASK-041 independent review, round 1

Reviewer/1, thread `01a220e2-cf30-7a21-bd3d-cc2b16bdf087`.
Source `9e5e8f44fe08beded3a7e26492328e82d2221d75`;
submission `6e6b37fd2539913800d6212787812ef291f66dc1`.
Approved CHANGE-012 `6180aaa78cae2ad2b0135ff204ce4529492b7a07`,
base `533d86938ac2e8a2869eb1b3ab9dddb941b108f6`.

Verdict: **return to developer/1 for R1 correction**.

## R1 — P2: preserve actual executable/entry binding after removing build hashes

At `works/src/git_harness/harnesses/codex/registration.py:161` and
`probe.py:87`, the former build-digest checks became only regular-file opens.
The surrounding guards validate PID/birth/UID/cwd, argv mode, native history and
other routing facts, but do not bind the actual process executable to the native
entry named by those argv facts. `_mode()` deliberately reads only argv[1:].
Consequently an actual executable that differs from the selected entry can pass
with the original entry argv and unchanged remaining facts. Repeating the same
contradictory snapshot does not establish that binding.

The [reproducer](repro_executable_identity.py) reuses submitted ordinary-process
fixtures and changes only the mocked actual executable to a different existing
regular executable file, leaving argv[0] at the original entry. No native client
is run. Expected: refuse contradictory executable/entry identity. Actual:

- `registration.register_start()` succeeds and publishes a Core registration.
- `probe.capture_owned()` returns an `OwnedSnapshot` for that contradictory identity.

Both refusal assertions fail; [full diagnostic output](executable-identity-repro.log).
This violates task acceptance criteria 1 and 3 and approved FEATURE-003 R6's
requirement to preserve actual executable and entry identity while removing
preselected build allowlists. The task already requires wrong identity refusal;
this finding introduces no new compatibility policy or security feature.

Preserve a verifiable binding to the existing selected native entry in embedded
registration and private probe, with appropriate canonical path/alias handling.
Do not restore a fixed release/hash allowlist or add generic wrapper support.
Add focused wrong-executable/entry refusal controls alongside the changed-build
positive. The owned-server path already validates its argv against the actual
binary; do not weaken that check. This finding concerns the embedded paths.

The private presentation probe still returns unknown and never enables public
terminal delivery. This review does not claim unsafe message delivery, arbitrary
process control or an independently demonstrated real-native exploit.

## Other criteria and evidence

- Frozen submission copy was extracted outside the shared checkout; all 19
  submitted source/test/reproducer hashes match the execution manifest.
- Independent changed-path tests: **374 passed in 12.39 seconds**, covering
  adapter/API/history/import/owned launch/probe/registration/storage.
- Independently built the frozen wheel. Its SHA256 exactly matches the submitted
  final wheel (`9c15df2588514a6be7c129aca2da146d1f976ccfd51fc26253fc039904f66d16`).
  Independently ran private installed configuration on Darwin arm64: dry-run
  unchanged, repeated install idempotent, user hooks/settings/AGENTS retained,
  isolated installed origin and invocation verified, **zero native calls**.
- Codex source search finds no remaining runtime release/CPU/build allowlist.
  The old VERSION is limited to historical tested-version information and stable
  internal codec IDs. Prefix/cursor guards, actual RPC peer/home/SID fields,
  internal context schema and immutable existing opaque receipts remain.
  Fresh origins/imports carry observed release or unknown rather than a fixed pin.
- Developer's 642 focused / 5032 portable results were inspected as submitted
  evidence, not presented as reviewer runs. No need to repeat that full suite
  while this concrete identity refusal fails.

[Machine-readable verification](verification.json). Full latest-native and shared
cycle acceptance remain TASK-044. No native client, paid inference, owner config,
session, trigger, publication, push, Git staging/commit or shared product edit
was performed. Shared writes are confined to review evidence and task disposition.
