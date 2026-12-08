---
id: TASK-006
title: Implement filesystem watcher
role: developer
review_role: reviewer
developer: developer/1
worker: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-004", "git-harness/FEATURE-001"]
depends_on: ["TASK-004", "TASK-005"]
---

# Implement filesystem watcher

## Objective

Product root: `works/`. Run product commands there. Store investigations in `probes/TASK-006/`.

Implement watchdog patterns, batching, event payloads and availability lifecycle.

## Acceptance criteria

- [x] Hidden paths, moves and exclusions work.
- [x] Debounce/max-wait and overflow are bounded.
- [x] Background and foreground modes work.
- [x] Own --log-file is automatically excluded with startup notice; other logs remain subject to normal patterns.
- [x] Offline/owner change and uncertain delivery handled safely.

- [x] Implement watcher in works/src/git_harness/commands/watcher.py; reuse works/src/git_harness/delivery.py and works/src/git_harness/processes.py.

- [x] Test watcher defaults and explicit overrides from FEATURE-001 R6.

- [x] Add unit and synthetic integration tests for all requirements implemented by this task. Use the isolated test foundation in TASK-017. Do not require real harnesses or inference for these tests.

## Current owner clarification

Owner agreed to automatic exclusion of only the watcher's own --log-file, with
startup notice, as now stated in FEATURE-004 R1. Other logs follow normal rules.
This resolves the policy blocker; historical pending/unsupported statements
below are superseded. The resumed implementation and executor verification are recorded below;
independent review remains required. No separate
specification change is needed for this explicit minor clarification.

## Execution

Assigned by manager/1 as the next implementation after TASK-008 completes verification and is submitted to original reviewer/1. TASK-004 and TASK-005 are independently accepted; TASK-008 is not a dependency. Do not start two implementations at once. Follow FEATURE-004 R1/R3/R4 and FEATURE-001 R6: hidden/moved paths, either-endpoint inclusion with exclusions, no initial-event replay, bounded debounce/max-wait and 50-change overflow/rescan, one pending batch, owner/unavailability checks and no retry after uncertain admission. Reuse accepted worker and delivery services without native harness parsing. Use isolated deterministic tests plus actual filesystem/worker checks on macOS and Docker Linux where applicable; no inference or user transcript data. Record results and platform limits in probes/TASK-006/ and link them here. Submit to original reviewer/1; prioritize any returned TASK-008 corrections at a safe separate boundary. TASK-018 remains open; preserve root LICENSE.

### Pending log-file policy and dependency evidence, manager/1, 2026-11-27

Developer identified that an explicit --log-file matching a watched glob may
trigger a notification loop. Owner clarification is pending: automatically
exclude only this watcher's own log file, or reject overlap unless explicitly
ignored. Do not implement an unapproved automatic exclusion. Independent batching,
worker and overflow investigations may continue after TASK-008 correction submission.
The existing lock resolves watchdog 7.1.1 but the declared lower bound is >=6.
A justified minimum-version correction for an already-approved dependency is
permitted within this task only after recording the required API/version evidence;
do not add dependencies or silently claim unsupported backend behavior. Reviewer
must verify the minimum, package metadata/lock consistency and macOS/Linux behavior.

### Implementation progress, developer/1, 2026-11-27

TASK-008 correction is independently accepted. Watcher implementation and isolated
tests are in progress. [Investigation](../../../probes/TASK-006/findings.md)
records dependency API/version evidence, current behavior and verification scope.
The existing watchdog minimum is now >=7.1.1; all locked versions/artifacts are
unchanged. Foreground/background and actual macOS filesystem tests pass for the
independent behavior. Full platform/build verification continues. Own included,
unignored log overlap remains unsupported pending the owner's policy; no automatic
exclusion or required-ignore behavior was selected. Do not submit this task as
complete until that policy and its tests are resolved. TASK-018 remains open;
root LICENSE is untouched.

### Preserved decision-blocked boundary, developer/1, 2026-11-27

