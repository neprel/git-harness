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
  - {task: TASK-108, revision: 495b4c8cbdd16a606803a76ab53d08cfdb035dd3, path: works/tests/native/antigravity/controller.py}
  - {task: TASK-108, revision: 495b4c8cbdd16a606803a76ab53d08cfdb035dd3, path: probes/TASK-108-runtime-boundaries/actor_child_control.py}
---

TASK108's synthetic Run/MCP fixtures refused a captured child solely because its executable did not match the current pytest/Core process image. The hosted finite predicate located that comparison, but the exact hosted image paths remained unretained. An owned Framework parent launching a planned different Python child reproduces this unsupported assumption. The same discovery functions accept that child after removing only cross-process image equality; real wrong-entry, foreign-origin, HOME and SID controls still refuse.

For these TEST models, actual captured Popen/launch/current PID and birth, the applicable actual parent and birth, complete planned entry/configuration, UID/cwd/HOME/target/root/SID and existing stability checks establish the required source. argv0 remains the requested launcher or observed child kernel image; the latter is a consistency check, never independent authority. Preserve those guards and current-source validation; do not add a runtime-family resolver, filename/version allowlist or ownership store to satisfy an unnecessary parent-image relation.

Applicability is the scoped synthetic TEST correction, not permission to weaken actual adapter/frontend executable identity, configured invocation/virtualenv semantics or recipient guards. The control binds the already captured real parent/child tree into the same test functions; it is not an actual client run or reconstruction of hosted interpreter behavior. Later hosted/Native qualification remains separate.

Descendant-based TEST capture also needs the full owning launch entry before admission. TASK108's AG Actor matched only executable/cwd/UID: an owned live same-image wrong entry caused false ambiguity, and an unrelated zombie aborted capture while the planned child lived. Revision495 derives exact fresh/configured SID/settings argv from the owning foreground plan, then checks actual birth/ancestry/UID/cwd/HOME/token/target and fresh image/argv/lifetime. Only positively ended prequalification descendants may be excluded; qualified/root death, unknown/access errors, foreign coordinates and ambiguity still fail. The owned pipe-blocked executable control proves these process boundaries on Linux, without claiming actual SDK readiness or macOS protected-system-binary environment visibility.

Keep failed-call attribution bounded. The retained psutil7.2.2 bottom line was a shared zombie helper: owned Linux exe/cwd/environ calls all reached it. That line could not identify the original getter or PID. The supported constructor counterexample justified the scoped correction; later actual qualification remained necessary and did not reconstruct the old failed call.


TASK108 control44d4d2ad distinguishes identity from observation lifetime in an absent-descriptor launch. The SAME real synthetic helper held by its existing gate remains qualified until actual parent wait_registration returns, then exits0/Core0 with source/history intact. Reaping that child before first owning observation yields actual NoSuchProcess on command/executable/UID/cwd/environment/status and unconfirmed capture/Core1. An already-created psutil.Process may still return its cached create_time after positive death; cached birth is not current liveness. Live access denial/foreignSID still refuse. Keep synthetic positive children alive through the required actual capture boundary using existing gates, not an arbitrary short sleep or larger duration. Actual hosted AccessDenied getter/PID/state remain unknown; these observations do not authorize suppression or current-owner guard removal.
