---
id: TASK-033
title: Verify three consecutive complete CI passes on one commit
role: manager
review_role: reviewer
executor: manager/1
worker: manager/1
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

- [x] First obtain a complete successful CI run, with all13requiredjobs and their
  portable/native checks passing; no missing/failed/skipped/canceled gate.
- [x] Execute two further complete fresh runs sequentially using existing CI
  workflow_dispatch, on the same commit and unchanged configuration/pins. Manager
  owns dispatch; confirm remote main before dispatch and actual run SHA after.
- [x] Require all three complete successes in sequence. Preserve every failed
  attempt; if any run fails, investigate before further repeats. After a fix or
  source change, establish a new same-commit series rather than combining heads
  or cherry-picking earlier successful jobs/runs.
- [x] Record run IDs/events/attempts/commit and complete outcomes. Reviewer/1
  independently confirms the series using existing checks/reports. Use minimal
  records; no new workflow, test deadline, collector framework or publication.

## Execution

Completed three consecutive full successes on exact
`cae85889c59e2ccaabb12f69ffacdea8e876bf2a`: 47918486902 push/1,
47922774739 workflow_dispatch/1, 47926376114 workflow_dispatch/1.
All13 jobs in each run succeeded. Reviewer/1 independently verified every run's
six portable reports (5022 per Mac job,5010 per Linux job,0FES,>85branch)
and12 native cases per OS (complete reports/exit0, unchanged pins/node/cycle).
Runs were fresh, sequential and on unchanged source/configuration; no CI/test
retry, mixed heads or selected subset. Manager independently confirmed exact
three-run API list and unchanged remote main. Formal task acceptance remains
with reviewer/1; executor does not approve this task. No fourth run or push.

