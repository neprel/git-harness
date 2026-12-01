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
