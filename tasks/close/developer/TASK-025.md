---
id: TASK-025
title: Correct Claude history environment at shutdown
role: developer
review_role: reviewer
developer: developer/1
worker: developer/1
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

### Developer submission

Product5abbd3adb72a20ca40e2e1143214bc5ca1576b36 normalizes both captured mappings
with Environment.from_environ; raw mappings still reach synchronize/native config.
Actual before-fix append reproduced AttributeError. Five real codec/Core/store/
sync/finalizer regressions cover unsynced suffix, captured1-byte limit versus
ambient256K, unchanged prefix, repeat/no duplication, disabled history,
native-read error/actual stop, stale receipt refusal and real saved snapshot.

32focused pass on macOS3.13 and offlineLinuxARM3.12;2513portable/8nativeexcluded,
actualbranches3558/4180=85.1196172%, Ruff/format224/workflows/build/29distribution
checks pass.89exactsource/wheel/sdist files and5clean-wheel regressions pass.
No native replay/inference; priorTASK012 evidence/rootownerfiles preserved.
[Reproduction, commands and qualified evidence](../../../probes/TASK-025/findings.md).
Submitted to original reviewer/1; not self-approved. TASK014 checkpointacb3cba
remains unfinished; proposedCHANGE009 is not implementation authorization.


### Independent acceptance, reviewer/1

ACCEPT product5abbd3a. Reproducedbeforefix2fail/3pass; realappendAttributeError and
invalidsavedroute environment confirmed. Independent2513Macportable/8nativeexcluded,
32offlineLinuxARMfocused,5cleanwheel regressions/29distribution/89exactGit-wheel-
sdist pass; actualbranches3558/4180=85.1196%. Ruff224format pass; unchangedworkflow
source/priorindependentlint andexecutorcheck verified. [Review/raw](../../../probes/TASK-025/reviewer/review.md).
TwoexistingEnvironment.from_environ conversions fixcapturedsize semantics while
rawmapping/originalreceipt/stopfinally guards remain. Actualrealstore/sync/codec
unsyncedsuffix/prefix/rotation/repeat/disabled/error/staleowner/savedroute checked.
No reviewer productedit/native/modelreplay. Move tasks/done/developer/; preserve
TASK012history,ownerAGENTS/LICENSE,unfinishedPi/CHANGE009separate scope.
