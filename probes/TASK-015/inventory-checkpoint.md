# TASK-015 safe inventory checkpoint

Owner priority2026-11-30 supersedes the initial four-harness assignment: TASK026
Antigravity first, then five harnesses/twenty ordered routes. Original twelve-
route requirements/assignment are retained history, not current execution scope.
All original dependencies including TASK027 are accepted; new dependency026 is
not yet accepted. No product code changed, route case written, test cohort or
native/model execution started under015. Only requirements and code were read.

## Existing coverage observed

- tests/native/acceptance.json has empty routes maps for all four current clients.
  Individual adapter tests prove bounded continuation modes, not twelve routes.
- tests/integration/test_synchronization.py covers first export, beta materialize/
  reuse, imported-prefix no-duplication, missing/divergent history, privacy warning,
  strict dry-run, uncertain import read-only recovery and projection/cursor errors.
  It uses the generic alpha/beta HistoryHarness; it is not a four-native-codec matrix.
- tests/integration/test_history_recovery.py covers four publication interruption
  phases, unknown tails/corrupt journals/index races and process-level history lock.
- tests/integration/test_worker_lifecycle.py covers foreground/background readiness,
  actual worker stop and concurrent init/stop. Reuse these guards/oracles rather
  than building another framework.
- tests/unit/test_native_contexts.py covers retained origins, three switches and
  real codecs/captured homes. Own codec/storage suites exercise Codex/Claude/Pi
  fresh files and exact prefix; OpenCode integration uses its real reader/writer
  with a modeled native API. These do not claim an all-route native resume pass.
- tests/integration/test_interfaces.py is the existing fake-harness/command
  architecture base. Actual route gaps need current registry/Core composition,
  all source/target codecs and independent destination parsing, not only mocks.

Potential current verification conflict found during read-only inventory:
FEATURE011 R6 says default portable suite needs no tmux. Two unit checks in
works/tests/unit/test_claude_channel_native_suite.py assert an installed tmux and
exercise a real isolated renderer; its fixture restores actual tool PATH. This
came from accepted027 source promotion. No correction is made here. Report before
any scope change; retain actual r7/r8 renderer evidence, and later separate real
binary checks from genuinely tool-independent portable oracles without skips or
new dependencies. Existing Linux QA image91ef lacks tmux, while456 has it.

## Resumption boundary

Wait for accepted026. Then inventory Antigravity alongside the current four,
create the twenty-route+repeat-cycle/nested/cleanup finite source/mock/native
plan, and obtain original preflight review/manager exact native scope. No current
route or native permission is inferred. Native Codex/Claude stay private Linux
Docker/fixed mocks; no host settings, paid inference, new interface/dependency or
publishing. Current internal v2 migration is excluded by owner; real cross-harness
session transfer remains required. TASK018/release gates stay open.
