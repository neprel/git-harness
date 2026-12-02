# Fresh Stop observer: source findings and remaining uncertainty

Existing actual46910885702 proof c69ff519 is unchanged: checkpoint PASS; delivery
has an accepted live watcher but no new matching test Stop record by120s. No
new Native/dispatch/retry/probe was executed for this source investigation.

## Separate command paths and source provenance

Native configuration contains TWO independent Stop command entries: generated
product git-harness/Stop registration --completed-turn (3s), and fixture-only
current-native-test/Stop hook.py (3s; also SessionStart). Both test3s definitions
and base observer originate b92cca98. Optional view/Core observations were added
to hook.main in cd878dac, expanded/extracted to read_facts in0a0b9b39. The product
callback allocation correction634bb138 did not change this test observer.
No approved specification gives this supplementary observer its own3s SLA;
respecting the existing Native envelope and exact proof guards remains required.
No timeout increase is proposed.

hook.main reads bounded stdin, parses a UUID SID and fixture owner record, verifies
actual Native PID/birth/cwd/workspace/executable path/FULL executable SHA and
ancestry up to8, then marks origin_verified and retains the Native Stop payload's
fullyIdle/continuationActive. Only after this authority is checked it calls
supplementary read_facts: environment/selected target/view/Core owner/worker
records/history state and read-only SQLite history, source-generation and final
view comparison. History read has its own1s budget; that is not one shared3s
observer watchdog. read_facts contains no direct runtime.current call or extra
full-executable hash; do not describe it as a measured second hash. Actual time
for any of this observer path is unretained.

Ordinary Python exceptions in read_facts become status_observation_error; outer
verification failures become error_type. Native termination before the final
write cannot leave either field. After all work, an existing fewer-than16hook
files assertion runs, then the sole hook-Stop-PID.json write and protocol{}.
There is no observer-start/pre-read record. Missing file can therefore mean no
Native invocation, failed/killed observer, or pre-write failure; no one actual
cause has been demonstrated.

## Exact predicate and alignment

Actor.stops reads hook-Stop-*.json and accepts only origin_verifiedTrue,
record.ppid==currentActorNativePID, record.conversation_id==actor.sid,
fully_idleTrue and continuation_activeFalse. The observer itself checks original
Native birth/cwd/executable/SHA and ancestry before setting origin_verified.
The immediate-parent predicate is stricter than the observer's bounded-ancestor
check, and is preserved. Configuration uses exec for the observer; no retained
new rejected PPID/SID record establishes an actual mismatch.

watch_stop_floor=len(actor.stops()) is captured after watcher startup/running
verification and before creating trigger.watched. completed_idle first requires
current Native idle, then len(stops)>floor. fresh_completed_stop uses count only;
it does not compare enrichment observer_callback/status_callback timestamps.
Filename includes observer PID; the UUID/source flags are authoritative, not a
later history read. No change to count/floor/SID/parent/idle/completion semantics
is proposed. Background worker exits/lease and product checkpoint callbacks are
separate evidence. Seven completed status callbacks and zero managed errors do
not prove the supplementary test observer completed.

## Retained data limits

Artifact contains only bounded macos-antigravity.json. Raw job has zero matches
for hook-Stop-,status_observation_error,origin_verified,fully_idle,
continuation_active,current-native-test,hook.py and completed-turn error prefix.
No raw observer file, all-file count, rejection categories, hook exit/timeout,
per-event stamps or started phase is available. File-cap16 is not ruled out by
matched Stop count2. No existing observer error/status has been found to export
retroactively. Do not infer NativeStop absence or observer3s expiry.

## Smallest source-supported proposal for consultation

There is an unnecessary structural dependency: a correctly verified Native Stop
cannot be observed until supplemental metadata/history diagnosis completes. None
of those supplementary fields participates in Actor.stops or completed_idle;
controller main already calls the same read_facts helper in its existing final
assessment. Minimum candidate correction is remove ONLY hook.main's optional
read_facts enrichment/catch block; retain read_facts and its final-controller
call. Then the existing single JSON write follows mandatory verification and
flags immediately (existing filecap and protocol remain). All full hash/original
owner/SID/parent/payload/freshStop/count/idle guards and Native3 envelope stay.
No extra writer/process/timer/cache/retry or public/product change. This reduces
unrequired diagnostic work; it is not a proof of this run's actual timeout cause
or a guarantee the next Stop will be present.

Original reviewer assesses whether this structural correction is justified before
manager selects implementation. No helper/fixture source has been edited here.
Alternative essential facts, if requested instead: cache counts of all already
read Stop files versus rejected origin/PPID/SID/idle/continuation/error categories
inside existing Actor.stops reads, without new reads or names/paths/PIDs. This
would distinguish missing from rejected records but still cannot prove a Native
invocation that dies before its first file. Do not add that export or another run
without the concrete selected scope.

## Authorized structural correction and executor checks

Manager approved removing ONLY the optional read_facts enrichment/catch block
from hook.main. Original reviewer independently found this the smallest justified
fixture correction: supplementary fields never participate in acceptance. No
actual timeout/NativeStop-absence cause or guaranteed future success is inferred.
The implemented hook delta deletes exactly those4lines. All read_facts helper
code and existing controller-final call, full SHA/original process/birth/cwd/
ancestry/SID/flags, filecap16, sole write, protocol{}, fresh count/currentidle and
Native3 envelope remain byte-unchanged. No product or new diagnostic change.

580 focused PASS13.11s (agy-stop-observer-controls.log); Ruff/format2files PASS.
Eleven private fake-process cases execute actual hook.main and Actor.stops with
real temporary identity bytes/hash/JSON and forbid read_facts from being called.
Valid Stop is accepted; valid SessionStart writes its single record without
creating a Stop. Invalid UUID/birth/cwd/workspace/executable/SHA/ancestry records
never become matching verified Stops. Busy/continuation retain exact payload
flags but remain rejected by unchanged Actor.stops. Each case retains exactly one
record and protocol{}; no extra metadata/history observation gates publication.
Existing original Stop/fresh/currentidle guard tests also pass.

Whole hook file exactly equals c2f30e8b after deleting only that4line block;
product/controller/oracle/helper-call/configuration/hooks/bounds/runner/workflows
unchanged (agy-stop-observer-source-controls.json). Initial Ruff grouping/line
format findings were corrected before final checks. No Native executable calls.

From works/:

```
uv run --locked pytest -o addopts= -q tests/unit/test_antigravity*.py tests/unit/test_native_isolation.py tests/unit/test_ci_release.py
uv run --locked python ../probes/TASK-028/check_agy_stop_observer_controls.py
uv run --locked ruff check tests/native/antigravity/hook.py tests/unit/test_antigravity_acceptance_protocol.py
uv run --locked ruff format --check tests/native/antigravity/hook.py tests/unit/test_antigravity_acceptance_protocol.py
```

Coherent source returns to original reviewer before manager's next actual
validation. Old completed-turn PASS and delivery FAIL proofs stay exact-source
qualified; this source-only checkpoint does not establish Native delivery/timer
completion. TASK028WORK/all-five+cycle pending/TASK016held/LICENSEfac6 preserved.
