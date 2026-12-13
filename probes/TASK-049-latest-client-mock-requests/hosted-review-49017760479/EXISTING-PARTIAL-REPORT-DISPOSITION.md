# Existing partial-report reuse: independent bounded disposition

Reviewer/1, source38064/manifestd165, requested by manager. Supports a small extension of existing incomplete-report projections, subject to manager authorization of exact changed files and subsequent source review. No source edit, test, CI run, instrumentation or Native action by reviewer.

## Existing mechanism and demonstrated gap

scripts/run_native.py write_incomplete_report already writes one small closed JSON projection via sibling temporary file plus replace; failures are suppressed, no timer/process/collector is created. It explicitly labels result incomplete and has finite case/phase allowlists. Linux OpenCode/Antigravity acceptance already receives this output path. Existing family controller writes fine stages. Four OpenCode acceptance cases execute sequentially; later cases do not supersede family checkpoint, as proved by developer's successful full4 reproduction and simultaneous later-send live stack. Shared cycle has no equivalent exported progress path and Darwin stdout is deferred until outer capture completes. Current final reports are written only after pytest returns.

## Supported minimal bounds

Reuse the SAME --report destination and existing --native-progress-report plumbing; existing workflow already uploads that destination. Do not create another public artifact, log, observer, process, callback, signal handler, side channel, CLI command or timeout. Enable only the named OpenCode acceptance cases and shared cycle in the existing runner's progress selection, including Darwin cycle. Forward its path into the existing cycle controller using the existing invocation, not a new launcher.

Write synchronously at already-existing control-flow boundaries. At least supersede the previous OpenCode marker on entry to EACH actual case, then distinguish awaiting/returned controller and completion of existing fixture cleanup where directly observable. Family fine-grained controller stages can remain. Cycle may project the existing phase index/harness and existing row stages starting/registered/checkpointed/closed, plus narrowly named existing outer controller/cleanup boundaries where needed. Keep finite literal case/stage allowlists and strict primitive types. No native SID, owner PID/birth, filesystem/config paths, user/provider content, exception message, arbitrary report dict or trace projection. No copied full controller row. The existing closed family exit/forced flags may remain; adding general dump fields is unnecessary.

Maintain a single sequential writer at each boundary. No background sampling or post-exit writer; the final ordinary report must replace the incomplete file after successful pytest/report generation. Existing failure/report behavior and cancellation handling remain unchanged. Missing optional progress destination is a no-op; a projection write error remains nonfatal. Preserve original Native assertions, audit, cleanup ownership, failure verdicts and resource limits.

A marker means LAST OBSERVED BOUNDARY, never current blocked instruction or root cause. A before-call marker may remain while that call or a later unmarked cleanup runs; a completed stage is not the whole testcase or job verdict. Do not promise exact process/stack diagnosis from these few fields. Platform cancellation can retain the last complete projection or no file.

## Reviewable checks and authorization boundary

Meaningful existing test_native_incomplete_report.py controls should cover accepted finite new cases/stages, rejection of unknown/type-invalid/private data, absent path/no-op and preservation of incomplete label. Existing focused controller/runner tests can verify path forwarding and successive-case replacement; final report overwrite must stay coherent. No new framework/test tool or Native repeat is required merely to unit-check this projection. Any actual hosted qualification is separately manager controlled.

Manager must enumerate the exact source/test paths before worker implementation; probable touch points are existing runner/projection helper, OpenCode fixture boundary, cycle fixture/controller path and current unit homes. This is a bounded diagnostic visibility proposal, not a liveness fix or permission to add all plausible checkpoints. Existing three-file TITLE/Gemini compatibility correction remains a separate behavior change with its independently preserved guards. Both must be described honestly in final source/evidence.

Actual Codex six Boolean observations on BOTH OS remain independently confirmed in partial-native-verification.json. Root cause of hosted cancellations remains unproved. No timeout increase, new dependency, workflow or owner-state action is supported.
