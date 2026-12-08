---
id: TASK-037
title: Correct Linux report-directory write permissions
role: developer
review_role: reviewer
developer: developer/1
worker: developer/1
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

- [x] Reproduce the report write failure using ordinary payloads on actual
  Linux filesystem ownership/mode semantics and the existing capability flags.
  Measure the controlled directory/writer identities and modes. Do not rely on
  Darwin host-sharing semantics or claim the native hang reproduced.
- [x] Apply the smallest demonstrated permission correction to the existing
  CI report directory only. Preserve container user, --cap-drop and allowed
  capabilities, network isolation, report path/artifact, all runtime behavior,
  native pins and job/test deadlines. Coordinate any broader correction first.
- [x] Verify original failure versus corrected report writes under differing
  controlled ownership, plus existing normal0/nonzero/missing-report and
  interrupted incomplete/non-success recovery/cleanup semantics. No native
  clients, paid inference, collector framework or new workflow/dependency.
- [x] Submit exact verified source and evidence to original reviewer/1.
  No push or hosted CI dispatch. Preserve TASK-036 acceptance/evidence and the
  failed CI; no stability or historical native-cause claim.

## Execution

Assigned developer/1. Reuse reviewer cache
/tmp/task033-review-ci-47830425859-linux-native.log. No duplicate download.
Mac jobs continue independently; TASK-033 remains incomplete at new series0/3.

## Review

Assigned reviewer/1 for independent ownership/mode and behavior verification.


### Developer execution — verified for original review

Source `ee52449f`. Real Linux local-volume filesystem paths were bound at /reports;
no Darwin shared filesystem was used for ownership tests. Controlled UID/GID0:0
writer with actual workflow flags/CapEff0000000000080400 cannot write directory
0755 owned by1001 or1002: errno13/exit4. Same writer after the directory owner
runs corrected actual workflow preparation writes0; requested7 stays7. Frozen9b
preparation leaves0755/denial. Root-owned0755 is a positive control. Controlled
owner can read the final UID0/0644 report. Historical CI IDs/modes remain UNKNOWN.

Smallest authorized edit adds only chmod0777reports and explanatory comment after
existing mkdir; no recursive/file chmod. Removing these recovers the entire9b
workflow exactly; Docker create arguments are byte-identical. No user/capability/
isolation/runtime/deadline/pin/dependency/report/artifact or cleanup change.

Five source-sensitive Linux controls, initial permission controls and all prior
normal0/nonzero7/missing-report/outer-TERM route checks pass with owned cleanup.
180 CI/release/isolation/progress tests pass; Ruff/format/Bash/source checks pass.
Local actionlint unavailable/not run. See [executor evidence](../../../probes/TASK-037/README.md)
for exact measurements, source hashes, raw controlled results and limitations.
No native client, inference, hosted CI/push; original TASK036 evidence/acceptance
and failed CI remain unchanged. LICENSE preserved. This does not reproduce/fix
historical native hangs or establish stability; original reviewer must accept.

### Independent acceptance — reviewer/1, 2026-12-07

Accepted exact source `ee52449f`, submission `277ca487`; all four criteria
verified. Five Linux-filesystem controls independently reproduce old denial and
corrected write/readback under unchanged UID/capabilities, plus four route controls
and221 focused tests pass. Exact workflow reversal/create-line comparison, Bash
syntax, Ruff and format pass. All owned containers/volumes removed. See
[independent review](../../../probes/TASK-037/independent-review.md) and raw results.
Historical CI identities and native cause stay unknown; TASK-036 original review
and failed CI remain preserved. No product edit/native/hosted-CI/push by reviewer.
TASK-033 remains incomplete; no successful new series is claimed.
