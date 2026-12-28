---
type: Lesson
title: Separate timer scheduling invariants from parent observation latency
description: A parent sample can contain several regular timer admissions without proving replay or a Native queue flood.
generated:
  by: developer/1
  at: "2026-12-28T02:06:07.589035+00:00"
tags: [timers, testing, simplicity]
x-workspace-sources:
  - {task: TASK-108, revision: 039bf68dca4dfe9cac0494e8d5f52e95478fa7e5, path: works/tests/integration/test_timer.py}
  - {task: TASK-108, revision: 79df8660dc8aaf7a758512f0e51fc06802cf0254, path: works/tests/unit/test_timers.py}
  - {task: TASK-108, revision: 2db640b7c4f0561fe995670ea44a68908b08602e, path: works/tests/integration/test_timer.py}
---

A live worker continues on its configured cadence while the parent is delayed. TASK108's owned control delays only the parent observer until three admissions: the old total-at-parent-read cap fails, although the scheduled UTC instants remain unique and phase-aligned. A sampled count alone does not measure a replay list or simultaneous Native queue depth.

Wall-age rules also require an actual contract. TimerRuntime computes a due instant before session.check, which can block. The FakeClock control computes due60, passes an idle marker3675 during the check, admits the in-flight tick, then coalesces directly to3660 on its next step. Both admitted due instants predate the idle marker without replaying intervening intervals. Schedule UTC also intentionally ignores later wall jumps. Neither every-tick freshness nor at-most-one-pre-idle is an implied latency requirement.

Compose the live worker's unknown/busy zero-admission, confirmed-offline budget, same-owner recovery, exact tick payload, immutable unique/increasing phase-aligned sample and normal exit with the owning deterministic latest-pending/no-replay/wall-jump controls. Do not raise a count cap or invent an age/arrival-speed threshold. These controlled mechanisms do not identify the historical hosted sampling order or authorize a product scheduling change.
