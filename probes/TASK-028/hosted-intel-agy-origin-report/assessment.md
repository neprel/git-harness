# Origin/report actual validation46923437335

Exact reviewedbd23c4e7ea1415e9b89ec4a87b60c411880e5638,2FAIL/0errors/skips,
wholeFAIL. Artifact15630032141 ZIP3ed32812176531abc6cbed1862c2b7401a42f12a1099bc3c994f82b01e88db3d
is live-run/head/digest verified; report/run/provenance saved here. Raw log private
0600,38514B/SHA9ed638b06063722ee6452c973bfd78c9d6cef9c2ba8a19ba40f6036036b68a25.
Fixed pytest summary2failed272.50s. Both bounded failure records are retained:
compact file-equivalent sizes1022/1887B (duplicates from existing glob), no report
overflow. This does not recover earlier attempt2's lost delivery record.

## Checkpoint: confirmed origin variable shadowing defect

Nested-checkpoint/controller983/150s exhausted: setup39020/active111129ms,
Main2Aux1/write2/refused0, available/idle/registration/probe true. Native history
reads77/result2/events4, exact IDLEreplyTrue, Core2/pendingTrue. Callbacks4/failed1,
laststageafter_status/error9HistoryConflict/budget_expiredFalse, innermost site123
unknown code0/calleron_stop7line121. This is NOT another budget-expiry fact.

Exact source runtime._parent_from_origin123 raises only for wrong context TYPE.
registration.main69 assigns result,origin=runtime._observe; its existingline75
then overwrites origin with runtime.context(session) dictionary, and93 passes that
dictionary to after_status. This is a confirmed wiring defect in9525faca, missed
by local tests that called runtime._observe+after_status directly and mocked
registration's boundary. It is not a native-origin change or invalid NativeStop.
Small correction: name that existing metadata dictionary context, preserving the
actual local origin; add an actual registration.main-through-Core regression,
without mocks at the observe/register/capture/after_status boundary. Original
reviewer receives correction; no new origin API/guard/timeout needed.

## Delivery: watcher verified, timer phase reaches extra MAIN refusal

Delivery stage timer/controller759 fails provider.refused guard, NOT its120s
deadline. Setup37278/active75409ms, Main5Aux1/write5/writeerrors0/refused1. Refusal
route1/guard3 is main request limit: current Main5==limit5, allowed4. Thus an
additional MAIN request beyond the five quota was refused before further schema/
admission validation. Do not call this a wrong timer envelope (guard4) or first
response expiry (guard9). Underlying request source/order beyond these facts is
not retained.

Watcher batch1/accepted1/noCLIorNative diagnostics; freshmatching Stop3>floor2 and
idle/rendered exact watch reply verified. Watcher stopped before timer startup by
unchanged source path. Timer started, logseen/due2/sendstatus1/accepted1, worker1/
running1. Native cached probe unknown at final sample, callbacks8/failed0, status/
checkpoint errors0/IDLETrue/pendingFalse/Core0disabled. Native read6/persisted7/
planner3/watchmarker0; no final-sync/normal-exit/timer-completion acceptance.

Source stop_accepted_timer correctly uses acknowledged first delivery and keeps
reply/Stop checks separate, but controller calls it only after actor.current and
available-session gating. A second scheduled tick may occur while that gate is
unverified or a send itself spans an8s interval. The observed due2 and accepted1
are compatible with recurrence outrunning cleanup; no exact binding of refused
MAIN to a specific tick or Native internal request is exported. Do not weaken
provider quota/freshStop, infer a product resend after uncertainty, or change
interval/timeout/deadline from this inference alone. Manager/reviewer select
source investigation scope after the confirmed registration correction.

Previous FAILs and qualified checkpoint/accepted-watcher proofs remain intact.
TASK028WORK/all-five+cycle pending/TASK016held. No developer Native/dispatch/
retry/push or new run. Owner LICENSE unchanged.
