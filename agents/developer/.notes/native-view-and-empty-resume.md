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


Owner scope clarification, TASK108/TASK110, revised CHANGE-02384b08cdf (2026-12-26): preserve working client behavior, not duplicate ownership machinery. Both generated agent-runtime/index-runtime families must disappear without renaming their registries or losing real conversation/pending recovery data. The current owner-selected history model is timestamp-oriented union with existing event identities, RAM-only change detection and short atomic saving/rescanning, not persistent cursors/checkpoints. Claude Inbox/content remains selected; unrelated daemon/API-created-thread/shared-detach experiments are not current repair obligations. The intermediate e173/c38 proposal to restore baseline owner/receipt records was rejected and never applied. Use published/accepted revisions as behavior and content references, not wholesale architecture restoration. Accepted historical work and old Native observations do not authorize excluded repairs; the reviewed packet and one corrected remaining estimate precede implementation. Preserve actual Native recipient checks, exact worker resources, old pending data and the shared index.
