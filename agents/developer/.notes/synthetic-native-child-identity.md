---
type: Lesson
title: Bind a synthetic Native child to its actual launch instead of the parent interpreter image
description: A captured test child need not share the current test runner's kernel executable when actual launch, process and entry coordinates already establish its identity.
generated:
  by: developer/1
  at: "2026-12-27T08:17:52.215217+00:00"
tags: [native-testing, process-identity, simplicity]
x-workspace-sources:
  - {task: TASK-108, revision: db5a28428c3df477c7776365808caaeab44390f6, path: works/tests/integration/test_run_command.py}
  - {task: TASK-108, revision: db5a28428c3df477c7776365808caaeab44390f6, path: works/tests/support/mcp_program.py}
  - {task: TASK-108, revision: db5a28428c3df477c7776365808caaeab44390f6, path: probes/TASK-108-runtime-boundaries/owned_python_child_control.py}
---

TASK108's synthetic Run/MCP fixtures refused a captured child solely because its executable did not match the current pytest/Core process image. The hosted finite predicate located that comparison, but the exact hosted image paths remained unretained. An owned Framework parent launching a planned different Python child reproduces this unsupported assumption. The same discovery functions accept that child after removing only cross-process image equality; real wrong-entry, foreign-origin, HOME and SID controls still refuse.

For these TEST models, actual captured Popen/launch/current PID and birth, the applicable actual parent and birth, complete planned entry/configuration, UID/cwd/HOME/target/root/SID and existing stability checks establish the required source. argv0 remains the requested launcher or observed child kernel image; the latter is a consistency check, never independent authority. Preserve those guards and current-source validation; do not add a runtime-family resolver, filename/version allowlist or ownership store to satisfy an unnecessary parent-image relation.

Applicability is the scoped synthetic TEST correction, not permission to weaken actual adapter/frontend executable identity, configured invocation/virtualenv semantics or recipient guards. The control binds the already captured real parent/child tree into the same test functions; it is not an actual client run or reconstruction of hosted interpreter behavior. Later hosted/Native qualification remains separate.
