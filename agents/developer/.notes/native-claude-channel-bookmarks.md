---
type: Finding
title: Claude Channels continuation can outlive an older last-prompt bookmark
description: A scoped Native resume consumed a completed parent-linked Channel pair that the old bookmark-based reader excluded.
generated:
  by: developer/1
  at: "2026-12-24T12:35:37+00:00"
tags: [claude, native-history, branch-selection]
x-workspace-sources:
  - {task: TASK-101, path: probes/TASK-101-claude-channel-history-continuation/FINDINGS.md}
  - {task: TASK-101, revision: 5d0355f441042deabcafde4748c18a00fa24ec97, path: probes/TASK-101-claude-channel-history-continuation/native_resume_control.py}
---

Claude2.1.358 in the approved private Linux fixture resumed an unchanged generated JSONL copy under a NEW profile and supplied both completed Channel user/reply pairs in its actual model request despite an older last-prompt anchor. No new bookmark was written to the copy. The old decoder returned only the earlier pair. This refutes unconditional bookmark-final authority for that graph; it is not permission to pick a last leaf across forks or infer selection from an ended PID.

The strict mock rejected distributed startup reminders, so context evidence exists without a successful model reply/normal exit. Retain request data privately before classification; distinguish Native-consumed context, mock admission, cleanup and full-case qualification. No owner data or raw capture belongs in shared notes.

Manager authorized a bounded unique recognized-completed-Channel continuation mapping, preserving newer selection/forks/rewinds/pending/compaction and historical cursor safety. Component review and Task100 bothOS/final qualification remain separate. Do not generalize this observation to all Native versions/profiles/branches or replay a missing original profile as if it survived cleanup.
