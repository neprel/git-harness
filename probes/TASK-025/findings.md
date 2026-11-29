# TASK-025 verification

Product commit:5abbd3adb72a20ca40e2e1143214bc5ca1576b36.

Claude supervisor.finalize and saved launch.route passed a raw captured mapping
to HistoryStore. Append rotation requires typed Environment.history_max_size.
Both boundaries now use Environment.from_environ. The raw mapping still goes to
synchronize/native configuration. Common APIs, original-receipt guards and
stop-finally behavior are unchanged. TASK-012 acceptance/evidence is preserved.

The regression uses the real Claude serializer/reader, Core register,
HistoryStore, synchronize and stop_workers. The current test process supplies an
explicitly synthetic native identity. One event is checkpointed, then native
JSONL gains an unsynced assistant suffix. Actual finalization appends the suffix,
preserves the first event and old segment bytes, and rotates at captured1-byte
limit despite ambient256K and another native profile. A repeat adds nothing.
Other checks cover disabled history, actual malformed-native-read failure with
actual original-owner stop, stale-owner refusal and actual saved snapshot read.
No native client runs; no store/synchronize stubs replace the tested operations.

before-fix-r2.log reproduces AttributeError at history.py:1326 and ignored invalid
saved-launch environment:2fail/3pass. Earlier fixture failures are retained:
explicit timestamps fixed timestamp-loss assertions; slicing the prefix from
one serialization avoids random UUID differences between separate serializations.
focused.log retains a later error-message assertion mismatch; focused-r1.log
asserts the stable invalid_environment code and passes.

Run from works/:

```
uv run --locked pytest -q --no-cov tests/integration/test_claude_finalization.py tests/unit/test_claude_supervisor.py tests/unit/test_claude_launch.py tests/integration/test_claude_materialization.py
uv run --locked pytest -q
uv run --locked ruff check src tests scripts
uv run --locked ruff format --check src tests scripts
uv run --locked python scripts/lint_workflows.py
uv build --offline --out-dir dist/task025-correction
uv run --locked python ../probes/TASK-025/package-check.py
uv run --locked python ../probes/TASK-025/linux-focused.py
```

- 32focused macOS Python3.13 pass;2513portable pass,8native deselected.
  Actual branch coverage3558/4180=85.1196172%; see coverage.json/portable.log.
- Ruff/format224 files, pinned workflow lint and offline build pass.
- Unchanged distribution verifier against uniquely staged artifacts:29checks
  pass.89runtime Python/TypeScript files match source/wheel/sdist.5new regressions
  also pass against a clean installed wheel. Its -c /dev/null command emits an
  unregistered integration-marker warning; see clean-wheel-2.log.
- 32focused pass on offline Linux ARM Python3.12.12, network none/no mounts;
  container removed. Initial tar extraction could not restore host uid/gid with
  cap-drop ALL. Corrected driver uses --no-same-owner; original failure remains
  in linux-initial-failed/. No product change/capability relaxation was needed.

Artifact hashes:package-report.json. Separate dist/task025-correction build
preserves earlier accepted artifacts. No native replay/model/API/dependency or
publication change. Root owner AGENTS.md/LICENSE remain unstaged and untouched.
Independent review required. TASK-014 remains unfinished at acb3cba; proposed
CHANGE-009 is not common-interface implementation authorization.
