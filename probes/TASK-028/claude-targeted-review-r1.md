# TASK-028 targeted Claude failure projection review R1

RETURNED TO ORIGINAL DEVELOPER — reviewer/1, exactb5ae2dac. Source is NOT
accepted/ready for actual validation. One concrete P2 gap in the approved
projection; prior component/source acceptances remain unchanged.

## R1 — imported failure entrypoint omits the projector

Location works/tests/native/claude/import_controller.py:201 (main cleanup).
Manager-selected1fa18 and submitted implementation describe ordinary AND imported
failed-main projection before existing cleanup, with zero owned prepublication
metadata reads plus explicit unavailable flags and already captured frame classes.
Only controller.main calls scenario.project_failed_metadata. ImportedScenario
inherits the method but runs a SEPARATE import_controller.main; its exception
handler goes directly to finally cleanup, then emits state. It never invokes the
new failure projector. Cached _failure_frame/_failure_native diagnostics are
therefore not transferred on the imported path; native_metadata_pid_known/read
and unavailable fields are absent rather than explicit zero-read observations.
The new inherited startup_pending observations alone do not fill that gap.

Independent immutable ordinary reproduction executes ACTUAL imported main with
ONLY ImportedScenario replaced by an ordinary failure object: run raises a
controlled RuntimeError; result remains1; call order is run→cleanup, with NO
projector and NO failure_observation. Calling the inherited exact projector on
the same failure object separately produces expected cached composer facts and
native_metadata_pid_known=False/read=False with no file read. Reproducer:
review_claude_import_projection.py, adjacent before-result JSON. No Native,
terminal input, process query or user-state access involved.

Correct the actual imported failure entrypoint with the SAME optional projection
before existing cleanup, preserving original error/result/cleanup and zero-read
prepublication behavior. Add meaningful ordinary coverage that executes imported
main (not just the inherited method): failure projects before cleanup, optional
projector failure cannot replace the original failure, and the no-identity read
count remains zero. Return the coherent correction to reviewer/1. This is the
missing approved operation, not a new diagnostic field/framework/request.

## Other verification and limits

Independent immutable274 focused PASS8.93s, existing ordinary pending/frame
counter and three whole-source AST/one-open-fstat-read-close controls PASS.
Those controls verify ordinary main/Channels/runner only and miss the separate
imported main entrypoint. They do not override the reproduction. Full suite was
not independently repeated after this decisive source gap; executor4307 report
is retained as executor evidence, not reviewer full acceptance.

Other inspected source preserves existing pending/owner guard order, ordinary
zero-read cache design, Channels at most one known-file read, no new process/
query/hash/scan/input/budget and closed scalar/privacy rules. This does not
accept any Native metadata/prompt/publication cause or actual compatibility.
ExactlastClaudee4/aa357 remains3FAIL261.42s with independent artifact/stdout;
Codexc085/Agy/OC/Pi actual passes and cycleb6 source acceptance retained.
NOcycleactual untilClaudeaccepted/TASK028WORK/TASK016held. Source consultation
returned to original developer while overall task remains its existing work
lifecycle. Reviewer no product edits/push/dispatch/Native; LICENSE/AGENTS/peer
work/history preserved. Task append UNSTAGED for next peer metadata commit.
