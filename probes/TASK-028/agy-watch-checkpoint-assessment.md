# Two concrete failed boundaries: retained-proof/source assessment

READONLY after46897742951/exact0154c40d. Both tests remain FAILED. Original reviewer
independently verifies run/artifact15612432603 ZIPe5b625ea and the checkpoint source
mapping below. No source change, Native execution, retry or timeout fix.

## Watcher840

Facts: public background watcher startup returned0 and its one initial worker record
was verified running before trigger creation. The command selects one created-file
batch with the controlled message, debounce200ms/max-wait1s and --timeout3s.
That3s is WorkerSession's operation budget, not the separate Native3s hook setting.
The detached child runs the same public watcher command without --background and
with the internal bootstrap path; no separate public message process is launched
by WatchRuntime.tick for the batch.

After one batch, fixed provider Main4/write4, exact controlled watch reply rendered
and fresh completed Stop/current idle were observed. Then workers(actor)[0] fails
IndexError because no current .pid records are returned. Timer was not started;
this failed before required manual watcher stop, not after a successful lifecycle.
These native facts do not prove the worker's delivery acknowledgement or exit code.

Source WatchRuntime.tick prints batch, calls WorkerSession.send, and prints send
status ONLY if send returns. WorkerSession.send performs its check/deliver/current
checks. UNCERTAIN specifically raises delivery_uncertain with ExitCode5 before
return; owner_changed/unsupported/OS paths can also raise. Thus a native input may
be processed/replied while managed confirmation fails, with no send-status line.
The worker context finally marks proof closed, releases lease and removes PID/
proof files; that closure can precede final observer cleanup/CLI error printing
and OS process exit. Missing records are compatible with this safe terminal path,
not evidence that waiting longer will recreate the required running lease.
No retry/fallback or weakening of the active-worker assertion is justified.

The actual batch error and child returncode cannot be recovered from retained
proof. watcher_errors counts EVERY git-harness: line, including the added Native
send/RPC diagnostics; ordinary CLI errors instead use code: prefixes such as
delivery_uncertain:/owner_changed:/operation_failed:. One counted prefix therefore
is not an identified CLI error. Log has batch1/no send-status counters, but none
of its actual lines were exported. Artifact contains only bounded JSON; private
job log contains zero watcher.log, batch, CLI-code or git-harness prefixes. Counts
are in agy-watch-checkpoint-source-facts.json. Private pytest/controller temporary
files are gone; no existing child exit handle/status is retained in the report.

Smallest remaining observation: parse only fixed existing CLI error code and
Native send/RPC scalar frames from the watcher.log that controller already reads.
Do not add a process probe, new send or raw log/body export. Map a known code to
its source exit classification without inventing an observed child exit code.
If exact actual exit status is required, existing proof lacks it; do not infer5
merely from the compatible UNCERTAIN path. Do not select a3s/15s change without
that missing batch/error fact.

## Nested checkpoint921

Facts: primary Main2/write2, idle,83 already-performed history reads ending with4
Native events and no caught conflict;150s deadline exhausted. This establishes
partial native context progress, not automatic Core completion or exact reply match.

Original reviewer maps exact after_status source flow to checkpoint.on_stop201:
runtime.current(session, budget.remaining()), called from after_status109 for a
pending Stop. Budget failure occurs evaluating the argument BEFORE current starts.
Preceding on_stop work includes native_parent validation, captured origin/view/
worker/store checks using the inherited remaining status callback budget. The
closed caller code0 means on_stop was absent from the enum, not a distinct new
native failure. Native/current owner/model checks must remain unchanged.

The nested predicate additionally needs actor.replied(IDLE_REPLY) AND Core history
length4. The public failure JSON exports neither that reply-source boolean nor
Core canonical_event_count. Both are ALREADY retained in private controller.actor
(reply_sources/canonical_event_count); final_read_facts and managed_error_counts
are likewise computed but not in the bounded uploaded summary. Failed after_status
proves an automatic-checkpoint attempt failed, but does not by itself identify
which final predicate remained false after any other callback. Do not equate
Native4 with Core4, or count4 with exact controlled assistant reply verification.

Smallest remaining observation: reuse existing verified-reply-source flag, Core
canonical event count, pending/checkpoint facts and bounded managed error counts;
add on_stop to the fixed caller enum. No additional read/sync/repair is needed.
Keep every automatic-before-manual-sync, owner, source-prefix/loss and reply guard.

## Measured parent failure is separate

Delivery's last failed observe callback records parent1054ms/prepare0/lock0,
callerobserve140/phase3/lock_enteredfalse. This proves whole mandatory parent
validation exceeded1s before lock entry. It does not isolate hash cost or prove
that this callback caused the worker's terminal error. The last failed callback
summary can coexist with later successful registration/idle (failed2 of7).

No polling, cache, owner/hash/model relaxation or guessed deadline repair is
selected by this assessment. Existing status1/completed-turn1/Native hook3 and
all qualified failures remain. TASK028WORK/all-five+cycle pending/TASK016HELD.