### Execution history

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
| First success | [47812149141](https://github.com/neprel/git-harness/actions/runs/47812149141) | push/1 | d308de764928a284c7435d96303e5241ff0cbcbe | All 13 jobs successful; independently confirmed by reviewer/1 |
| Repeat2 | [47815309535](https://github.com/neprel/git-harness/actions/runs/47815309535) | workflow_dispatch/1 | d308de764928a284c7435d96303e5241ff0cbcbe | All 13 jobs successful; independently confirmed by reviewer/1 |
| Repeat3 | [47818605267](https://github.com/neprel/git-harness/actions/runs/47818605267) | workflow_dispatch/1 | d308de764928a284c7435d96303e5241ff0cbcbe | Mac Native failed; manager canceled remaining Linux Native; remaining 11 jobs successful |
| New candidate | [47830425859](https://github.com/neprel/git-harness/actions/runs/47830425859) | push/1 | 9b942f89f7ecb79cf9bf9d2a26a4cd9f1907cda2 | Linux report writes failed EACCES after all12 payload cases passed; manager canceled Mac; series 0/3 |
| Current candidate | [47839909697](https://github.com/neprel/git-harness/actions/runs/47839909697) | push/1 | 5814ae29b7ed04447f89b6671187c8734f172d41 | Failed: Mac Native failure, Linux Native cancelled, 11 other jobs successful; series 0/3 |
| Current series pass1 | [47918486902](https://github.com/neprel/git-harness/actions/runs/47918486902) | push/1 | cae85889c59e2ccaabb12f69ffacdea8e876bf2a | All13 jobs successful; independently verified; series1/3 |
| Current series repeat2 | [47922774739](https://github.com/neprel/git-harness/actions/runs/47922774739) | workflow_dispatch/1 | cae85889c59e2ccaabb12f69ffacdea8e876bf2a | All13 jobs successful; independently verified; series2/3 |
| Current series repeat3 | [47926376114](https://github.com/neprel/git-harness/actions/runs/47926376114) | workflow_dispatch/1 | cae85889c59e2ccaabb12f69ffacdea8e876bf2a | All13 jobs successful; independently verified; series3/3 |

## Review

Assigned reviewer/1. No self-approval by executor. Three passes are evidence of
repeatability under these conditions, not a guarantee against every future flake.


Manager selected and pushed exactd308de764928a284c7435d96303e5241ff0cbcbe
(exit0), product/test/workflow tree identical to accepted0b131c37. Automatic
CI47812149141 event/head verified; this is the current candidate. Freeze remote
main at d308de76 during verification. Subsequent full manual dispatches must use
that unchanged remote head; local metadata commits are not a new CI target.

First full success: all six portable reports independently verified: 4873 tests
per Mac job and 4867 per Linux job, zero failures/errors/skips, branch coverage
85.6132–85.7039%. Both Linux and Mac Native completed all 12 cases successfully
per OS, with final complete reports and zero failures/errors/skips. Reviewer/1
independently confirmed all 13 jobs successful. Series is 1/3. Manager verified
remote main still d308de764928a284c7435d96303e5241ff0cbcbe and intends to dispatch
fresh full repeat 2 through existing ci.yml on that unchanged remote head.

Repeat 2 dispatched once by manager; command exited 0 and returned run
47815309535. Actual workflow_dispatch event, attempt 1 and exact frozen head
verified after dispatch. No source/configuration/pin changes or pushes.

Repeat 2 completed successfully. Reviewer/1 independently confirmed all 13 jobs,
six portable reports with expected counts and coverage, and all 12 native cases
per OS with complete reports and zero failures/errors/skips. Series is 2/3.
An observer API TCP timeout required reconnecting the same read-only watch;
there was no CI/test retry. Remote main remains the frozen d308de76. Manager
intends one fresh full final repeat 3 through existing ci.yml on that same head;
no other run is active.

Final repeat 3 dispatched once by manager: command exited 0, returned run
47818605267. Actual workflow_dispatch event, attempt 1 and exact frozen head
verified after dispatch. No source/configuration/pin changes or pushes.

Repeat 3 failed Mac Native job 146627032360 after 21m12s. Manager directly
confirmed the failed job and remaining Linux Native job 146627031969 still
running. All six portable jobs and existing version/lint jobs succeeded. The
three-consecutive-success objective is not achieved; preserve the first two
successes as historical evidence. No further dispatch before diagnosis. Reviewer
owns minimal failure reports/logs; developer reuses caches for read-only
diagnosis. Manager then canceled the failed run after Linux remained active for
26+ minutes. Final direct GitHub state: run CANCELLED, Linux job CANCELLED,
Mac job FAILURE, 11 other jobs SUCCESS. Linux cancellation is not a natural test
failure. Reviewer recovers existing last-observed-phase evidence. TASK-035 is
assigned for the missing actual stop error-code observation only; neither a
behavioral fix nor another hosted run is authorized yet.

Reviewer recovered Linux artifact 16060539784: only four final adapter reports
(Codex 1, Claude 3, OpenCode 4, Pi 1: nine passing cases). No Antigravity final or
incomplete-phase report and no cycle report were retained. Logs show first Agy
isolation from 12:22:07.752 UTC until manager cancellation at 12:45:00.043 UTC,
without an inner result. Phase and blocking cause remain unknown. TASK-034's
ordinary interruption proof did not establish report recovery for this actual
CI cancellation; reviewer is assessing the existing cancellation/copy route
source-only. Missing artifact does not prove whether the stub was ever written.


TASK-035 is independently accepted at879d344d, source8e3991de: actual CLI
error-code observation only. TASK-036 is independently accepted at350e54b3,
sourcec1d7793f: write the same Linux report directly through the existing artifact
directory, avoiding delayed copy on cancellation. Ordinary Docker controls verify
the modeled gap and correction; actual historical signaling/hang and stop error
remain unknown. No runtime, pin or timing changes. Manager now selects one new
coherent full CI candidate. The prior two passes are historical, not reusable
for the new head; the new three-consecutive-success series starts at0/3.

Manager pushed exact9b942f89f7ecb79cf9bf9d2a26a4cd9f1907cda2 (exit0);
works/workflow tree equals independently accepted350e54b3. Automatic CI47830425859
verified push event/exact head/in_progress. Freeze this remote head during the
new series; hold subsequent planning metadata locally. No duplicate manual run.

Linux Native job146667537179 failed after5m57s. Reviewer completed log confirms
all12 payload cases passed, then all six final report writes failed Errno13 at
the new /reports paths. Upload explicitly found no files. Existing controlled
Darwin-hosted Docker tests did not establish Linux directory ownership/mode
compatibility. Exact historical host UID/mode are unmeasured. TASK-037 is assigned
for ordinary Linux permission reproduction and the smallest existing-directory
correction, preserving container capabilities/isolation. Mac jobs continue;
no new run before independent acceptance. This is no native-hang cause claim.

Manager canceled already-failed CI47830425859 after Mac remained active ~34min.
Direct final API: run CANCELLED, Mac Native CANCELLED, Linux Native FAILURE,
11 other jobs SUCCESS. Mac cancellation is not a natural Mac failure or proof
of its inner cause. TASK-037 is independently accepted at33f2b3da/sourceee52449f:
existing reports directory chmod0777 fixes demonstrated Linux owner/capability
write denial while preserving writer UID, capabilities, isolation and deadlines.
Controlled owner1001/1002 old-red/new-green proofs do not measure historical
runner IDs. Manager selects the next coherent reviewed CI candidate at0/3.

Additional Mac evidence recovered before the next push: artifact16068075126 has
four adapter reports, Codex1P/Claude2P1F/OpenCode4P/Pi1P (8P1F). Claude Channels
failed at13:37:24 UTC, BEFORE manager cancellation. controller951 asserted normal
native exit0; controller953 called original timer observer, which validated the
known-PID exit event then failed channel_darwin.py57 decoded status==0. Actual
nonzero timer status was not retained. This is different from TASK-031's absent
immediate event. Metadata-missing snapshots are not a proven cause. Antigravity
and cycle reports absent; Agy selected after Pi ended13:41:05, no inner result
before cancellation13:59:56. Next push is held for read-only diagnosis; no native
replay or behavioral fix authorized. Job CANCELLED does not erase earlier actual
Claude testcase failure.

TASK-038 independently accepted at3971e50d/sourcec83e7c57: retain actual decoded
signed timer exit through existing failure facts after event validation and
before unchanged assert0. Ordinary actual-helper0/7/-15, JSON/stdout and privacy
controls verified; no behavioral/timing change. Together with accepted TASK-037
permission correction, manager selects next coherent diagnostic/full-CI candidate
at0/3. Historical nonzero timer value/cause remain unknown; no stability claim.
Portable selection now includes accepted diagnostic regressions; earlier listed
4873/4867 counts describe the prior d308 selection, not this new candidate.

Manager pushed exact5814ae29b7ed04447f89b6671187c8734f172d41 (exit0),
works/workflow tree equal independently accepted3971e50d. Automatic CI47839909697
verified push/exact head/in_progress. Freeze remote head and retain further
planning metadata locally; no additional dispatch before full result.

Owner status request at20:22 UTC exposed missed completion: Mac Native failed
at14:32:19 UTC; Linux Native cancelled at16:06:47 UTC after starting14:16:31;
run final FAILURE. Eleven other jobs succeeded. Agent threads were idle with
stale in-progress messages; background gh watch did not itself wake an agent.
Manager resumed both existing threads to collect final exact failure/phase facts.
No new run or source correction before diagnosis. Series remains0/3.

Recovered final evidence: all six portable reports pass (4902 per Mac job,
4895 per Linux job, zero failures/errors/skips, branch85.6132–85.7039%). Mac
native12cases:11pass, Claude Channels fails original timer exit==0 with actual
validated decoded signed status+6, after normal native exit0. No worker error
category was retained; exit6 alone does not establish its cause.

Linux check annotation explicitly confirms existing110min job watchdog. Reports
retain Codex1pass, Claude3pass and valid incomplete OpenCode family phase
controller-return; later Pi/Agy/cycle absent. Permission/report-route fix now
retains completed and incomplete reports. Source writes that phase after final
controller report/cleanup and before print/SystemExit; it does not prove process,
tracer, outer capture or pytest completed, nor a passing result. Exact blocking
location/cause unknown. Developer traces both issues read-only; no behavioral
fix, new native run or CI replay authorized yet.

TASK-039 controlled actual worker evidence distinguishes clean stop0 from
original owner exit observed before stop6, with replacement/unverified controls
still conflict6. Reviewer finds no product requirement for zero-only timer exit
after normal native End; it is a stronger fixture ordering assumption. Proposed
fixture-only correction permits0/6 in this exact scenario only after all original
PID/event, normal-native0, alive-before/dead-after/no-records/unchanged-descriptor,
automatic End history/prefix/cursor/manual-noop and no-forced-cleanup proofs.
Other statuses/signals and unknown/replacement negatives remain rejected; retain
actual signed status and never label6 as zero. Owner approval is pending via
explicit question because prior TASK-031/038 scope preserved the zero-only oracle.
No Claude runtime or fixture change before answer and independent039 acceptance.

Owner explicitly approved “Да, поправить только тест” in response to that exact
conditional fixture-only0/6 proposal. This narrowly supersedes prior zero-only
preservation for the controlled native End scenario, not other helper contexts
or runtime semantics. Next implementation awaits039 independent acceptance and
manager assignment; no new owner confirmation is needed for the approved scope.

TASK-039 independently accepted96405390 with ordinary actual worker ordering and
source assessment, no product changes. TASK-040 now assigned/eligible for the
owner-approved exact fixture correction and manager-approved bounded OC cleanup
facts at the same existing incomplete marker. Current FEATURE-011 R7 records the
owner clarification directly. No native run or CI before independent acceptance.

TASK-040 independently accepted10cee78f/source48f719c5: owner-approved fixture
Claude0/6 with all original End/cleanup/history proof and default strictness,
plus bounded actual OC same-marker facts. Runtime/workflow/waits/audit unchanged.
Manager selects next coherent full candidate at0/3; prior successful runs do not
transfer across heads. Reviewer must remain active through final result/report
and notify failures promptly; a background process alone does not wake an agent.

Manager pushed exactcae85889c59e2ccaabb12f69ffacdea8e876bf2a (exit0),
works/workflow identical to independently accepted10cee78f. Automatic CI47918486902
verified push/exact head/in_progress. Freeze this remote head; no planning-only
push mid-series. Reviewer owns sole continuous active watch and minimal report
fetch until final findings; developer reuses caches without a duplicate watcher.

First whole success47918486902 independently verified by reviewer/1: all13 jobs,
six portable reports5022Mac/5010Linux each/0FES/>85branch/exacthead and all12
native cases per OS with complete exit0 reports/pins/node/cycle unchanged.
Manager independently confirmed final API, remote main still exactcae85889 and
no active/new competing CI. Series1/3. Intent: one fresh full repeat2 through
existing ci.yml workflow_dispatch on unchanged remote main; no source/config push.

Manager dispatched repeat2 once, command exit0 returned47922774739. Actual
workflow_dispatch/attempt1/exact frozenhead verified queued. No source/pin/config
or workflow change. Reviewer owns sole active watch/fetch; no additional dispatch
until this whole result and independent acceptance.

Second whole success47922774739 independently verified by reviewer/1: all13
jobs, all six portable reports5022M/5010L/0FES/>85branch/exacthead and all12
native cases per OS with complete exit0 reports/pins/node/cycle unchanged.
Same-run watcher API TCP timeout required reconnect only; no CI/test retry.
Manager confirmed final API and unchanged remote maincae85889 with no active
competing CI. Series2/3. Intent: one fresh complete final repeat3 via existing
ci.yml workflow_dispatch on the same frozen remote head; no source/config push.

Manager dispatched final repeat3 once, command exit0 returned47926376114.
Actual workflow_dispatch/attempt1/exact frozenhead verified queued. Reviewer
owns sole active watch/minimal reports through full result; developer reuses
caches. No further dispatch or source/config/pin push while it runs.

Final repeat3 completed SUCCESS and independently verified by reviewer/1. Watch
70914 exited0; no active observation commands. Owner's requested series is3/3.
All failed earlier candidates and their qualified causes/cancellations remain
above and in probes/TASK-033/. Records are local-only to preserve the tested
remote SHA and avoid an unnecessary fourth automatic CI run. Submitted to
original reviewer/1 for task acceptance, not self-approved.

### Independent acceptance — reviewer/1, 2026-12-08

Accepted executor submission `b262c9b2`; all four acceptance criteria verified.
Three consecutive complete successes on exact
`cae85889c59e2ccaabb12f69ffacdea8e876bf2a`:47918486902 push/1,47922774739
and47926376114 fresh workflow_dispatch/1, each created after prior completion.
All39required jobs successful; perrun6portable reports5022Mac/5010Linux,
0failures/errors/skips/>85branch/exacthead,12passing nativecases perOS with six
complete exit0reports and unchanged pins/Node/cycle clients. Head-filteredCIlist
contains exactlythose3successes; remotehead unchanged. All54originalreport hashes
verified. See [final independent review](../../../probes/TASK-033/cae85889-three-run-series-review.md)
and individual receipts linked there.

Failed attempts, causal/cancellation limits, old-head successes, executor identity,
reviewer identity and dependency/history preserved. Same-run observer TCP reconnect
was not aCI retry. No reviewer source/native/CI/push/publication; LICENSE and peer
changes preserved. All observers ended. This completes the one-off3/3request, not
a permanent new gate or universal stability guarantee. Task accepted and moved
atomically without overwrite to done/manager.
