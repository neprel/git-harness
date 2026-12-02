# Completed Stop / later idle readiness handoff

Decisive actual current-suite-checkpoint-decisive uses source0a0b9b39/acceptedf7908702,
wheel58ee410f, manifesta8b68a4f. Native72/birth1796117875.35/SID961508c0-0f75-4ef0-b458-94069c6d076c.
3fixedMain/1title/no rejected request. Actual managed164 reports history_disabled;
managed204 reports current_not_idle, so the second command never called synchronize.
The second read-only Stop198 sample already reads6completed Native events, original
full Core owner matches/alive, sameSID/target, enabledhistory/no workers/no ownedrun.
Its sampled view is idle(callback184); this is NOT atomic with handler's different
current_not_idle result. Final sample sees newer idle callback227 and still Native6,
while canonical remains4. These observations establish asynchronous readiness mismatch,
not Native internal cause or missing persistence. No persistence polling is justified.

Whole case FAIL/forced Nativecleanup; no watch/timer/regular receiver/normalEOF.
Complete741096-byte network audit passes/installed111unchanged, export0/remove0/
f5b90c51 absence verified in48.912304s. Original raw files are preserved separately.

Minimal correction: when a verified completed fullyIdle/noncontinuation Stop has
original owner/source/current generation, enabled history and no live/unknown workers,
but current status is not yet idle, retain a pending Stop in the EXISTING Native view.
The next actually newer same-generation idle status publication invokes the SAME
on_stop path with that exact pending receipt. It rechecks original Native parent,
FIRST owner/source, generation, pending identity, callback ordering, worker/history
conditions and current idle state before existing guarded common synchronize.
The successful attempt clears only the same pending marker; a newer marker survives.
View publication preserves pending only within the same generation; clear/switch
cannot carry it into a new generation. Owned run/worker finalizers remain unchanged.

No new file/process/service, polling, model retry, dependency or weakened idle guard.
Original1s callback budgets stay unchanged. No new exact-turn cursor/SHA requirement
or read proxy is retained: manager clarified later valid completed prefixes of the
SAME current session remain allowed under existing common owner/prefix validation.
WIP stricter binding was removed before commit, packaging and Native execution.

25checkpoint controls pass, including real CoreSQLite deferred2->4 append/original
prefix/no-op, stale generation/Core owner, disabled history, worker preservation
and allowed later completed same-session prefix. Full owning suite and exact current
package/Native0 readiness are recorded alongside. Diagnostic shell wrapper is OFF;
final native test asserts it is off. The record-only observer cannot sync or repair.
Original independent source review precedes one unwrapped regular+nested automatic
checkpoint proof before any explicit final sync. No actual corrected outcome,
capability promotion, fullTASK026, routes or hosted gates is claimed yet.

## Independent decisive-evidence/source component acceptance — reviewer/1

Decisive14raw files matchd82b17af; all358inputs/exacta8b6manifest match0a0b9b39.
Complete741096-byte audit independently passes; controller/pytestFAIL/forced cleanup
remain. Export/remove0/actualabsence verify;48.912304s. Actual managed firstskip
history_disabled, secondskip current_not_idle identify NO sync on that second
invocation. Separate Stop198 observer and final observer read6complete Native
events; original full Core owner/alive, enabled/no workers/current source facts
verify. Final neweridlecallback227 vsStopobserver184/canonical4 is retained.
Observer is not atomic with handler: no claim that managed invocation saw that
idle sample or a particular Native internal cause. No watcher/receiver/normalEOF.

Correctedd82b17af SOURCEcomponent accepted. All358inputs/exact31ad9335 manifest,
wheelc9da5479/sdistd3ebaa7e hashes and111source bytes verify. R8Native0/11raw exact/
installedpin111/imports/15controls/exportremove0/actualabsence3.978279s checked.
Independent isolated295owning checks pass4.38s; Ruff passes/25files formatted.
Real common SQLite tests demonstrate deferred2then4 with preserved prefix/no-op,
Core-owner/generation/disabled/worker guards and permitted later valid same-session
completed prefix. No cursor/SHA proxy or exact-turn snapshot constraint remains.

Source keeps pending Stop only in existing view after verified fullyIdle/original
source/history/worker checks and verified available-but-not-idle status. Newer
same-generation idle publication re-enters the same guarded on_stop path; expected
pending/generation/callback/FIRSTowner-source/currentidle and common sync guards
are rechecked. Successful sync clears only that exact marker under target lock;
newer pending markers survive compare-clear, and generation changes drop pending.
No latest-descriptor adoption, polling/process/dependency, implicit history enable,
worker stop or shared common-service/finalizer change. Original callback budgets
remain. This satisfies7734e3cc scope clarification; not an exact-turn requirement.

Corrected suite disables the diagnostic wrapper and explicitly asserts OFF; observer
remains read-only. Actual UNWRAPPED regular/nested durability, repeat/disabled and
normal EOF proof is still pending. No corrected Native outcome, fullTASK026/caps,
route/hosted acceptance or new execution gate. Prior failed evidence preserved;
reviewer Native executions0/no product/owner/peer edits.
[Independent evidence](review-checkpoint-readiness-fix.json).
