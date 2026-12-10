# Exact worker parent-ready timeout — read-only assessment

Actual48356036219 MacChannels failure is parent worker_start_timeout / "worker did not initialize within timeout", after startup readiness and before Main0; the child log is empty. Original evidence ../hosted-review-48356036219/native-first-failure.json and official logs remain unchanged. This identifies the parent wait path, not a child stage, historical older timer5 cause, CPU-load cause or nonadmission.

## Source sequence and lock scope

TimerCommand.execute reads owner/registration and captures binding before invoking start_background. No parent mutation_lock surrounds spawn or its readiness loop. start_background831 creates private starting bootstrap, opens supplied log, spawns, THEN creates deadline now+timeout. While now<deadline it reads ready, validates an actual published running lease/owner/fingerprint/record/child PID, else checks child exit and waits at most0.01. At expiry it raises the exact parent error, terminates an apparently-live child with existing finite cleanup grace, and removes temporary bootstrap. It does not export last child initialization stage or ready-file final snapshot.

Child TimerCommand builds WorkerSession then run_foreground→worker493. worker validates bootstrap fingerprint and acquires target mutation_lock. Under that lock it verifies original owner/current enrollment, acquires nonblocking equivalence lease, runs initialize, rechecks owner and enrollment, publishes proof and record, and finally atomic ready. It releases mutation_lock before yielding to event loop. Another actor may contend for this lock, but no parent-held self-deadlock is present in the inspected call path. This does not prove absence of external contention in483560.

TimerRuntime.initialize206 invokes session.check BEFORE setting schedule/next_check. Actual WorkerSession.check performs current-owner/enrollment checks and adapter availability probe; unknown breaks continuous offline time and returns rather than waiting for availableTrue. Thus a fast legitimate UNKNOWN does not itself delay ready until idle. Required owner/enrollment changes, unsupported adapter and malformed/failed proofs retain their product failure behavior. The initial probe or other setup/I/O may consume time before publication. Child operations use passed timeout independently; parent has its own total spawn-to-ready interval, not a shared remaining budget.

Fixture core explicitly passes --timeout15s to every invocation; CLI default is DEFAULTS.timeout="15s". They currently coincide, but this is both a public command operation budget and an explicit functional fixture argument. Removing CI job caps does not change it or authorize treating actual product timeout as functional success. No budget change is proposed here.

## Ordinary controlled evidence

control.py reuses existing test_workers.worker_spec plus workspace/fake_harness/processes/FakeClock, actual start_background, actual worker/proof/record/ready code, actual WorkerSession and TimerRuntime. Popen is a finite stand-in, not a new Native worker/client; actual OS mutation-lock acquisition and controlled actual worker-context entry use a disposable synthetic owner fixture. Five cases with explicit logical stage advancement; no wall sleeps/new thread/collector/framework/product edits. Existing two parent branch tests and initial-probe scheduling test also run. Total9P0.31s; raw controls.log/XML/control-results.json retained.

- Fast idle and fast UNKNOWN both publish and validate ready with EMPTY child log. UNKNOWN has no delivery receipt but initializes schedule normally.
- Initial probe14.99 logical seconds (within requested15) plus controlled0.02 record-publication overhead publishes ready at15.01. Parent last read was starting; its next while condition rejects deadline and never rereads now-ready bootstrap. It raises worker_start_timeout and terminates. This concretely demonstrates the boundary race and why a timeout/empty log is not nonpublication/nonadmission proof.
- Controlled initial-probe15.01 gives the same timeout after ready; this models a delayed stage, not proof an actual budget-aware probe may exceed its allowance.
- Controlled no-child-bootstrap progress also gives parent timeout with EMPTY log, without any initialization/publication. Identical public symptom therefore cannot distinguish stalled import/bootstrap, lock, initial probe, postcheck/publication or already-published boundary race.
- At actual parent spawn boundary an independent OS mutation_lock acquisition succeeds. During actual initialization another descriptor is refused with lock_timeout, confirming lock ownership is child-stage, not held by parent.

## Disposition and exact limitation

A real parent-ready boundary race is reproducible under explicit stage control. It is NOT established as483560 root cause. Actual child start/probe/lock/publication stage times and final bootstrap status were not exported; no CPU saturation/scheduling/lock-wait evidence supports a specific historical claim. Empty log and empty closing_worker do not fill that gap.

Smallest next action is a manager-scoped decision on bounded closed stage/timing and final bootstrap evidence in the existing worker/log route before any behavior/budget change. Do not retry an uncertain timer, increase15, publish ready before required checks, relax owner/history/probe criteria, or infer no worker was admitted. No source patch, newCI/Native execution, push, lifecycle action or additional research is needed from developer before disposition. All440 works+CI frozen bytes remain unchanged, LICENSE and index preserved; checks.json records verification.


## Precision follow-up: strictly timely ready skipped at final boundary

Manager correctly distinguished original15.01 publication AFTER15 from loss of a timely acknowledgment. One additional existing FakeClock/parent control now isolates publication strictly BEFORE15 during the existing final sleep/read gap. No production source, ready protocol/timestamp field, grace period, budget or validation changed. Original9-case run artifacts remain unchanged; this is a separate1P/6deselected/1warning0.30s run, not an invented combined run.

Exact observed logical sequence (timely-ready-result.json): parent last read starting at14.99; existing sleep began14.99; actual worker initialization/proof/record/ready publication at14.995000000000001; parent resumed15.001000000000001. Before resuming, the controlled ready is verified against EVERY original parent success predicate: running record/id, worker_is_current exact original owner/enrollment, agent id, public record equality, nonduplicate PID equals actual worker process, proof fingerprint equal. It is not a malformed or foreign acknowledgment. EMPTY child log remains.

Parent then tests time<deadline before rereading ready, skips the timely valid publication and emits worker_start_timeout/terminates. This distinguishes a lost timely ready from merely late initialization. The child is a finite stand-in entering the actual worker context with existing disposable-owner fixture; logical scheduling is explicit, not actual Native load. It does NOT prove483560 took this sequence or that increasing timeouts is appropriate.

Initial isolated follow-up collection used the pytest executable outside works test paths and could not import tests; no control executed/source modified. Raw failed log/XML retained as timely-ready.log/xml. Running uv's Python module from works supplies the existing test package path; final raw timely-ready-final.log/xml and exact receipt retained. No new dependency/framework/thread, wall sleep, Native process or source edit.
