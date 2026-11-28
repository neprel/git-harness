# TASK-013 final independent review

Reviewer: reviewer/1. Submitted exact8e5f8e0; product runtime631e098,
promoted native tests815a4d6 plus test-only correctioncf5b591.
Result: ACCEPT the submitted Linux OpenCode2.0.23 adapter task. Native platform
evidence is Linux ARM64. Move TASK-013 to tasks/done/developer/. This acceptance
is independent of executor checkboxes and preserves all earlier findings/failures.

## Verification

Fresh exact Git archive; product checks executed from snapshot works/ using
uv --locked CPython3.13.0. Full default portable suite:1679PASS,5 deliberate native
deselections,8 SQLite resource warnings, no failed/skipped required tests. Combined
coverage90.53%; actual branch coverage2635/3092=85.22%. Ruff check and format148files
pass; workflow lint completed without diagnostics; wheel/sdist builds and29
clean-install/distribution checks pass. Independently built wheel833a6016 matches
submitted wheel byte-for-byte; all62 Python/TS runtime files match exact Git source
and previously native-tested runtime bytes. Submission dependencies001/004/009/010/
023 are all in done. Exact logs and totals retained here.

All runtime source is unchanged from631e098; subsequent source changes are the
independently inspected reusable native test assembly, documented platform scope
and preserved evidence. New native test selection defaults release acceptance to
strict routes, with a separate explicit adapter case selection. Other clients and
incoming routes remain incomplete. No concrete harness parsing/startup branch was
added to common services outside approved shared contracts.

## Criteria and independent evidence

| TASK-013 criterion | Verified basis |
| --- | --- |
| Resumed native session and actual target | public-wiring-review/review.md, launch-runtime-review/review.md, launch-cases-review/review.md and launch-review/review.md; exact files/cwd/default/custom/nested selection, fresh Core child association and same-SID context continuation. |
| Queue/no implicit probe-send startup | send-review/review.md; independent actual installed replay, exact multiline/Unicode/envelope, idle/busy admission, one real queue request and changed-proof uncertainty with no retry. |
| Official history transfer/resume | codec/native, live-read-review, history-context-review/native-component-round2.md, public-write-review/native-assessment.md, missing-history-review/restore-assessment.md and backend-startup-review/native-assessment.md; exact origin/cursor/prefix, projection/loss, interrupted candidate recovery once, owned absence restore and cold same-SID Core continuation. |
| Cleanup and nested discovery documented | public-wiring/launch/send independent reviews and current configuration.md. Native TUI may not await quit cleanup; explicit stop/reconcile is the specified documented fallback, not a hidden success claim. |
| Root/child registration and unrelated retirement | root-family-review/round2/review.md closes unresolved-ancestry R1; actual root-family evidence, real TS regression and promoted actual root-family test preserve root label/token/triggers and direct messages to root; unrelated root retires. |
| Harness/package boundary | complete typed interface/explicit unsupported results, Linux capabilities/version, owning native modules/resources; config installed-wheel evidence and all62 packaged runtime bytes. Shell discovery without owned native channel stays unsupported. |
| Isolated unit/synthetic checks | full current1679 independent portable pass plus prior component/adversarial regressions, shared architecture/interface checks; no real model/client needed. |
| Pinned reusable native acceptance tests | works/tests/native/test_opencode.py and owned controllers, actual current-package path/pins/hash/mock/audit/cleanup.3 actual815cases PASS, correctedcf5 cold test PASS; qualification below. Native tests collect and strict route gate remains. |

References above are paths under probes/TASK-013. The detailed original reviews
retain exact tested snapshots; final acceptance does not relabel old evidence as
a new whole-task native replay. All returned defects have independent closures:
shared binding/reference precedence; unresolved ancestry; launch intent retirement;
native memory-instance validation; public writer interface expectations; cold WAL
launch and metadata budget; private preview constructor/default/final-read intent.
Later relevant runtime changes have their recorded focused/full regression checks.

## Native evidence qualification and limits

Existing exact Linux ARM64 native reviews establish real plugin/Core registration,
root-family policy, delivery, official history and actual context/new-turn behavior
using fixed local mock providers only. Cold proof631e098 was independently matched
to its frozen capsule/wheel/raw records. The promoted suite at815 had3PASS and an
initial cold FAIL with an unrecoverably abbreviated failed assertion. Correctedcf5
cold pytest actually PASSED1/0failure/0error/0skip in16.32s; stdout/JUnit/runtime
hashes verified. Its outer wrapper then FAILED during artifact-directory export.
Detailed duplicate cold trace/provider/controller files were not exported. This
limitation remains explicit; no overall wrapper success or recovered raw files
are claimed. Prior detailed cold proof plus source-enforced native assertions and
actual promoted pytest result suffice; no repeated native campaign was needed.

This accepts TASK-013's Linux scope, not macOS native support, arbitrary profile
reconstruction, unsupported shell discovery, all native cross-harness routes,
TASK-015/018, hosted CI, release or publication. In-memory cold/lost-origin and
unknown activity remain uncertain; no silent history fallback or unknown-write
retry is accepted. macOS portable tests do not establish native compatibility.
FEATURE-011 R7/R8 does not make an optional Darwin native campaign a prerequisite
for this Linux task; all-route integration depends on this accepted adapter task.

No product edit or native/provider/container invocation during this final review.
Owner AGENTS.md/LICENSE and concurrent TASK-006 work preserved. All reviewer checks
ended/native resource clear. Manager may now perform the approved related current
spec synchronization/archive workflow; acceptance does not perform it implicitly.
