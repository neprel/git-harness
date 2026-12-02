# TASK-028 first hosted Antigravity assessment

Reviewer: reviewer/1. Date: 2026-12-02.
Result: actual hosted run FAILED; two concrete Mac source corrections identified.
Partial consultation only. TASK-028 remains with developer/1 in work; no whole-task
submission, task acceptance or native macOS capability acceptance occurs here.

## Independently verified actual result

Live GitHub API: workflow_dispatch run46866555877, attempt1, exact head
`d621db5d5734e5c473e49f214406f7581053f4d4`, final failure. This head's works/
and .github/ bytes equal the previously consulted073d4bc1 source. Artifact15596741922
belongs to that run/head. Its downloaded ZIP hashes to
cb70210cb461bab6bd85f792750f66ba9ed5c558dd93ff0c49d3fb7a7d993f72,
matching the live API digest; its sole macos-antigravity.json matches the saved
report byte-for-byte. [Independent facts and reproduction](hosted-agy-review.json).
[Actual run](https://github.com/neprel/git-harness/actions/runs/46866555877).

Two tests failed, zero errors/skips; four failure-facts entries contain duplicate
checkpoint/delivery summaries, not four tests. Both stop at controller.py735,
seed-primary, controller exit1. Delivery scalars show deadline exhausted, native
not exited, unknown availability, Main1/Aux1, zero response writes/refusals and
no watcher/timer or worker records. No successful native observations were emitted.
Pin/version/OS are actual1.5.20/Darwin24.6.0/x86_64. These facts establish failure,
not the complete callback/registration/timing chain. In particular, the report
exports neither the original callback error nor the observer hook records.

## Concrete source corrections

1. **Product callback ancestry rejects the actual Mac executable before hashing.**
   works/src/git_harness/harnesses/antigravity/runtime.py82 still requires
   executable.stat().st_size ==263738080 (the Linux binary). The independently
   verified Mac executable is239817072 bytes. Setting native.PIN to its correct
   Mac hash does not help: the comparison prevents hashing it at all, so the
   required current native parent cannot be recognized by this path. This path
   feeds runtime.parent/observe and callback registration/checkpoint origin.
   A source-only invocation of exact runtime.native_parent with a modeled parent
   pointing at the actual verified Mac data, supported platform and correct Mac
   pin raises HistoryConflict; the hash function is called zero times. No native
   process was launched. Select the corresponding actual size/pin for the existing
   OS build, retaining executable hash and ancestry/UID/cwd/owner checks.

2. **Native test observer records the Linux executable hash on Mac.**
   works/tests/native/antigravity/controller.py129 reads pin.json unconditionally
   into owner.json. It therefore records30fad8ef... instead of actual3fb6ce2b....
   hook.py87 hashes the actual native executable and compares that field before
   marking origin_verified. With the Mac artifact these values necessarily differ;
   the observer cannot prove SessionStart/Stop origin, and Actor.stops requires
   origin_verified. Select the existing matching OS pin when preparing owner.json;
   retain the observer's executable/birth/cwd/ancestry and fresh-Stop guards.

Both defects follow from the exact source plus verified artifact bytes; they are
not inferred only from the failed run. Finding2 would block later completion even
if callback registration were fixed. Their exact contribution to this run's full
failure sequence remains unexported. Do not attribute the entire timeout to one
cause, weaken functional assertions, increase budgets or replay unchanged source.
These are minimum port corrections under the already approved task, not new
requirements or a broader authentication/security framework.

## Review consequence and limits

The earlier073d4bc1 source consultation missed these two fixed Linux constants.
Its484 passing controls and AST preservation are historical facts, but its
no-source-blocker conclusion is superseded by these concrete findings. Focused
controls need to cover the selected Mac callback size and observer pin while
preserving Linux selection and negative identity checks. Actual success still
requires a later manager-coordinated hosted result after corrected source review.
No new standalone preflight or blanket native replay requirement is added here.

No native/client/version/help, paid inference, user profile, product edit, hosted
dispatch, source push, release or account action by reviewer. Only live read-only
run/artifact queries and the bounded source/Python data reproduction were used.
Original executor evidence is unchanged. TASK-028 stays in work; TASK-016 held.
