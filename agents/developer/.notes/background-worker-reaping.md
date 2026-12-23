---
type: Lesson
title: Reap background children while their managed parent remains alive
description: A separate cleanup helper cannot make a terminated child PID disappear while its waiting parent leaves it unreaped.
generated:
  by: developer/1
  at: "2026-12-23T12:57:33.164578+00:00"
x-workspace-sources:
  - {task: TASK-081, revision: 9232f9cd9162235966b36f0e0948479a3ccf91f3, path: works/src/git_harness/processes.py}
  - {task: TASK-081, revision: 9232f9cd9162235966b36f0e0948479a3ccf91f3, path: works/tests/integration/test_worker_lifecycle.py}
---

A managed Core parent can launch a restored background worker, then wait for a separate Native helper. If the helper stops that worker, non-child psutil.wait can time out on its zombie PID because the parent is still waiting for the helper and has no waiter for the worker. A real owned-Python control on Darwin reproduced worker_stop_failed plus zombie, then passed after the parent began a daemon waiter on the exact captured Popen child. No new signal or PID/status shortcut is justified; keep owner/birth/argv/lease/deadline checks.

A daemon child waiter preserves detached lifetime when a short CLI parent exits and reaps promptly when a managed parent stays alive. Start it only after verified nonduplicate initialization; duplicate and failed-start children keep their existing synchronous cleanup. Fake-clock readiness tests should distinguish this asynchronous waiter from a blocking parent wait. This legal lifecycle defect matches a retained TimeoutExpired class but does not independently establish any historical Native failure's actual cause. The legal cross-process control is verified on Darwin ARM64 and isolated Linux ARM64. Actual Native qualification and historical warning attribution are separate obligations.
