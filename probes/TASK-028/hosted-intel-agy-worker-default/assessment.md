# Positive worker-default validation: actual result

Run46910885702 exact reviewed98c0bb35a2c7e04b64e97b04b89b2dc50723b8c5:
2tests,1failure,0errors/skips; whole run FAILED. Artifact15622556235 is bound to
that head; ZIP503e5a0ebef2d1a0cce0e4cabbee729200c4ce4d900682db4352f4d537d4aaa1
matches live API digest. Safe report/run/artifact provenance retained here.
Private raw job log0600 is36697B, SHAe6d93bfbb57946c7e7c3ef284079fbc2dc85b59fd4e6599b6c593625f92b352f.
Fixed pytest summary1failed/1passed202.99s is separately recorded; sole failed
case is delivery. Linux direct job skipped as scoped.

The unchanged completed-turn test again PASSes at this head. Its original
regular/nested automatic-before-manual checkpoint, no-op, original-owner,
disabled-history, MAIN4/no refusal and normal-exit assertions remain qualified.
No successful-case private timing/controller data is invented.

Delivery progressed to a live accepting watcher but timed out at controller979
(final primary completion assertion), stagewatcher. Setup39013ms/active81456ms,
120s exhausted. MAIN4/AUX1/responses4/error0/refused0, registration/probe/available/
idle confirmed. Status callbacks7/failed0/status_errors0/checkpoint_errors0.
Exact IDLEreplyTrue/pending_stopFalse/Coreevents0 (history still disabled),
existing Native reads2/result2/events6. Timer not started.

Watcher record1/running1, exactly1batch/accepted1; other send statuses0. No
recognized CLI error and no Native diagnostic frame in the already-read watcher
log (w_diag_lines0/w_cli_errors0/code0). This observed run has acknowledged
acceptance and a live worker, unlike the previous fatal uncertainty run; it does
not prove every future15s operation will succeed. No delivery retry/fallback.

The test's exact watch reply is rendered and provider watch response is written;
Native current idle view is true. The missing guard is fresh completed Stop:
watch_stop_count2 == floor2, completion_fresh_stopFalse/trigger_readyFalse.
Thus timer startup is never reached. Native persisted7steps/3planners/none
incomplete, no persisted watch marker; last type14/status3. Displayed-only Native
history remains qualified, not reconstructed. Final Main4/Aux1 after cleanup.

Actor.stops filters test hook JSON by origin_verified, original immediate parent
PID, same SID, fullyIdleTrue and continuationActiveFalse. The missing fact is a
NEW MATCHING verified test observer record, not proof that Native never emitted
a Stop. Test hook.py writes its record only after full original executable hash,
ancestry and (Stop) read_facts. An observation failure or configured3s Native
hook timeout could prevent a matching record; actual observer timing/error/file
counts are not exported in this artifact. No such cause is claimed. Existing
status callbacks completed does not prove the separate Stop observer completed.
Private callback status/error counters cover different command paths.

No new guard/budget/observer change, skipped Stop predicate, extra test window,
new diagnostic or rerun is inferred. Manager/original reviewer assess the existing
proof/source next. All prior FAILs preserved; checkpoint passes remain qualified.
TASK028WORK/all-five+shared-cycle pending/TASK016held. No developer Native/push/
dispatch/retry. Owner LICENSE unchanged.
