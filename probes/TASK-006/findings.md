# Current resumed watcher verification

Ownerapproved own-log exclusion supersedes historical pending-policy notes below.
Manager resumedTASK006 after TASK013 submission; TASK013 was independentlyaccepted
f2a070c while this independent work continued. Currentimplementation reuses only
watcher/tests fromaf366d2, retainingcurrentWorkerSession/delivery/activation core.
Currentenrollment andadapterregistry are forwardedthrough existingworker APIs.

Firstresumed71focused passed;89 afterownlog/default/owner checks;92 afteractual
open-logmove correction, quietnotice andpaired own/other-log regression. Filename-only ownlog exclusion failed on
actualmacOS rename (own-log-move-control.txt). Captureddevice/inode retains the
sameopenoutputfile afterrename; otherlogs remainwatched. NativeFS/inferencefree
recordingadapter checks useprivatehomes/processes only. Full verification at10b9bb65c80047633e8af0711cdc9d178e8b0588 passed:1757 portable tests on macOS3.12.13 and Docker Linux ARM3.12.12, five deliberate native deselections; actual branch85.4012%/85.5247%, combined90.60% on host.92 focused tests, Ruff/154format, workflowlint/build/29distribution checks pass. [Exact source/artifact evidence](resumed-verification.json) and resumed-linux/ bind runtime/image/commands/removal. Finalwheel bc126fb0 matches all62 runtime source files. No native harness/inference invocation; shared processes.py/delivery.py/activation.py unchanged from accepted13.

Currentdependency evidence resumed-dependency-bound.json comparesaccepted8e5lock
tocurrentlock: all16packageversions/artifacts unchanged, onlyrootwatchdogspecifier
>=6 to>=7.1.1, aspreviouslyjustified/approved for EventsLostEvent support.
No dependencyaddition/nativeharness/modelinference/userconfig access.

---

# TASK-006 investigation

TASK-008 is independently accepted after correction f817599. TASK-006 is in
progress; dependencies TASK-004/TASK-005 are accepted. Own-log overlap policy is
still pending with the owner, so this task is not submitted or complete.

