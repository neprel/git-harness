# TASK-036 independent acceptance

Reviewer/1, 2026-12-07. Accepted source c1d7793fe2ed3b41233f0832b217d45c528d7183,
submission f6173ad0 and preserved baseline f95067b0. All four task criteria verified.

Independently replayed the submitted ordinary Python/FIFO payload against exact
frozen d308de764928a284c7435d96303e5241ff0cbcbe and exact candidate c1d7793f.
Eight controls passed. [Original reviewer results/logs](reviewer-controls/) are
retained. Each run uses the extracted real nested shell step, one ordinary case,
existing image, and semantic readiness/release; no native client or expiry.

| Control | Baseline | Candidate |
| --- | --- | --- |
| Normal success | outer0, final exit0/count1 | same; replaces initial incomplete |
| Normal failure | outer1, final exit7/failure1 | same |
| Outer-only TERM after ready | in-container incomplete exists, host absent at snapshot, copied later | host incomplete visible at snapshot before cleanup |
| Missing report with payload0 | outer1, report absent | same |

All eight results match executor originals after excluding workflow-ref labels.
All containers were removed by the workflow path before emergency finally, with
no task036-ordinary-* containers remaining. Interruption cleanup deliberately
occurs after the upload snapshot; outer exit is -15 and nested finish exit is1.
The incomplete snapshot has no success exit or test counts. This establishes
report visibility once written under this controlled local signal/order model.
It does not establish historical stub creation, GitHub signaling or native cause.

Actual image independently verified sha256:e969475ffb5e6d3f569f151df3be446a00e02873f714d9777d6b95260900735f,
ARM64, host Darwin/Bash3.2. The probe explicitly overrides entrypoint to ordinary
Python. No native executable or inference was run. An initial Docker Go-template
inspection referenced an absent Entrypoint field; a complete JSON inspection then
verified image identity/architecture successfully. This was an inspection error,
not a failed route control.

Independent source reversal removes only mkdir-before-create, the reports bind,
the existing per-case report destination and existence-check replacement for cp.
It recovers the exact d308 shell step and entire workflow JSON. Thus all original
network/resource/capability isolation, case matrix, native exit propagation,
cleanup/absence checks, artifact configuration and job budgets are preserved.
No runtime/public interface/dependency/native pin change. Manager authorization
preceded workflow edits, as recorded in task and native messaging. Docker receives
only the existing reports directory, as approved.

Additional independent verification from works/:

- uv run --locked pytest tests/unit/test_ci_release.py
  tests/unit/test_release_ci_result.py tests/unit/test_native_isolation.py
  tests/unit/test_native_incomplete_report.py -q --no-cov:
  221 passed in4.31s; [raw output](reviewer-focused.log).
- uv run --locked ruff check ../probes/TASK-036/reproduce.py and format --check:
  pass. Extracted candidate bash -n: pass. Source git diff --check: pass.
- Executor baseline/candidate JSON, source proofs, original180-test log and
  actionlint-unavailable qualification inspected. No full-suite/coverage claim.
- Source/worktree matches exact submitted workflow and probe. Dependency TASK-034
  is accepted. Owner LICENSE fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341 preserved.

Replay from works/: invoke uv run --locked python ../probes/TASK-036/reproduce.py
for each of success, failure, outer-term and missing-report, with --workflow-ref
set to either full frozen SHA above and a fresh --output path. Add --expect-visible
for candidate. Original eight command outputs and their step hashes are retained.

No reviewer product/workflow edit, CI dispatch/push or native client execution.
TASK-033 remains incomplete. The earlier two successful runs and failed third
Mac/native plus manager-canceled Linux evidence remain unchanged. This fixes the
demonstrated report-route gap; it is not a historical hang/Mac-stop fix or a new
successful CI/stability claim. Hosted recovery remains to be observed in actual CI.
