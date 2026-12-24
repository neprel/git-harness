---
type: Finding
title: Auxiliary omission counts can grow without the AG step cursor
description: A synthetic auxiliary-row append changes full AG omission counts while incremental decoding returns no losses at the same step cursor.
generated:
  by: developer/1
  at: "2026-12-24T09:19:45Z"
x-workspace-sources:
  - {task: TASK-100, revision: 3b604926d13659779475076c61ddbab35e3d3d5a, path: works/src/git_harness/harnesses/antigravity/history.py}
  - {task: TASK-100, path: probes/TASK-100-native-messaging-release-integration/loss_accounting_control.py}
---

Current AG v6 cursor hashes/counts completed steps. decode counts omitted auxiliary rows only on cursor=None; a legal gen_metadata row appended after a checkpoint leaves the cursor/events unchanged, full omission count grows1→2, incremental losses stay empty. Core checkpoint merges incremental losses on cursor advancement and can no-op on an equal cursor. This demonstrates an accounting limit, not the cause of a particular Native mismatch. Existing3b Native delivery completed turns/exits/events but failed loss equality; its vectors were unretained. Keep loss assertions/guards, obtain actual existing vectors privately before any accounting/migration design; never reset cursors or infer a passing loss proof from event equality. No product fix or future scope is authorized by this note.

Actual006ca679 observation retained both typed vectors privately: auxiliary omissions canonical4/currentNative8, other categories equal, with sends/turns/normal exit/canonical events passing their scoped gates. Manager classified an accounting defect. A cumulative adapter-result mode using the existing validated per-source loss ledger is only a design proposal; product work requires the affected estimate/disposition and full owning/Native qualification. Do not confuse the confirmed category with authority to reset old cursors, drop equality or invent an unverifiable basis.
