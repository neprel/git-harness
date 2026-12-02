# Two internal callback caps: actual macOS result

Run46907577260 exact reviewed3e054dfcb93d7984dbc4d5dd5c389d94b3f29c09:
2tests,1failure,0errors/skips; whole run FAILED. Artifact15618433877 is bound to
that head; downloaded ZIP SHA2569553504511596862660036ef2f5d702ec50b8835aeb654bb2438078451cd9fbd
matches live API digest. Run/API/artifact/report metadata retained alongside this
note. Raw job log is private0600,36437B/SHA133247fa4283b8d1747fb8e74d07d8527d4c63899377c47b03aa7d1e8cf73482.
Only safe source/count facts are exported. Fixed pytest summary is1failed/1passed
in201.60s (job-log-summary.json); failure facts identify delivery as the sole case.

## Completed-turn case PASS, delivery case FAIL

The existing test_existing_tui_core_and_completed_turns passes. Its unchanged
assertions require regular and nested automatic checkpoints BEFORE explicit sync,
repeat-sync no-op, disabled-history preservation, original owner,4MAIN/no rejected
requests and both normal Native exits. No private successful controller JSON was
exported, so no unrecorded timings/callback counts are invented for that case.
This is one qualified actual scenario, not all-client/shared-cycle acceptance.

Delivery fails watcher/controller898 at workers(actor)[0] on an empty list.
Setup37188ms/active74830ms;120s deadline NOT exhausted. MAIN4/AUX1/write4,
response write errors0/refused0; registration/probe/available/idle verified.
History readcalls2/result2/native events6; no error. Watcher started, Native exact
watch reply/fresh completed Stop/idle all true; timer not started,workerrecords0.
Native persisted8steps/4planners/incomplete0, one watch-marker step type15/status3.
All7 status callbacks completed/failed0; status_errors0/checkpoint_errors0,
exact IDLEreplyTrue, pending_stopFalse. Coreevents0 is expected while delivery-only
history remains disabled; native read_events6 is a different observation.

Watcher log fixed facts now establish an actual recognized CLI terminal error:
w_cli_errors1/w_cli_code1 = delivery_uncertain. Source WorkerSession.send raises
that error with ExitCode5 before WatchRuntime prints a returned send status;
lease cleanup can remove worker records. Actual child wait-status is still NOT
retained, so source-defined ExitCode5 is not reported as an observed wait result.
No automatic resend or fallback after uncertainty is authorized.

There are2batches,1returned unavailable status,1Native unverified diagnostic,
0returned accepted/deferred/uncertain/unsupported statuses. Last unverified
Native frame is stage8 (second selected_model expression before SEND),
GitHarnessError8/budget_expiredTrue/startedFalse/reply_kind0, with no retained RPC
failure frame. This proves a pre-SEND failure on an unverified attempt; it does
NOT identify the later CLI uncertainty's exact branch/attempt. Do not combine
that startedFalse with the fatal delivery_uncertain to claim impossible
classification. Two batches/status/frame summaries do not preserve complete
per-attempt ordering or reason text. A later Native send can succeed silently,
then Adapter.send's post-admission current-view check can conservatively return
uncertain; this is a source-supported possibility, not observed exact branch.

The test watcher and timer public commands still explicitly request --timeout3s,
separate from the corrected private status/Stop callbacks. Adapter.send shares
its supplied operation budget through current-view validation, native model/send
checks and post-admission current validation. Full hashes and all original guards
remain mandatory. No isolated hash duration or final uncertainty timing is
measured. Changing worker operation timeout, product budgets, guards or diagnostic
schema is not inferred from this run; manager selects the next concrete scope.

All older failures remain intact. TASK028 stays WORK/all-five+shared-cycle pending;
TASK016 held. No developer Native/push/dispatch/retry/additional run. Original
reviewer independently assesses this exact artifact and source.
