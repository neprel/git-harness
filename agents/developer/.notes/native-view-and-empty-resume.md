---
type: Lesson
title: Native view lifetime and empty resume are separate decisions
description: A shared backend can outlive its frontend, and an observed current empty root takes precedence over fresh replacement.
generated:
  by: developer/1
  at: "2026-12-26T01:43:55+00:00"
tags: [native-runtime, codex, resume, resource-lifetime]
x-workspace-sources:
  - {task: TASK-105, revision: 400b2c05c4cf03faa4df8445fdaef5ed544f13e3, path: works/src/git_harness/harnesses/codex/launch.py}
  - {task: TASK-105, revision: 400b2c05c4cf03faa4df8445fdaef5ed544f13e3, path: works/tests/unit/test_codex_owned_launch.py}
---

A backend created during one launch can later serve other clients. Creation alone does not authorize stopping it when that view exits. Use supported Native lifetime management; retain the actual frontend association separately from the backend action recipient. Parent cleanup covers exact resources it created. A timer started by a later external CLI is not automatically the foreground parent's resource. Fixture cleanup and Native self-exit observations must remain distinct from product cleanup claims.

A positive current exact zero-turn root must resume the same SID even when a file-lock observation is inactive or unknown. TASK105's owning Core control reproduced replacement when fresh eligibility ran first. The corrected order checks the existing protected Native endpoint first. Only complete supported empty history, absent source and unchanged empty canonical basis permit empty same-SID planning; present but unverified/paginated/malformed results refuse rather than fall through to a new SID. Not-loaded alone is not source absence: fresh replacement still requires its separate source/index/sidecar and inactive-writer checks.

These are approved023 implementation and Python/UDS controls, informed by pinned Codex0.180 source. They are not new Native/bothOS qualification, a general permission to infer branch state, or authority to add owner/attachment ledgers. Actual changed-mode qualification remains TASK108.


Owner scope correction, TASK108/e1739895 (2026-12-26): a technically accepted component or newly exposed Native failure does not make that architecture mandatory for the next release. The owner narrowed delivery to history sync/catch-up and Claude Inbox, preserving published1.0.9 non-Claude behavior and excluding the daemon/thread/detach/socket redesign. Reconcile from the smallest accepted source anchor (Inbox1bfd93d2 leaves common/non-Claude source at5d080849), then justify only dependencies of those selected outcomes. Do not turn an excluded-route failure into another repair/Native loop. The earlier TASK105 facts above remain historical/source-scoped, not current implementation authority. Plan review and the affected remaining estimate precede product changes; preserve historical verdicts, runtime/user data and the shared index.
