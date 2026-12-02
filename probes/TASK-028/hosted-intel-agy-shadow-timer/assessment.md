# Wiring/timer-order validation46926750744: actual result

Exact reviewed11bb182e28d5835df8787cd6fcffdf2fe716448c,2FAIL/0errors/skips,
wholeFAIL. Artifact15630834694 ZIP496fe1e49ae3160df2632c747bbb3f5d538d96a0ad180ec4868e8606f7b0496a
verified live run/head/digest. Run/report/artifact provenance saved here. Raw log
private0600,38212B/SHA7e2116b16edbf673120333b6b4c13a03457fae2d8502637bcc430cc24ae3f9f8.
Fixed pytest summary2failed285.59s. Both failure summaries retained/no overflow.

Checkpoint fails seed-primary/controller983 after150s: setup39847ms/active111296,
MAIN1/AUX1/write1/writeerrors0/refused0. Registration/probe/available/idle true;
callbacks2/failed0/status_errors0/checkpoint_errors0. No history read (calls0/
result0), Core0/pendingFalse. IDLEreplyFalse is expected before the second IDLE
turn and does not itself identify the failed first-seed predicate.

The controller has not reached initial explicit sync/enabled history or the
pending-after_status completion branch. With checkpoint sentTrue, last loop
probe available/idle and MAIN1 but readcalls0, source control flow points to the
preceding actor.stops matching-record gate as the remaining first-seed barrier.
This is an inference from the loop/read counter, not an exported actual Stop
count or a proved NativeStop absence. No raw Stop observer JSON/error/exit or
rejection categories are retained. Earlier origin wrong-type error is absent
here, but its corrected completion path was not exercised to acceptance.

Delivery fails timer/controller983 at120s: setup37547ms/active86722ms (elapsed
124269ms at failure observation), MAIN4/AUX1/write4/errors0/refused0. Watcher1batch/
accepted1/noCLIorNative diagnostic, exact watch reply rendered, matching fresh
Stop3>floor2/currentidle verified. Watcher is stopped before timer startup by the
unchanged source path. Timer started/logseen/worker1running1, but due0/send0/
accepted0. Thus neither the first timer request/reply nor receipt-driven cleanup
was observed. Do not infer another sixth MAIN or regression of early ackcleanup
from an execution with no timer acknowledgement.

Delivery callbacks7/failed0/status_errors0/checkpoint_errors0/IDLEtrue/pendingFalse/
Core0(historydisabled), Native reads2/result2/events6, persisted7/planner3/watch
marker0. No final timer-completion/normal-exit/sync/history equality acceptance.

TimerRuntime.initialize verifies session first, then creates its interval
schedule; first tick follows configured8s. Whole controller uses its original
single case deadline. A timer initialized near that deadline could therefore
remain notdue before controller expiry; actual timer-ready timestamp/remaining
window/worker progress is not exported, so this is a source-supported possibility,
not a demonstrated cause or reason to increase interval/deadline. Worker record
running is not proof of one tick. Existing raw log contains no raw timer lines
or Stop records beyond the sanitized report.

No guessed Stop/timer/product/budget/oracle fix, extra diagnostic/run/retry or
source change is inferred. Manager/original reviewer assess the retained proof.
All prior exact PASS/FAIL evidence remains intact. TASK028WORK/all-five+shared
cycle pending/TASK016held. Owner LICENSE unchanged; no developer Native/push/
dispatch or additional run.
