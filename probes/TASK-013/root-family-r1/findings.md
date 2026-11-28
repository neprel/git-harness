# Root-family R1 correction

Product `edd5338b0181d7c6e73706c1dc83f5d116a83876` corrects reviewer finding
`a62a9bb` under the existing unknown/no-retry requirement and owner choiceA.
The owning plugin retains each unresolved SID that was actually viewed during
an activation. Returning to its known root does not clear that uncertainty.
Actual metadata must establish every retained SID belongs to the same root
before the old activation can answer CURRENT again. If a retained view proves
unrelated, the old activation retires and normal cleanup/new activation occurs.
Verified descendants keep the same root identity and triggers; background
unviewed sessions do not enter this record. No Core/wire/receipt fields changed.

`eligibility.ts` is the original actual-product/synthetic SDK/helper fixture
extended for R1. External witness pre-admission sample is CURRENT, then
A→unresolvedX→childA leaves post-admission sample UNKNOWN. Both external witness
and owned helper cleanup refuse restoration without ancestry proof. Filling
actual same-family metadata restores the original receipt; two pending views
require both to resolve. A hidden intervening unrelated view resolves to B,
retires old A and creates fresh A even though the visible route has returned A.
Original initial-child/background/verified-family/unrelated/reentry checks remain.

The fixture passes on corrected source and fails exact originald750b83 at the
post-return UNKNOWN assertion (actualCURRENT), in original-failure.log. Ordinary
Bun1.4.4/macOSARM. The unchanged root-family/cleanup-capture.ts also passes,
preserving endpoint loss, stale cleanup and frozen environment behavior.

214 focused Python API/witness/activation/registration/launch tests pass;
Ruff/format pass for all source/tests/scripts. Command from works/:
`uv run --locked pytest tests/unit/test_opencode_api.py
tests/unit/test_opencode_witness.py tests/unit/test_activation.py
tests/unit/test_opencode_registration.py tests/unit/test_opencode_launch.py
--no-cov -q`. An initial selection named nonexistent test_opencode_send.py;
no tests executed in that command; corrected selection above passed.

Reproduce from works/: `bun ../probes/TASK-013/root-family-r1/eligibility.ts`
and `bun ../probes/TASK-013/root-family/cleanup-capture.ts`. Export original TS
with git show d750b83:works/src/git_harness/harnesses/opencode/registration.ts
to an unused temporary path and pass that path as the first fixture argument
to reproduce its failed control. Logs are retained here.

No new native/full/build campaign; prior1473/native/packaging evidence retains
its d750b83 qualifier and failed first-run record. Independent review required;
TASK-013 remains work/incomplete. Separate approved launch-field/selection source
checkpoint4b5a1ef precedes this fix;50 focused tests verified that checkpoint,
public LAUNCH remains disabled pending wiring/native verification. Root
AGENTS.md/LICENSE and other agents' changes preserved. Native slot clear.
