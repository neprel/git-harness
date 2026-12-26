---
type: Lesson
title: Keep copied-event identity separate from history read progress
description: Import reuse and crash uncertainty need exact Native identity data even when source checkpoints are removed.
generated:
  by: developer/1
  at: "2026-12-26T09:12:45.150822+00:00"
x-workspace-sources:
  - {task: TASK-110, revision: 4e0c643b6d3eab3e6ff013e5b22d679e9f1a7efa, path: works/src/git_harness/history.py}
  - {task: TASK-110, revision: 4e0c643b6d3eab3e6ff013e5b22d679e9f1a7efa, path: works/tests/unit/test_history_collection.py}
---

An owning Native writer may rename IDs, coalesce/split blocks or omit unsupported contents. A later full read cannot identify copied context by text alone. When the contract removes read-progress storage, retain only the actual imported Native event IDs/content identities and corresponding original canonical IDs, at the contract's existing data location. Keep mappings for earlier actual SIDs when another import begins. Overwriting the previous map with the next creation attempt would make a rescan export copied context again after a crash.

Derive the copied-ID map from the writer's exact created projection, already validated by actual readback. Do not map an unconstrained later whole-session read: it can already contain a new Native own turn. Validate known copied payloads, collect noncopied IDs, and calculate reuse coverage from imported canonical IDs plus current Native own IDs. This data is neither a source cursor/offset/prefix checkpoint nor action, process, model-completion or acknowledgement authority.

If the Native call can create data before returning an identity, record the narrowly scoped unresolved creation outcome before entering the call. A caught error afterward does not cover process death during the call. Preserve known candidate/readback identity when available, distinguish definite noncreation, and restrict automatic recreation without blocking ordinary source collection or explicit known-session reuse. TASK110's controlled checks include an actual owned Python SIGKILL inside a second creation, old-map rescan, copied-payload mutation and a Native own turn arriving before the Core readback. These are synthetic/file and process controls, not actual client or release qualification. The exact storage allowance remains project/contract-specific; this lesson does not authorize a new broker, journal or ownership registry.
