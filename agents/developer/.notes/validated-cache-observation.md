---
type: Lesson
title: Bind cached results to the observation that was actually validated
description: Cached results must retain both their validated common-file observation and the current request coordinates.
generated:
  by: developer/1
  at: "2026-12-26T12:32:30Z"
x-workspace-sources:
  - {task: TASK-110, revision: b54379de0d060cd83adb14f822ecaceccc367dfc, path: works/src/git_harness/history.py}
  - {task: TASK-110, revision: b54379de0d060cd83adb14f822ecaceccc367dfc, path: works/tests/unit/test_history_collection.py}
  - {task: TASK-110, revision: 1257793182529ac8fafcbff57e963574061b2050, path: works/src/git_harness/history.py}
  - {task: TASK-110, revision: 1257793182529ac8fafcbff57e963574061b2050, path: works/tests/unit/test_history_collection.py}
---

A RAM cache may correctly identify unchanged Native input and still reuse an invalid common-history result. If A collects input R, releases its save lock, and only then samples common files, B can replace those files in the gap. Recording B's newer stat observation beside A's result does not validate B's bytes. A later cache hit can hide an identity conflict or omit a needed merge. TASK110 reproduced this exact unlock interleaving; the old implementation returned success instead of refusing the changed payload.

Capture the common observation while the successful union remains serialized. Compare that observation and obtain the corresponding saved snapshot under the same short serialization on a cache hit. Keep expensive Native IO outside the lock and recheck current selection inside. A changed source/import identity or common file observation invalidates reuse. This is an in-memory optimization over validated data, not a new persistent checkpoint, ownership record or liveness guarantee. The evidence is controlled file/process testing; it does not qualify actual Native clients or release behavior.

Immutable result identity also does not prove that the result matches a changed request. TASK110 separately reproduced a same-object cache hit after the selected source context or path changed, with unchanged SID/import/common files. The shortcut preceded coordinate checks and could accept the old location. Keep cheap result type, SID/canonical cwd and owning-normalized supplied-coordinate checks before an event-union shortcut. Unknown or erased normalized coordinates cannot attest compatibility; a first unbound read may still establish a location. Both causal cases now refuse without changing descriptor/common data. This adds no persistent key or authority; current actions still require their independent Native association.
