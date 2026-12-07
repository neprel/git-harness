---
id: TASK-034
title: Verify native readiness and preserve interrupted progress
role: developer
review_role: reviewer
developer: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-002", "git-harness/FEATURE-003", "git-harness/FEATURE-008", "git-harness/FEATURE-011"]
depends_on: ["TASK-032"]
---

# Native readiness and useful failure progress

## Source

Owner requests repeated full green CI. Firstcandidate47800092025/exact06d failed
MacnativeClaudeChannels beforetimer/message/model requests: channel_controller866
first core(check,--json) expected0; core457 observed nonzero. Its exact exit,
JSON and error code are already in the private cli record but omitted from the
closed public report. OtherMacnative11cases and all6portable jobs passed.

selected() verifies registration/owner identity, not live probe readiness. The
approved snapshot contract does not make init/selection a continuing availability
guarantee. Native metadata identity/idle matches; types_ok=false is NOT proof of
invalid metadata because missing procStart is allowed on Darwin under existing
guards. Do not invent a historical cause from that diagnostic.

## Acceptance criteria

- [x] Examine the first-check assumption against the existing init/check
  contract. Demonstrate a legitimate controlled initial observation followed
  by readiness before changing behavior; historical exit/cause stays unknown.
- [x] If justified, await verified idle readiness using existing read-only
  checks, preserving exact original target/agent/harness/SID/owner evidence.
  Validate result/status/JSON combinations, fail unexpected errors or identity
  changes, keep existing native-exit detection. No delay/deadline inflation,
  fabricated availability, message retry or adoption of a new owner.
- [x] Project the bounded actual last CLI exit and relevant check/error enums
  from the existing private record into existing failure facts. No raw stdout,
  stderr, transcript, environment or new collection framework. Keep repeated
  readiness observations bounded rather than accumulating every poll forever.
- [ ] Verify meaningful initial/delayed-ready, malformed/error/changed-identity
  paths with existing isolated helpers and original independent review. No
  owner-local native clients, paid inference, speculative runtime/workflow or
  dependency changes, native matrix replay or new CI before manager selection.
- [ ] Before another hosted run, retain a bounded content-free last observed
  case/phase for the repeatedly stalled Antigravity checkpoint and OpenCode
  cases in the existing --report file. Mark partial data explicitly incomplete;
  normal final report and all success criteria remain unchanged. Verify that
  interruption leaves recoverable non-success progress. No new artifact,
  workflow, PID monitor, timer or generic collection framework. Coordinate
  the concrete minimal report route before implementation.
- [x] Preserve failedcandidate and Linux cancellation separately. If a readiness
  change is not justified, retain only the useful observation and report the
  concrete next step; do not force a green result.

## Execution

Assigned developer/1. Reuse reviewer cache
/tmp/task032-review-ci-47800092025/ and failedMaclog; no competing fetch.
TASK033 remains0/3, no repeat dispatch while this failure is investigated.

## Review

Assigned reviewer/1; review evidence and qualified causal limits independently.


### Coordinated diagnostic scope — manager/1

Latest Linux candidate47800092025 again completed four adapters then waited in
firstAntigravity for~22m49 until manager cancellation, without inner facts.
Current run_native.py writes --report only after pytest returns; the existing
CI finish trap already copies that same path. Therefore the minimal useful
observation must reach that existing file before a blocking stage, explicitly
incomplete, and be replaced by the normal final report on completion. No success
may be inferred from a last observed phase or from a partial report.


### Approved minimal report route

Executor/reviewer inspected the existing flow before implementation. Reuse one
small fixed-schema incomplete writer in existing scripts/run_native.py, seeded
before pytest. Route the path through one test-only --native-progress-report
pytest option alongside existing native options, default None; no environment
routing/restoration is needed. Pass it explicitly only to test controllers, not native
client arguments/environment. Record bounded fixed phases for Antigravity
checkpoint and OpenCode cases in the same existing --report file; normal final
summary replaces it unchanged. No new module/plugin/workflow/artifact/monitor/
timer or collection framework. Verify interrupted partial data cannot be counted
as a pass and normal report completion is unchanged.


The executor simplified the initial private-environment proposal to an explicit
test-only pytest option; manager approved that smaller route. It changes no
Git Harness CLI or native client arguments/environment. Earlier environment
notes describe the superseded plan, not a required implementation.


### Developer execution — ready for original independent review

Source `3a02ec0e`. Controlled actual Channels probe transitions and original
Core expected0 rejection justify waiting for the same captured runtime's verified
idle; historical hosted exit/cause remains unknown. Exact original descriptor,
public identity, native owner and exit checks remain strict; malformed/error or
replacement evidence fails. Existing read-only wait/budget semantics are retained.
Existing closed projection records actual last CLI exit/check/error enums; repeated
checks retain the last private record rather than poll history.

Approved explicit pytest option routes optional incomplete last observed Linux
Agy checkpoint/OpenCode cases phases to the same existing report. Final full
summary/oracles are unchanged. Ordinary-process interruption preserves non-success
JSON; normal runner completion replaces it. This observes phases, not root causes.

Verification: corrected focused57 passed; full portable4873 passed,18 deselected,
14 warnings,exit0; Claude-related regression1317 passed; lint/format11 files pass;
existing native acceptance selection checker complete. Initial full4867P6F is
preserved with confirmed fixes; see [executor evidence](../../../../probes/TASK-034/README.md)
and its logs. No coverage percentage is claimed for --no-cov.

No native client, inference, CI dispatch/push, workflow/dependency/runtime or
LICENSE change. Failed Mac candidate and distinct Linux cancellation are preserved;
TASK-033 stays0/3. The remaining unchecked verification item awaits original
reviewer/1 acceptance; executor does not approve this task.


### Round1 independent return — reviewer/1,2026-12-07

Returned source `3a02ec0e`/submission `90899fa8` to original developer/1.
Confirmed findings: remove new10s ordinary interruption-test communicate deadline
underR6; route the approved minimal OpenCode phases to the actually observed first
root-family case, replacing initially approved but mistaken cases-only route.
Manager explicitly clarified that scope after checking the acceptance manifest;
restore cases-controller/prefix oracles and avoid expanding to a framework.
See [original round1 review](../../../../probes/TASK-034/round1-independent-review.md).
305 focused tests passed16.60s, but these findings remain. Linux verification was
prepared only, not run; its never-started private container was removed. No
reviewer product/native/CI action. Historical outcomes, executor/reviewer identity,
failed logs, owner/peer edits and TASK-0330/3 are preserved. Corrected coherent
work must return to reviewer/1 for independent re-review before another CI.
