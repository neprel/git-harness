# Closed-stop versus final history checkpoint

Known-RED control pin **6f55f331386d8a753db4fa2b522ffb74f59f6dd9**, runtime unchanged from incomplete f9ebbdff. This is actual owned Python with a synthetic file-backed adapter and private canonical store. It does not identify the hosted Mac cause.

The control in `works/tests/integration/test_worker_shutdown.py::test_closed_worker_final_checkpoint_is_not_blocked_by_stop_wait` uses two real processes. The original synthetic native owner ends; the worker's real context closes and publishes its retained record. Its real WorkerSession.finish then attempts the required ordinary synchronize. The only difference is whether original-owner stop is already waiting for that child while holding the target lock.

Run from works/: `uv run pytest tests/integration/test_worker_shutdown.py::test_closed_worker_final_checkpoint_is_not_blocked_by_stop_wait --no-cov -q`.

Result: **1 PASS / 1 expected RED**. Without concurrent stop, both synthetic canonical events persist. With stop waiting under the target lock, the real synchronize raises `lock_timeout`; the worker emits its existing checkpoint-failure warning, the final canonical event is absent, but stop returns successful worker cleanup. The control records only the static error code, not raw exception content. No Native, provider, owner profile, fabricated history repair or production timing change is involved.

## Actual lock order

- `commands/timer.py` and `commands/watcher.py` invoke `WorkerSession.finish` after `run_foreground`/worker context unwinds. The watcher also stops its observer first. WorkerSession.finish preserves original owner/receipt guards and calls ordinary synchronize on positively ended original owner.
- `history._Synchronization.publish` acquires the target mutation lock after the history lease, before publishing the checkpoint.
- `processes.stop_workers` holds target mutation lock through process wait. `worker_gc.collect` does the same. Thus closed-worker final publication can wait for the parent lock while the parent waits for child exit.
- `session.register` also owns the target lock when it calls stop_workers with `_locked=True` to retire the captured predecessor. `triggers.remove` owns that lock around its `_locked` stops and definition deletion. Claude `channel_binding.starting` holds an outer target lock while preserving current endpoint state and calling register with `_locked=True`.
- The existing background Popen reaper waits before acquiring a short target lock. Its order is already suitable; it must still compare the exact captured record/proof before removal.

## Minimum design comparison, not implementation authorization

Simply moving finish inside the worker context is not established sufficient: it changes lease/checkpoint ordering and can still leave a running worker doing target-locked publication when stop waits under that lock. Explicit SIGTERM deliberately suppresses worker finalization through the existing _WorkerTerminated guard. A reorder must not silently use that suppression to discard the owner-death checkpoint. A fixture wait, timeout increase, lease-only exit inference, or clearing the record early does not meet the contract.

The source-supported candidate is **capture / wait / revalidate** with existing locks and one original deadline:

1. Under the target lock capture the exact descriptor/private owner generation, selected UUID/public record/full proof, PID/birth/boot/argv and any authorized signal. Never adopt a new current owner.
2. Release the target lock before waiting for the captured process. Keep the original remaining budget and closed-worker no-extra-signal rule.
3. Reacquire within that same budget; recheck captured owner and exact record/proof before removal. Only the expected running-to-closed transition can be treated as completion progress; replacement/unknown proof, successor generation or configuration changes refuse without deleting or publishing through them.
4. Outer locked callers must move the wait outside their own lock too. Revalidate and rebuild any pending registration/endpoint/config commit from latest state, preserving unrelated saved definitions and original generation. Changing only stop's inner context cannot release its caller's lock. GC needs equivalent per-record phasing. No generic transaction framework, registry or new observer is proposed.

This touches caller boundaries in addition to the current three runtime files, so the manager has paused further product expansion pending bounded technical disposition. Both normal completion and changed owner/record/definition, concurrent hook/MCP publication, original deadline expiry, and `_locked` retirement need meaningful owning controls before any Native qualification.

## Other current limits

