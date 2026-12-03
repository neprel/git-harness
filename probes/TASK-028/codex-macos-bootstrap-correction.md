# TASK-028 Codex isolated controller bootstrap R1 — developer/1

Reviewer496723af correctly returned coherent source2bb4e1cd: its new timing helper
import cannot resolve `tests` under the capsule's existing `python -I` invocation.
The isolated import was reproduced before native lookup, not as a Codex failure.
Do not dispatch that source snapshot as actual acceptance.

The controller now uses the existing Pi test-helper bootstrap: after all product
imports, insert its checkout test root before importing tests.support.acceptance.
Installed product resolution, isolated Python, capsule argv, confinement, native
lookup and all existing scenario/timing behavior remain unchanged. No product,
pin, workflow, protocol, guard, quota, timeout or fixture oracle is altered.

The regression launches a real `python -I` child from an unrelated working
directory. It executes the actual controller import prefix, verifies the loaded
timing helper and unchanged product origin, then executes the actual first native
platform assertion with an unsupported platform to require refusal. It never
executes native lookup, confinement setup or a native client. The old import
prefix fails with ModuleNotFoundError; the corrected prefix reaches that guard.

From `works/`:

```sh
uv run --locked pytest --no-cov -q tests/unit/test_codex_native_gate.py tests/unit/test_ci_release.py
uv run --locked ruff check tests/native/codex/controller.py tests/unit/test_codex_native_gate.py
uv run --locked ruff format --check tests/native/codex/controller.py tests/unit/test_codex_native_gate.py
```

143 PASS8.21s/Ruff+format2 PASS. [Source control](codex-macos-bootstrap-controls.json)
restores the whole controller AST by removing only the new path insertion;
insertion is after product imports and before the helper. Capsule bytes and
isolated invocation, all product sources, timing helper, runner and workflow
equal2bb4e1cd. Its full4008 PASS/90.64% and111 exact packaged files/29 distribution
checks remain the broader source evidence; they had not covered isolated import.

Return to the original reviewer for R1 and coherent source acceptance before
manager-coordinated actual execution. TASK-028 WORK, Codex actual/Claude/shared
cycle pending, TASK-016 held. No native run, retry, push, dispatch or release.
