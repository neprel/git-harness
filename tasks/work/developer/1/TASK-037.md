---
id: TASK-037
title: Correct Linux report-directory write permissions
role: developer
review_role: reviewer
developer: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-011"]
depends_on: ["TASK-036"]
---

# Writable existing CI reports

## Source

CI47830425859 exact9b942f89 Linux Native job146667537179 completed FAILURE.
All six payload summaries contain 12 passing native cases, but all six final
report writes failed with Errno13 Permission denied at
/reports/native-acceptance-{case}.json. Upload found no report files.
This is a regression in TASK-036 report routing, not a demonstrated native
payload failure. Its ordinary Darwin-hosted Docker checks did not establish
Linux bind-directory permission compatibility. Actual historical host UID/mode
was not retained; do not invent measured values.

## Acceptance criteria

- [ ] Reproduce the report write failure using ordinary payloads on actual
  Linux filesystem ownership/mode semantics and the existing capability flags.
  Measure the controlled directory/writer identities and modes. Do not rely on
  Darwin host-sharing semantics or claim the native hang reproduced.
- [ ] Apply the smallest demonstrated permission correction to the existing
  CI report directory only. Preserve container user, --cap-drop and allowed
  capabilities, network isolation, report path/artifact, all runtime behavior,
  native pins and job/test deadlines. Coordinate any broader correction first.
- [ ] Verify original failure versus corrected report writes under differing
  controlled ownership, plus existing normal0/nonzero/missing-report and
  interrupted incomplete/non-success recovery/cleanup semantics. No native
  clients, paid inference, collector framework or new workflow/dependency.
- [ ] Submit exact verified source and evidence to original reviewer/1.
  No push or hosted CI dispatch. Preserve TASK-036 acceptance/evidence and the
  failed CI; no stability or historical native-cause claim.

## Execution

Assigned developer/1. Reuse reviewer cache
/tmp/task033-review-ci-47830425859-linux-native.log. No duplicate download.
Mac jobs continue independently; TASK-033 remains incomplete at new series0/3.

## Review

Assigned reviewer/1 for independent ownership/mode and behavior verification.
