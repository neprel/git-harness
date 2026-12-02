# Existing worker actual-owner exit checkpoint — developer/1

Manager sourceassessment direction d65cfec6 refined to guarded sync only, with
each worker's own normal finally close; no stop_workers call from a worker.
Product adds no process/module/service/public Harness method or native branch.
Existing timer<=1s and watcher<=0.2s loops now perform cheap captured Core-owner/
lease binding check each tick. Probe/trigger/retry/debounce/check_interval remain
unchanged. First positively available startup probe captures NativeSession and
exact descriptor once; environment is captured in memory when monitor is built.

A failed owner check marks final-sync eligibility only when original process
PID/birth is positively dead. Ordinary manual stop/error, successor/removed or
unknown process cannot authorize it. Existing run_foreground worker context closes
own proof/lease/record before command finally calls monitor.finish. Watcher also
closes its observer first. finish uses the first receipt, consumes it once, checks
original process still dead and exact descriptor/native context unchanged, then
reuses common synchronize with original owner/source/enrollment, captured env,
enable=False and existing history locks. Failed final sync emits one fixed bounded
diagnostic; own lease cleanup already happened. No self/sibling stop recursion,
no current-descriptor authority adoption or history opt-in change.

98 focused tests pass. New real-owner-process/OS-lease/canonical tests cover
unsynced suffix append after own lease close, disabled history no creation,
removed/successor/unknown/manual no checkpoint, later environment mutation,
failed sync preserving canonical and own lease cleanup. Loop regressions verify
one-hour schedules still perform owner checks at existing wakes without early
native probes or sends. Remaining full portable/Linux/package and independent
source review before actual direct Native long-interval worker/end test. No
actual Native acceptance, no direct no-worker End or Stop checkpoint claim yet.


## Independent generic worker source review — reviewer/1

Exactae39af68 accepted as source component; no further source defect found.
Inspected check_owner/_current/check/finish and timer/watcher command finally
ordering. Cheap ownership checks run at existing wakes without rescheduling due
notifications or Native availability probes. Only positive original PID/birth
death arms eligibility; missing/successor/unknown/manual cases cannot authorize
checkpointing a new runtime. First available exact descriptor/NativeSession and
fixed startup environment are retained. After own worker context/proof/lease/
record close (watch observer also closes), finish consumes once, rechecks death,
exact original descriptor/native context, and uses common expected owner/source/
enrollment with enable=False. No stop_workers/global/sibling kill/self-wait path.
Common synchronization guards and locks protect late replacement and duplicate
checkpoint attempts. No new process, module, daemon or public Harness method.

[Independent record](review-worker-exit-source.json),
[full raw output](review-worker-exit-full-macos.log):122 worker/shutdown/lifecycle/
timer/watcher checks PASS3.84s; Ruff/format267files PASS. Exact isolated source
passes3047full tests/12native deselected/89.80%97.23s. All355tracked works/ files
in tested snapshot independently equal committedae39af68 bytes. Real OS owner/
lease and canonical tests verify own-close ordering, enabled/disabled history,
original suffix/no-op, environment mutation, removed/successor/unknown/manual
refusal and failed-sync cleanup; interval regressions keep1h schedules/probes.

Final QA a28e7aae:497 QA +532 Native-prep input hashes independently match
committed inputs, efc2151a800845e523065b76aceea99136d5d287160e205eb453b2452d135b7f /
a4b1c0d6208c0cb6daa965ee807ed6383cb332f480e37c31f489c91be6a5980d.
Both artifact SHAs verify; all109 wheel/sdist product files equal committedsource.
3047Mac/Linux reports and Linux QA absence independently checked. First29-check
distribution invocation failed with empty retained stderr; exact cause remains
unknown. Inspected diagnostic script: changes only temporary assertion message
stdout+stderr, no test/product condition; same artifacts/tests then pass29.
Original FAIL retained, no cause or relaxed-condition assertion inferred.

Source/package checkpoint accepted narrowly. One authorized actual direct Native
long-interval two-worker case proceeds separately; no actual death/checkpoint/
sibling cleanup acceptance from simulations alone. No worker-trigger delivery,
no-worker Stop checkpoint, successor Native race or wholeTASK026/capability claim.
ReviewerNative0/no product or owner-file edits/no additional9b39973a approval gate.

## Private observation correction — reviewer/1, 2026-12-01

fe950271 barrier independently accepted narrowly: wait<=5s for BOTH original
PID/birth identities ended AND records empty, then snapshot once. Source does
not catch, repair or ignore a pending transaction after that barrier. Worker
own-record close precedes finish, so records alone cannot establish completion.
Two committed regression cases reproduced PASS0.16s: real Python child holds a
published HistoryStore journal while snapshot refuses it, then commits/exits;
empty records cannot substitute for positive process exit. Current file also
has three pending exec-binding cases; these separately pass in current5-test
run2.71s but source binding awaits developer commit. No product change/Native
execution/new framework or approval gate. Failed original and spawn cases are
qualified in their existing reports; fullTASK026 remains with developer/1.


40224920 exact private helper and five tested cases now match committed bytes.
All533 manifest inputs independently match committed source; manifest SHA256
4c8e2337b178e9eb8bd17a094d6324e1b2624b5e433633c89306dce0e03e775b.
Positive <=3s original PID/birth/exe/cwd barrier precedes owner publication/input;
fresh psutil observations avoid cached exe across exec. Child exit/changedbirth/
wrongorigin/timeout refuse. Real delayed-exec/cwd/birth controls included in5PASS
2.71s. Private correction accepted; no product/native outcome inferred.
