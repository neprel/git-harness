---
id: TASK-025
title: Correct Claude history environment at shutdown
role: developer
review_role: reviewer
developer: developer/1
reviewer: reviewer/1
priority: 0
specs: ["git-harness/FEATURE-005", "git-harness/FEATURE-006", "git-harness/FEATURE-008"]
depends_on: ["TASK-012"]
---

# Correct Claude history environment at shutdown

## Problem

Source inspection independently confirmed that Claude supervisor.finalize passes
a nonempty raw environment mapping into HistoryStore, which expects Environment.
Appending an uncheckpointed suffix accesses history_max_size and can raise an
uncaught AttributeError. Worker stop still runs in finally. Accepted TASK-012
native evidence explicitly checkpointed before exit, so it does not cover this
append path. Preserve that evidence and its original acceptance history.

## Scope and acceptance

- Normalize the captured mapping with the existing Environment.from_environ at
  Claude HistoryStore construction boundaries, including the corresponding
  saved-launch snapshot site. Keep the raw captured mapping for synchronize and
  native configuration. Do not broaden HistoryStore's API or catch AttributeError
  instead of correcting the type.
- A portable regression must run actual finalization/common synchronization and
  actual HistoryStore append of a previously unsynced suffix. Check the resulting
  canonical prefix/new events and captured configured segment-size behavior.
  Mock native facts only; do not replace HistoryStore or synchronize with stubs.
- Preserve original-receipt comparisons and stop-even-if-sync-fails behavior.
  Verify applicable disabled-history/error behavior without unrelated changes.
- Run relevant tests, normal portable/build/package checks and independent review.
  No native replay or model inference is required for this correction.

## Coordination

Manager/1 prioritizes this confirmed bug at developer/1's safe Pi checkpoint.
TASK-014 remains assigned and unfinished; its independent source work can resume
after this correction is verified/submitted. Original reviewer is reviewer/1.
Use probes/TASK-025/ for concise reproduction and verification evidence. No new
requirement, dependency or specification change is authorized by this bug fix.

## Execution and review

Record results and independent findings here; preserve the original executor and
reviewer on correction cycles.
