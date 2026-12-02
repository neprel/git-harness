# Existing-watcher/Core diagnostic: actual result

Run46904095756 at exact reviewed a6b1abc45ae11f094ae52867e449f4092cd3f30b:
FAILED2/2, no errors/skips. Artifact15617912030 name macos-antigravity-1 is bound
to that head; downloaded ZIP SHA256c6fc0556932fc376a4ccc1f5c7c3f652dd7ec6dd25d7c4e93ff77e7b5449f345
matches live API digest. API/run, artifact metadata and bounded report are saved
alongside this note. Linux direct job skipped as scoped. Raw log remains private.

Both cases fail at seed-primary before verified registration/probe/idle or any
history read. No watcher/timer was started; no watcher code/RPC frame or on_stop7
is claimed. This run does not resolve the previous468977 watcher disappearance
or nested-checkpoint missing predicate. Earlier failed runs stay unchanged.

Checkpoint: setup37918ms/active112299ms,150s exhausted, MAIN1/AUX1/write1,
response write errors0/refused0. Last failed callback observe, GitHarnessError8,
expired, remaining120, caller observe140, phase3, parent1544ms/preparation1ms/
lock0ms/lock_enteredFalse. Failed2of2 callbacks. Existing fixed facts IDLEreplyFalse,
Coreevents0/statuserrors2/checkpointerrors1. Missing pending_stop is unknown,
consistent with unavailable final read facts; no false pendingStop is invented.

Delivery: setup37920ms/active82393ms,120s exhausted, MAIN1/AUX1/write0,
refused1/guard9 (first-response barrier expired), response write errors0. Controller
line755 is the provider-refused guard. Its last failed callback is the same
observe/remaining120/observe140/phase3/pre-lock path; parent1336ms/preparation1ms/
lock0ms/lock_enteredFalse, failed1of1. IDLEreplyFalse/Coreevents0/statuserrors1/
checkpointerrors0, watcher/timerFalse, workers0. Final MAIN1/AUX1 after cleanup.

Source runtime.observe140 evaluates budget.remaining BEFORE mutation_lock.
Measured mandatory parent validation alone exceeded status bridge's unchanged
1s budget in both cases. This includes full executable validation plus other
parent/process checks, not isolated hashing cost or lock contention. No native
admission/model/worker defect, on_stop chain or checkpoint content is proved by
this run. A global test deadline increase would not change this local1s failure;
no correction, cache, guard/budget relaxation, retry or next run is inferred.

No developer Native/push/dispatch was performed. TASK028WORK/all-five+shared-cycle
still pending/TASK016held. Original reviewer independently assesses these facts;
manager selects any further authorized action.
