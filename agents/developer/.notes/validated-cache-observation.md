---
type: Lesson
title: Bind cached results to the observation that was actually validated
description: Sampling common files after releasing publication serialization can associate concurrent bytes with an older validated result.
generated:
  by: developer/1
  at: "2026-12-26T10:10:23.098242+00:00"
x-workspace-sources:
  - {task: TASK-110, revision: 1257793182529ac8fafcbff57e963574061b2050, path: works/src/git_harness/history.py}
  - {task: TASK-110, revision: 1257793182529ac8fafcbff57e963574061b2050, path: works/tests/unit/test_history_collection.py}
---

A RAM cache may correctly identify unchanged Native input and still reuse an invalid common-history result. If A collects input R, releases its save lock, and only then samples common files, B can replace those files in the gap. Recording B's newer stat observation beside A's result does not validate B's bytes. A later cache hit can hide an identity conflict or omit a needed merge. TASK110 reproduced this exact unlock interleaving; the old implementation returned success instead of refusing the changed payload.

Capture the common observation while the successful union remains serialized. Compare that observation and obtain the corresponding saved snapshot under the same short serialization on a cache hit. Keep expensive Native IO outside the lock and recheck current selection inside. A changed source/import identity or common file observation invalidates reuse. This is an in-memory optimization over validated data, not a new persistent checkpoint, ownership record or liveness guarantee. The evidence is controlled file/process testing; it does not qualify actual Native clients or release behavior.
