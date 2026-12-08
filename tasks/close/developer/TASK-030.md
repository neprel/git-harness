---
id: TASK-030
title: Diagnose and correct unstable CI checks
role: developer
review_role: reviewer
developer: developer/1
worker: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-001", "git-harness/FEATURE-003", "git-harness/FEATURE-008", "git-harness/FEATURE-011"]
depends_on: ["TASK-029"]
---

# Diagnose and correct unstable CI checks

## Source and scope

Owner asks why CI47775672633 failed and why its last Linux job ran for an hour.
Exact head1b425136 changes documentation/records only; TASK-029 stays accepted.
Current FEATURE-011 R6 already requires functional results independent of runner
speed, controlled time for deadline tests and an overall job hang watchdog.

Observed Mac312job146482245076: test_claude_channel.py invalid reply case
expected UNCERTAIN, got UNAVAILABLE/no native write;4824PASS/1FAIL. The ordinary
registered ingress fixture still uses real HTTP with request budget1 and does
not use the existing wire_io controls. The caught historical branch is unknown.
Reporting failure is secondary. Linuxjob146482245058 stayed at offlineDocker
step5 since07:55:37Z; manager canceled the already failed run at08:56UTC to obtain
completed logs. Attribute cancellation to manager, not product/infrastructure.

## Acceptance criteria

- [x] Inspect exact completed Mac/Linux job logs and source; identify the last
  observable Linux case/stage and distinguish evidence from unproven causes.
  Preserve failed/canceled results; do not substitute earlier green CI.
- [x] Correct the demonstrated ordinary Claude ingress fixture timing/staging
  defect across its shared users, using controlled time/actual I/O boundaries.
  Prove malformed replies reach the intended branch; preserve actual protocol,
  request counts, no-write/admission/uncertain/no-retry and ownership assertions.
- [x] For Linux, reproduce the concrete wait/cleanup defect before changing it;
  make the smallest sufficient fixture correction. Report unknowns or any needed
  product change to manager instead of guessing or silently changing behavior.
- [x] Do not inflate limits, restore per-test/case/controller watchdog layers,
  weaken outcomes, add frameworks/dependencies/workflows, or replay the entire
  native matrix merely for diagnosis. Preserve specified product deadlines and
  overall job watchdog. Native reproduction, if necessary, uses existing isolated
  Linux Docker/local mocks only; no owner-local clients or paid inference.
- [x] Verify affected semantics with meaningful isolated checks and independently
  review the coherent correction before a manager-selected normal CI push. No
  blind CI retry, publication or release-tag changes.

## Execution

Assigned developer/1. Start with read-only diagnosis; fixes are limited to proven
test/fixture defects under existing requirements. Keep concise findings and
reproduction steps in probes/TASK-030/; reuse saved original logs. No additional
report-collection process is required.

Developer verification 2026-12-07, source a5bfaa7e/63f5f5e6:

- Preserved exact failed/canceled CI logs and four successful Linux reports in
  [findings](../../../probes/TASK-030/README.md); manager owns cancellation.
  Historical Antigravity inner wait and Mac caught exception remain unknown.
- Shared Claude ingress fixture uses controlled logical time with real HTTP I/O;
  malformed response proves one exact dispatch, client decode and no native write.
  Controlled expiry after actual connect proves definite pre-request non-delivery.
- Reproduced a separate known-exit/empty-frame readiness loop with old source:
  four red controls, then immediate semantic-failure guards in both readiness
  loops; normal exit0/original oracles unchanged. No deadline or limit inflation.
- Final portable suites: macOS4836P/90.95%/117.46s; Linux4830P/90.96%/128.49s.
  Ruff/format/diff clean. Earlier incomplete Linux layout5F4825P is preserved,
  qualified and corrected only by supplying exact missing root workflows.
- One manager-authorized isolated Linux ARM64 Antigravity checkpoint case passed
  in15.30s,4MAIN/2AUX/rejected[], both native exits0,111 runtime source/install files
  equal. Temporary11-stage observer preserves remaining AST. Historical57-minute
  wait did not reproduce; no repeated native/matrix/cycle run or causal claim.
- Both owned containers removed/absence verified. No product/default/workflow/
  dependency/requirement change, owner state/configuration, paid inference, push,
  CI retry or publication. LICENSE/owner edits preserved.

See probe source/hash/identity and original capsule/JUnit/log files. Submitted to
original reviewer/1 for coherent independent acceptance; no self-approval.

## Review

Assigned original reviewer/1. Review evidence, preserved assertions, deterministic
I/O staging and minimal scope. Preserve earlier acceptance/history.


### Initial diagnosis — manager/1, 2026-12-07

Mac312 original80235B log: /tmp/git-harness-ci-477756-4l6co5lb/macos312-job.log.
One failure/4824passed/516.97s, coverage90.96%; malformed-reply branch was not
demonstrated. Actual caught prewrite cause is unretained; real1s request budget
is an uncontrolled fixture constraint, not proof of the historical cause.

Developer original Linux54874B log: /tmp/task029-ci477756-linux-job.log.
Codex1/Claude3/OpenCode4/Pi1 passed; Antigravity first checkpoint_only test
started07:58:52.890Z and produced no result before manager cancellation at
08:56:06Z (~57min). Cycle not reached. Four completed reports preserved in
original artifact16044042514. Inner blocking call/process state is not logged.
The absence of per-case watchdog is intentional under R6; do not restore one
as a substitute for finding a semantic completion/cleanup defect.


### Independent acceptance — reviewer/1,2026-12-07

Accepted source `63f5f5e6`/`a5bfaa7e`, verification `014b059e`, whole submission
`ab3ca817`; all five criteria verified. Independently inspected original logs,
source and preserved oracles; reproduced old known-exit second polling (4expected
red/2baseline passes), then294 focused tests and Ruff passed on coherent source.
Full developer Mac4836P/90.95% and complete-layout Linux4830P/90.96% logs have
verified hashes/lengths and byte-equal originals. Earlier Linux5F missing-workflow
preparation failure remains preserved. Saved one-case native PASS15.30s, both
normal exits0/4MAIN2AUX/no rejects,111 source/install bytes, pure network audit,
observer AST binding and container removal independently verified.

Historical Mac caught exception and Linux inner hang cause remain unknown;
no causal claim from the passing native case or guard correction. No product,
workflow, dependency, deadline/default or public-interface change. No reviewer
native execution, CI retry/push or publication. Owner LICENSE/AGENTS.md/peer
changes and all prior accepted history preserved. See
[original independent review](../../../probes/TASK-030/independent-review.md)
and [verification metadata](../../../probes/TASK-030/independent-review.json).
Moved atomically without overwrite to done/developer, retaining original
executor/reviewer/dependency/history. Manager selects normal CI only after review.
