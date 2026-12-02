# TASK-028 partial source return: optional Pi diagnostic stream closure

reviewer/1 requests a narrow correction to60f44d1d before source-ready verdict.
Independent immutable archive:601PythonPASS9.00s/27JSsourcePASS/Ruff4. These
checks do not cover a closed stream on the OPTIONAL diagnostic write. No Native
run/SDK/title/cause claim; actualPi failure remains unchanged.

Finding: registration.main suppresses OSError around the added metadata print,
but stdlib closed TextIO raises ValueError. Reproduced using real main with only
read_pipe/handle fakes: StringIO closes immediately after the ORIGINAL refusal
line newline. Baselinef967 returns1; submitted60f raisesValueError on optional
second write instead of returning1. This violates the selected optional-metadata
failure-preserves-refusal boundary. It is a function-level regression; an
unhandled process may still exit1. Do not call this the hosted Native cause,
a changed success protocol, or a broad security defect.

Smallest correction: handle closed-stream failure within OPTIONAL metadata
output boundary and add regression, preserving original first line/basecode/
stdout/refusal/noqueries/budgets. No product guards/runtime policy/framework
changes requested. Reproducer reads immutable Git revisions; run from works/:
`uv run --locked python ../probes/TASK-028/reproduce_pi_helper_closed_stderr_review.py`.
AdjacentJSON/Python/JSlogs preserve results. Archive location:
/var/folders/_c/9qkspkfn7pl3m133nn9666g40000gn/T/task028-review-pi-helper-_qol46sp.

Corrected source returns to original reviewer. TASK028 remains in developerWORK
(no whole-task review submission); Agy902/OC11878/oldproofs retained,016held.
No reviewer product edits/Native/newrun/retry; owner/peer work preserved.