The completed local checks on incomplete f9 are 222 affected lifecycle checks/Ruff eight Python paths, fresh docs-inclusive offline distribution29/29. Full f9 portable run stopped after403 passes on an obsolete foreground-timer self-removal expectation. Its timer/watcher expectation corrections now pass both full owning modules:36 passes; those test changes are included in known-RED 6f55. Earlier partial9894 had7333 portable passes but did not cover the complete lifetime invariant. None is a final release gate.

AG/Claude MCP are separate. Existing hosted AG JSON has only incomplete phase/watchdog, not frame/stack. The standard local Docker provisioning attempt stopped before any client launch because the approved provisioner has no single-client AG choice (it requires the existing all-client route). No new selector/wrapper/global install or Native was used. Local Mac prepared manifest and required /usr/local/bin/tmux are absent; Darwin outer runner does not forward PYTEST_ADDOPTS, so no unchanged filtered single-case route through it was available. No hosted cause is inferred from these local prerequisites.

## Phased correction, component checks still in progress

Source **3c299d541f88c0f0b7c635a0031f6b033450343b** atop known-RED6f55. The original real checkpoint control is now GREEN through all five routes, with/without concurrent completion: stop, GC, register retirement, saved-definition removal, and Claude hook startup. Ten controls pass. Claude metadata/process selection and the synthetic GC worker-name recognizer are controlled fixtures; they are not actual Native-client evidence. Actual owner/worker processes, private history publication and target locks are exercised.

The existing stop preparation is factored into a bounded internal capture/signal phase returning its completion callable. Outer callers create it under their own lock, release that lock, complete the wait/revalidation, then reacquire and verify original generation/definition before rebuilding the latest commit. Standalone stop invokes the same two phases. GC phases each captured record with the same original deadline. The exact-record comparison also serves the existing parent reaper. There is no registry, generic transaction framework or additional observer. WorkerSession.finish and its checkpoint policy are unchanged.

Claude's existing same-owner endpoint-preservation rule is adapter-owned and now runs inside register's actual initial lock through an internal preparation callback, instead of holding a separate outer lock across retirement. No Core Claude branch or auto-trust behavior is added. Registration keeps the original atomic path when no worker retirement is needed.

The affected worker/GC/saved-definition/checkpoint/local-state/handoff/Claude-end/ingress cohort passes288 tests; Ruff seven Python paths passes. Additional changed-record/generation/definition/deadline controls, full coherent portable/branch coverage, fresh packages/privacy and actual Native qualification remain pending. No Native or whole CI was run for this step. Prior partial source results are historical, not current qualification.

## Final-lock scope races

R1 identified a legal new-UUID window after a captured worker exits. Source **0b22fb707515f769b3c4f7117c021aa4f286fb2c** atop3c adds final-lock refusal of a newly matching predecessor worker before registration admission, and of any newly matching saved-definition association before removal. Standalone stop also rechecks its original selection scope after completion. New workers are never automatically signalled/adopted/retried through that gap.

Actual owned-worker controls publish a new same-generation worker under a new UUID during stop's wait or between inner completion and the register/remove caller's final lock. All three refuse, preserve the new execution and original registration/definition, and never signal the new worker. Further actual-child controls preserve changed full record/private generation, selected definition and successor registration; unrelated saved configuration survives. A fake monotonic control proves capture/wait/reacquire share the original deadline. Registration rebuilds latest unrelated configuration but rejects a successor or an incoming process that ended during the wait. GC preserves a record/definition changed during its unlocked wait; saved removal likewise preserves changed owner/selected definition or exhausted budget and keeps unrelated definitions.

Current race/worker/GC/definition cohort182P and broader Claude-hook/channel, handoff/local-state/launch/saved-command/worker-session and timer/watcher lifecycle cohort295P. Ruff lint+format12 affected Python paths pass. Current full portable/branch gate and fresh offline artifacts are running on frozen0b22; no Native/whole CI has been executed. These source checks do not establish the former Mac cause or qualify the separate AG/Claude failures.
