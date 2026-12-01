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
