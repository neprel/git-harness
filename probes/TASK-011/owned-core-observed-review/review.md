# Observed remaining-full preflight

Reviewer: reviewer/1. Submission652dd34 requires fixture correction R1 before
native execution. No product defect or historical startup cause is attributed.

R1: constructor still replaces original helper outcome when the liveness helper
returns False/None instead of raising NoSuchProcess. After checking ppid it uses
assert process_alive(helper) is True. Exact AST constructor fake with valid
parent/intent, process_alive False or None, and original Core5 at simulated25s
fails immediately at0.5s with an empty AssertionError, before Core exit/caught
exception. In the complete fixture this can enter forced cleanup before the
intended original refusal capture, defeating the approved truthful-helper-exit
objective. Existing added smoke covers only psutil.NoSuchProcess, missing these
ordinary non-positive liveness outcomes.

Keep positive birth/parent/liveness checks mandatory before accepting self.proof
or any native view. Treat non-positive helper observation as unverified diagnostic
state while observing the original Core/helper result within approved27/95;
do not publish it as authority or weaken native bootstrap guards. Cover False
and None as well as NoSuchProcess; then freeze the exact corrected capsule.
This is fixture-only correction, no new scenario or timeout/product change.

Original liveness-repro.json records exact652dd34 results. Reproduce from works/:
uv run --locked python ../probes/TASK-011/owned-core-observed-review/repro-liveness.py.
Only AST/Python fakes run, with no actual subprocess, Core, Docker or native
client. Original captured failure/evidence remain unchanged. Remaining whole
source/bootstrap/mock checks continue independently; no native clearance yet.