Local locked watchdog 7.1.1 source and runtime introspection are recorded in
[watchdog-inspection.json](watchdog-inspection.json). Its public EventsLostEvent
docstring specifies Linux kernel overflow notification after recursive-watch
recovery. The macOS native event type exposes must_scan_subdirs, is_user_dropped,
is_kernel_dropped and is_root_changed; FSEventsEmitter.queue_events does not map
those into EventsLostEvent. Its suppress_history option defaults false; explicit
suppression is needed to avoid startup replay. The [official v7.1.1 release](https://github.com/gorakhargosh/watchdog/releases/tag/v7.1.1)
introduces the lost-event notification after inotify repair. This justifies a
minimum of 7.1.1 for the existing dependency, matching the unchanged locked version.
These are dependency observations,
not implemented or tested product behavior.

Reproduce from works/: use `uv run --locked python` with importlib.metadata,
inspect.getsource/getdoc and dir(watchdog.observers.fsevents._fsevents.NativeEvent).
Read events.py and observers/{inotify,fsevents}.py under the installed watchdog
package; inspect Linux source without importing its libc-specific module on macOS.
The JSON hashes bind the inspected source. No native harness, inference or user
transcript was accessed.

Pending implementation choices: preserve original watcher cwd in detached startup,
normalize execution configuration for duplicate leases, use bounded pending batches
and monotonic deadlines, handle native lost-event signals and watch-root recreation.
Manager permitted a justified minimum correction for the existing watchdog
dependency. The lower bound is now >=7.1.1; [dependency-bound.json](dependency-bound.json)
verifies every locked version/artifact is unchanged and only root requirement
metadata differs semantically. Own included/unignored log overlap remains disabled
through the prior unsupported path; no exclusion or required-ignore policy is
selected. Logs outside the watched set or explicitly ignored by the user append
through the shared foreground/background helpers without detached duplication.

Independent implementation now includes hidden/component globs and normalized
move endpoints, bounded monotonic batching/rescan, native lost-event/root-rebind
handling, periodic availability and exact-owner checks, deferred delivery,
uncertain-admission exit, original-cwd detached startup, duplicate leases and
bounded observer cleanup. Shared WorkerSession uses the accepted delivery service.
An explicit bootstrap passes through the accepted worker handshake. Actual macOS
watchdog/process tests cover filesystem changes, hidden/moved/excluded paths,
root recreation, foreground Ctrl+C, detached duplicates/cwd, busy/unknown recovery,
uncertain admission, startup exit codes and append logs. Final platform/build
verification is pending; no native harness or Linux support claim follows from
these macOS/synthetic results.


## Verified decision-blocked boundary

Draft commit af366d2 is preserved, not submitted or accepted. [verification.json](verification.json)
records 647 portable passes on macOS 3.12.13 and actual Docker Linux aarch64 3.12.12;
no skips, one native deselection. Actual branch coverage is 86.60%/86.50%.
Linux 119 focused cases and Ruff pass. Host lint/format/workflows/builds,
source/wheel equality and all 23 clean distribution checks pass. The pinned Docker
snapshot has no host mounts and tests ran after bridge disconnection; container
removal is confirmed. linux-* files record snapshot/image/runtime and commands.
These results verify the draft's independent behavior; they do not complete
TASK-006 or decide its own-log overlap policy.

Manager authorized preserving the exact draft, then restoring only its unaccepted
product diff to the accepted baseline in a separate ordinary commit before TASK-009.
[draft-state.json](draft-state.json) binds all 12 product paths, their draft/baseline
hashes and the source commit. [draft-product.patch](draft-product.patch) retains the
complete product-only patch for later three-way application. Root LICENSE is not
included. The source commit remains reachable; no Git history is rewritten.

After the owner decides the log policy, restore/apply only this task's product diff
on top of the then-current accepted product, resolve changes without overwriting
later work, implement the policy, update product documentation/test map and rerun
verification at the exact final revision before submission. Strengthen the native
root-recreation test by taking a capture-count boundary immediately before root
recreation; its current predicate can observe a previous rescan. Do not treat this
preserved draft or its unsupported overlap branch as a complete watcher release.
TASK-018 remains open; no native harness, inference, publication or Windows claim.

## Reproduce the resumed implementation

Run from works/ at source10b9bb65c80047633e8af0711cdc9d178e8b0588:

    uv run --locked pytest
    uv run --locked pytest tests/unit/test_watcher_batches.py tests/unit/test_watcher_options.py tests/unit/test_watcher_runtime.py tests/unit/test_watcher_command.py tests/unit/test_worker_session.py tests/integration/test_watcher.py --no-cov -q
    uv run --locked ruff check src tests scripts
    uv run --locked ruff format --check src tests scripts
    uv run --locked python scripts/lint_workflows.py
    uv build
    uv run --locked python scripts/verify_distribution.py
    uv run --locked python ../probes/TASK-023/linux-verify.py 10b9bb65c80047633e8af0711cdc9d178e8b0588 ABS_UNUSED_DEST

The Linux portable driver retains image91efc293/no mounts/networknone/removed,
no native clients. Actual watcher subprocess checks use onlyprivate recording
adapters/homes/processes andwatchdogFSEvents/inotify events. Hidden/moves/ignore,
rootrecreation afterfreshcaptureboundary, overflow/busy/unknown/offline/ownerchange,
uncertainadmissiononce, foregroundCtrlC/backgroundduplicate/cwd/logappend andonly-
own-logmove exclusion are covered. Fixed-time unit checks cover default10s/60s/
30s/10m/50changes andexplicitoverrides. These checks do not establishWindows or
new nativeharness support. Original647 draftresults andfailedown-logmovecontrol
remainqualified historical evidence; no regressionfailure is hidden.
