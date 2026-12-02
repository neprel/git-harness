# TASK-028 OpenCode macOS Intel source checkpoint

Source/portable verification only; original reviewer/1 must assess this checkpoint
before manager coordinates actual free hosted Mac execution. No native client,
version/help, installer, inference, dispatch, push or publication was invoked.
TASK-028 remains WORK; other adapters/shared cycle pending and TASK-016 held.
Agy qualified actual acceptance90245489 is preserved without replay or source edits.

## Scope and traceability

CHANGE-011 and FEATURE-009 authorize the existing OpenCode2.0.23 functionality
on macOS. It is the smallest remaining port: accepted Darwin peer PID/UID witness
is already present; provisioning already selects the integrity-locked Intel
artifact and Node. The static official artifact facts remain in
[verified-macos-artifacts.json](verified-macos-artifacts.json): Mach-O x86_64,
191175312 bytes, SHA256 ced055494689873e5fc805e993fe0f6d3ba7733c53a7acbf68a16ddb59ac54c7.
Static hashes and Python tests do not prove native compatibility.

- One private predicate in the existing adapter keeps Linux behavior and permits
  Darwin/x86_64. Registration uses it; the installed plugin has the same platform
  condition and unchanged exact2.0.23 gate. Darwin ARM/other OS stay disabled.
- Native test workspace resolves /tmp to its canonical path before ownership
  capture. Product canonical-path requirements remain unchanged.
- Existing run_audited_client already verifies inherited Darwin confinement in
  a child and owns/cleans its process group. The test retains actual fixed
  provider request counts/clean assertions; Linux retains its syscall trace
  assertion. No fabricated Mac trace or empty-audit success is introduced.
- Root-family, four launch configurations/nested targets, queued/uncertain sends,
  retirement, cold import/export/resume, provider/context, original-owner and
  cleanup assertions/controllers are unchanged. No timeout, quota, public API,
  dependency, transport or history change. No support documentation claim yet.

Codex writer-lock binding and Claude native metadata formats still need a verified
Mac equivalent. Pi has static Node/addon/module facts but its platform/extension
port and actual title/context proof remain pending. No gap was inferred closed.

## Verification and reproduction

Run from works/; no native executable needed:

```
uv run --locked pytest --no-cov -q tests/unit/test_opencode* tests/integration/test_opencode_materialization.py
uv run --locked pytest --no-cov -q tests/unit/test_codex_api.py::test_kernel_peer_identity_is_the_actual_python_server_child tests/unit/test_native_isolation.py tests/unit/test_provisioning.py tests/unit/test_ci_release.py
uv run --locked python ../probes/TASK-028/check_opencode_macos_port.py
uv build
```

- [370 focused passes/21.25s](opencode-macos-port-tests-repeat.log), including the
  existing real-Core bridge receipt/stale-cleanup, HTTP export/prefix conflict,
  fake CLI cold history and writer fixtures on both synthetic platform branches.
- [149 runner/peer/provisioning passes/5.64s](opencode-macos-runner-controls.log),
  including actual local Python Unix-socket child PID/UID and inherited sandbox
  runner checks. These are Python controls, not native OpenCode proof.
- [Ruff checks/8 formatted files](opencode-macos-port-lint.log).
- [Source controls](opencode-macos-source-controls.json) restore the complete
  adapter/registration AST, plugin bytes and wrapper AST to accepted90245489 after
  reversing only documented deltas; all functional controller/shared isolation
  bytes match that baseline. [Reproduction](check_opencode_macos_port.py).
- [Build succeeds](opencode-macos-build.log); [wheel/sdist three changed resource
  bytes match current source](opencode-macos-wheel-resources.json).

The first full focused run retained369 passes/1 failure: private fake Python CLI
--version did not complete within the original3s total request budget. Cause is
unproved; unchanged repetition passes370. [Safe facts/private raw hash and
location](opencode-macos-first-tests.json); no timeout or assertion was changed.
An earlier two-file run had27 assertion passes but exit1 from applying the global
85% coverage threshold to a partial suite; focused repeats use --no-cov.
Full verify_distribution.py did not run past its one-pair artifact glob because
works/dist already contains0.1.0 and1.0.0. [Diagnostic](opencode-macos-distribution.log).
Prior build artifacts were preserved; no full distribution-verifier PASS claimed.

## Next actual scope

After source review, manager selects/coordinates the existing four mapped
OpenCode acceptance nodes in free macos-15-intel with existing locked provisioning,
installed wheel, private local mock and inherited verified sandbox. Current hosted
Mac workflow is still Agy-specific; a scoped job/selection is needed before such
an OpenCode dispatch. No developer dispatch or workflow change is included here.
The existing runner outer120s and controller100s bounds are unchanged; no fit or
native PASS is claimed. Actual process environment/open-file/backend binding,
plugin startup, delivery, history and cleanup remain hosted verification gates.
