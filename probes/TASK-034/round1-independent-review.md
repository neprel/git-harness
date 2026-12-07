# TASK-034 round1 independent review

Reviewer/1,2026-12-07. **Returned for correction**, source `3a02ec0e`,
submission `90899fa8`. Two concrete findings remain; no owner approval needed.

1. `works/tests/unit/test_native_incomplete_report.py:102` introduces
   `child.communicate(timeout=10)` after the controlled child publishes readiness
   and receives the test's planned termination. This is a new ordinary functional
   test deadline, contrary to current FEATURE-011 R6 and task scope. Await semantic
   process completion without the cap; preserve nonzero interruption, complete
   incomplete-JSON/no-success assertions and unexpected-failure cleanup. Developer
   confirmed that the cap is unnecessary.
2. `works/tests/native/test_opencode.py` forwards progress only for scenario
   `cases`, instrumenting the second test's cases_controller. The acceptance
   manifest selects `test_root_family` first; the historical477886 stall was in
   that first case/family_controller. That wait would retain only the coarse
   opencode/pytest seed, without the requested observed-case inner phase. Manager
   explicitly corrected its earlier cases-only scope assumption: replace the
   unobserved cases-controller instrumentation/launch enums with minimal family
   progress; restore original cases-controller/prefix assertions. No all-case
   framework or native replay is requested. This is a documented manager scope
   clarification, not an invented reviewer requirement.

Independent verification already completed: **305 focused tests passed in16.60s**
from works/ using locked uv/no-cov, selecting readiness, incomplete-report,
Darwin fixture, failure capture/Core stderr, OpenCode readiness, Antigravity
protocol and Claude channel files. Passing tests do not waive the R6 violation
or wrong observed case. Developer full log ends4873passed/18deselected/136.78s;
its earlier4867P6F record is preserved. No coverage/full-suite rerun claim.

Read the full11-file diff, test paths, actual selection/first-check code and
failure/report route. Initial readiness source retains exact original descriptor
and selected runtime before/after read-only checks, coherent JSON/status/exit
validation, no message retry and bounded private/closed last-result records.
No additional blocking defect established in those portions; coherent corrected
submission still needs final independent verification of functional AST/oracles,
recoverable incomplete/final-overwrite path and Linux ordinary controls.

A private Linux container was prepared but **never started or used** once scope
correction required return. Container1ce9f561… was removed and absence verified;
no Linux test/native client executed in this round. Exact3a archived source in
/tmp/task034-review-3a02ec0e preserves the reviewed snapshot. No reviewer product
edit, CI dispatch/push/cancel or paid inference. Owner/peer changes are preserved.

Task returns atomically to original developer/1, preserving history and original
reviewer/1. Historical CI causes and actual first-check exit remain unknown;
TASK-033 remains0/3, with no repeat before corrected independent acceptance.
