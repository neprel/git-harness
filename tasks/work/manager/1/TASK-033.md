---
id: TASK-033
title: Verify three consecutive complete CI passes on one commit
role: manager
review_role: reviewer
executor: manager/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-011"]
depends_on: ["TASK-032"]
---

# Repeated CI verification

## Owner request

2026-12-07: after obtaining a successful CI run, repeat it 2–3 times to establish
repeatability. Execute three consecutive complete successful runs in total on
one unchanged reviewed commit: first success plus two additional full runs.
This is a one-off verification request, not a permanent new workflow/release gate.

## Acceptance criteria

- [ ] First obtain a complete successful CI run, with all13requiredjobs and their
  portable/native checks passing; no missing/failed/skipped/canceled gate.
- [ ] Execute two further complete fresh runs sequentially using existing CI
  workflow_dispatch, on the same commit and unchanged configuration/pins. Manager
  owns dispatch; confirm remote main before dispatch and actual run SHA after.
- [ ] Require all three complete successes in sequence. Preserve every failed
  attempt; if any run fails, investigate before further repeats. After a fix or
  source change, establish a new same-commit series rather than combining heads
  or cherry-picking earlier successful jobs/runs.
- [ ] Record run IDs/events/attempts/commit and complete outcomes. Reviewer/1
  independently confirms the series using existing checks/reports. Use minimal
  records; no new workflow, test deadline, collector framework or publication.

## Execution

Prior failed candidate: CI47800092025, push/main,
06d8973abfbda1557159a886f051f43cc6a3a3ce: Macnative failed; manager canceled
the still-running Linux job to obtain logs. Final statusCANCELLED:11jobSUCCESS,
MacnativeFAILURE, LinuxnativeCANCELLED. Linuxcompletedfour adapters then waited
in first Antigravity case for~22m49 without inner facts. Candidate is not counted;
series0/3.
TASK-034 is independently accepted at7ace28c1/checklist783f2d5e, source0b131c37.
Manager now selects one coherent normal CI push for the corrected readiness and
minimal interrupted-progress observations; it starts a new candidate, still0/3.
Expected current selection:4873portabletests on each Mac job,4867 on each Linux
job;12native cases per OS, plus existing lint/version/build checks.
Freeze remote main while the series runs. Planning/results may be recorded
locally; do not push metadata merely to restart/cancel/change the verified SHA.
No additional run before the current full result. Developer may assist read-only
observation; no independent dispatch.

| Sequence | Run | Event/attempt | Commit | Result |
|---|---|---|---|---|
| Candidate1 (not counted) | 47800092025 | push/1 | 06d8973a | Macnative failed; manager cancellation |
| Candidate2 | [47812149141](https://github.com/neprel/git-harness/actions/runs/47812149141) | push/1 | d308de764928a284c7435d96303e5241ff0cbcbe | Queued, not counted |
| Repeat2 | — | — | — | Not started |
| Repeat3 | — | — | — | Not started |

## Review

Assigned reviewer/1. No self-approval by executor. Three passes are evidence of
repeatability under these conditions, not a guarantee against every future flake.


Manager selected and pushed exactd308de764928a284c7435d96303e5241ff0cbcbe
(exit0), product/test/workflow tree identical to accepted0b131c37. Automatic
CI47812149141 event/head verified; this is the current candidate. Freeze remote
main at d308de76 during verification. Subsequent full manual dispatches must use
that unchanged remote head; local metadata commits are not a new CI target.
