# TASK-028 direct macOS OpenCode selection

Manager authorized the four EXISTING mapped OpenCode acceptance nodes after
runtime source checkpoint d5d739d8 passed original review e8761238. This checkpoint
switches the existing direct-dispatch Mac job to that scope; it creates no workflow,
input, matrix, diagnostic framework or automatic all-client replay.

Only the existing Mac job key/name, preparation client/name, execution
client/name/report and artifact name/path change from Agy to OpenCode. Preparation
uses the existing supported --client opencode selector, so it provisions only the
required locked OpenCode and Node assets. Agy's accepted historical actual proof
90245489 and source are retained; this job does not replay Agy automatically.

Same macos-15-intel, job20min, permissions, action SHAs, private installed wheel,
sandbox entry, provider mocks, artifact policy and direct-dispatch condition.
Reusable CI/Release Linux job/content remains identical. Existing controller100s
and runner120s remain unchanged; this is no promise they fit the actual run.
No Native invocation, dispatch, push, release or compatibility acceptance.

Reproduce from works/:

```
uv run --locked pytest --no-cov -q tests/unit/test_ci_release.py tests/unit/test_provisioning.py
uv run --locked ruff check tests/unit/test_ci_release.py
uv run --locked ruff format --check tests/unit/test_ci_release.py
uv run --locked python scripts/lint_workflows.py
```

[105 tests pass/0.88s](opencode-macos-selection-tests.log);
[Ruff/format](opencode-macos-selection-lint.log);
[workflow lint](opencode-macos-selection-workflow-lint.log).
[Exact JSON/content/source controls](opencode-macos-selection-controls.json)
compare accepted runtime review base e8761238, identify the four existing nodes,
and verify unchanged other jobs/conditions and functional wrapper/runner/isolation/
acceptance/CI/Release bytes. Original reviewer must assess coherent runtime plus
this selection before manager dispatches. TASK-028 remains WORK; TASK-016 held.

The original reviewer independently completed all29 distribution checks from a
fresh isolated artifact pair at e8761238. That supersedes only the executor's
shared works/dist glob limitation, not native compatibility. Existing archives
were preserved and no product distribution helper change is needed.