Owner policy is still pending. Draft af366d2 is preserved and remains incomplete;
no review submission or acceptance. [Draft/evidence](../../../probes/TASK-006/findings.md)
and [state manifest](../../../probes/TASK-006/draft-state.json) retain the exact
product diff, source hashes and resumption limits. 647 portable tests pass on
macOS/Linux, branch coverage 86.60%/86.50%; Linux 119 focused, host lint/format/
workflow/build/source-wheel equality and 23 distribution checks pass. Docker had
no host mounts/test network and was removed. These are draft results. Per manager,
restore only unaccepted TASK-006 product changes to the accepted baseline with a
separate ordinary commit, then start assigned TASK-009. Keep this task assigned;
resolve the owner policy, test refinement and final documentation/verification
before returning to original reviewer. Root LICENSE is unchanged; TASK-018 open.

## Review

Record independent findings and acceptance or rejection.

### Resumed active implementation, developer/1

Manager assignedTASK006 active after wholeTASK013 submission8e5f8e0; dependencies
TASK004/005 aredone. ReadcurrentFEATURE004/001 andpreserveddraftaf366d2. Selective
reuse onlywatcher andits tests; keepcurrentWorkerSession/delivery/activation core.
Applyapproved ownlogexact-file exclusion/startupnotice, currentenrollmentbinding
andworkeradapter arguments. Reverifyactualmacfilesystem+isolatedLinux with mocks,
no inference/dependencyaddition/framework. Prioritizeanyreturned013correction
at safecommittedboundary. RootAGENTS/LICENSE preserved.

### Current watcher source and focused verification

28293cc selectiveadaptation passes89focused checks withoutCorechanges. ActualMac
open-logmove regression thenfails filename-only exclusion; capturedlogidentity
fix keepssameoutputfile excludedafterrename. Source/test correction passes91
focused includingactualhidden/moved/ignoredpaths, freshrootrecreationcapture
boundary, ownlog/otherlogs/foreground/background/quietstartupnotice andcurrent
enrollmentforwarding. Mandatoryexclusionnotice goesstderr onceperstartup, also
selectedlog; no defaultlog. See resumed-focused-final.txt/own-log-move-control.txt.
Lockedpackages/artifacts unchanged, onlyapprovedwatchdogrootminimum>=7.1.1;
resumed-dependency-bound.json comparesaccepted8e5source exactly. FullMac/Linux/
packageverification next, notclaimedcomplete. RootAGENTS/LICENSE preserved.

### Verified implementation submitted, developer/1

Executorcheckedcriteria above, notselfacceptance. Source10b9bb65c80047633e8af0711cdc9d178e8b0588
adaptsapproveddraft tocurrentworker/enrollment/adapters andapprovedownlogpolicy.
[Findings/reproduction](../../../probes/TASK-006/findings.md),
[exactverification](../../../probes/TASK-006/resumed-verification.json):1757
Mac/Linuxportablepass/5deliberatenativedeselections, actualbranch85.4012/85.5247%,
92focused, Ruff154format/workflowlint/build/29distpass. ActualFSEvents/inotify
privateprocess tests coverrequiredcriteria; rootrecreationcapture strengthened.
Finalwheelbc126fb0 matches62runtime sourcefiles. Currentprocesses/delivery/
activation unchanged; lockedartifacts unchanged/approvedminimumonly. Ownlog
renamefailure preserved beforedevice/inodefix; otherlogs stilldelivered and
mandatorynoticeonceonstderr/log evenquiet. No paidinference/nativeharness/
userstate access/Windowsclaim. Allownchecksended/containerremoved. Original
reviewer reviewrequired; TASK018 remainsopen; rootAGENTS/LICENSE preserved.

### Final independent acceptance, reviewer/1

ACCEPTED exactsubmission2b23aa4/product10b9bb6. [Review](../../../probes/TASK-006/review/review.md),
[verification](../../../probes/TASK-006/review/verification.json):92focused,1757
independentMac+1757independentLinux PASS/5deliberatenative deselections each;
actualbranch85.4012%/85.5247%,Ruff154format/build/29distPASS. Independentwheel
bc126fb0 identicalsubmittedbytes/62runtimefiles. Allowncriteria verified with
actualprivateFSEvents/inotify workers+syntheticadapter; no nativeharness/inference.
Approvedownlogexclusion/rename/notice and unchanged16lockedartifacts verified.
Originalhistory/failures/IDs/deps/executor/reviewer preserved; movedtodone.
No productedits/Windows/hosted/releaseclaim; Linuxcontainerremoved/allchecksended.
OwnerAGENTS/LICENSE andconcurrentTASK011 preserved; managernotified.
