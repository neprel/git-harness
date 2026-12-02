# Hosted7032 current outcome

Exact7032b7d23f62ada42ec18671d57a0e6068b4908f, CI46806101388 and PRRelease46806101360.
PR checkout044bb6db93482279c92a6b1fc1425c3f29ee0a23 has identical full tree.
Main CI macOS Python3.13 portable job143204390988 fails at unit test
`test_timeout_or_excess_output_is_uncertain_and_child_is_reaped`, excess-output
parameter, tests/unit/test_antigravity_native.py:185. Result reports startedFalse,
completeFalse/error native client could not start. The child-count assertion is
not reached; actual underlying exception is not exported, so do not claim proven
prelaunch deadline expiry or a product defect.

3450 tests:3449PASS/1FAIL/18Native deselected/52warnings/201.81s in this job.
Private raw job log102915bytes SHA256
8ecd458755d78b159a8de47e1ab78bb46215604f5f9a79fceea7a52a00588e61.
Only source sites/scalars exported; raw log remains private /tmp.

Source test requests a total0.2s invoke budget but requires an actual child before
checking timeout/excess-output cleanup. invoke validates owner/configuration and
budget before _run, and _run checks remaining budget before Popen. A valid
prelaunch expiry can therefore invalidate the test's setup assumption. Reported
error can also classify OSError/ValueError; exact hosted cause remains qualified.
Adjacent real bounded stand-in test already uses2s. Candidate smallest portable
fixture correction: use that established2s test budget for these real-child
negative checks, keeping5s sleeping child,70000-byte output, assertions and
production total-budget/uncertainty/reaping behavior unchanged. No runtime default,
quota, Native test guard or retry is changed. Source/controls/original review
before a new hosted gate; no automatic rerun.

Native gate and remaining jobs still running at this record boundary. Do not
cancel them. No manual Release/push/dispatch/local Native/tag/publication.
TASK018 remains open/016 waits; preserve oldfailures and rootLICENSE.

## Final7032 native PASS / portable failure

Native artifact15569571981 ZIP SHA256
6a01d4b6034e602cc2df2fabf605bfc5b4d10eea04bf70971ae3a081696a435a
verified against GitHub digest:ALL11PASS/0failure-error-skip across six containers,
including the single shared cycle. Agy7actualNative/canonical events/equal event-
losses after normal exit/3displayed replies not persisted. No raw histories.

CI finalFAIL only macOS3.13 portable; all other5portable/4foundation/workflowlint
PASS. PRReleaseSUCCESS/sixportable/4foundation/identity PASS, approved Native/
build/publish skips. All12portable artifacts verified:3450tests each,0error-skip,
branches>=85; exactly onefailure inCI macOS3.13. No manualRelease/distributions.
All Native source positives are preserved; no localNative replay is needed for
the portable-only test correction. Old failures remain failed/qualified.

Test-only correction uses2s matching the adjacent real-child fixture, retaining
5s sleeper/70000 output/one child/reaping assertions. Scoped os.read observation
counts only bytes on the spawned stand-in's stdout/stderr descriptors. The excess-
output branch must actually consume >native.LIMIT; the sleeping branch consumes0.
This prevents a mere timeout from masquerading as output-limit coverage. No raw
bytes are retained or exported.51 focused tests PASS8.58s/Ruff; fullcurrent runs.
Production source/defaults/ownership/uncertainty/reaping/Native fixtures remain
byte-unchanged. Exact hosted underlying exception remains unknown. Original
source/controls assessment before next genuineCI; no retry/push/manual now.
