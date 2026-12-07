# TASK-034 executor evidence

Developer/1. Original source `3a02ec0e`; corrected source `0b131c37`. Test fixture and content-free report changes only. Independent
review is required; this record does not accept the task or authorize CI.

## Contract and controlled readiness

FEATURE-002 R3/R5 and FEATURE-003 R5 distinguish registration/publication from
continuing probe availability. Existing Channels selected() verifies live local
owner, SID, PID/birth and endpoint syntax, not a live probe. The isolated actual
channel.probe test observes a controlled unknown response followed by idle.
The existing core(check) expected=0 oracle demonstrably rejects a valid initial
exit5/available:null/status:unknown; the new wait then reaches the controlled
idle result. This demonstrates an allowed transition, not the hosted cause.

wait_ready retains the captured descriptor and full selected native/owner;
checks both before and after each read-only CLI call and rejects native exit.
It validates exact target/agent/harness/SID and result/status/available types.
Only exit5/null/unknown, exit3/false/offline, and exit0/true/idle|busy|waiting
are coherent; only idle passes. CLI errors/no JSON, malformed JSON, unexpected
combinations, changed identity/owner/descriptor and stderr errors fail without
retry. Existing PTY wait and per-call15s budget remain; no message retry,
deadline inflation, successor adoption or fabricated availability.

The existing private CLI record retains the last consecutive check rather than
an unbounded poll history. Existing closed failure facts now include actual exit,
check state and availability enums and recognized uncertain_snapshot errors.
Old textual CLI facts are removed before observing the next call. Both saved
failure facts and duplicate stdout are tested without raw stdout/stderr content.

## Current corrected Linux report route

Manager explicitly approved this additional diagnostic scope in TASK-034.
Existing CI EXIT trap already copies the same --report path; no workflow edit.
For Linux Antigravity/OpenCode acceptance, run_native seeds that path as
result:incomplete before pytest. One test-only --native-progress-report option
routes the path through capsules and explicit controller args. No new native
argv/env, service, timer, monitor, module, plugin or artifact pipeline.

Fixed checkpoint stages and OpenCode root-family configure/backend/registration/
readiness/timer/route/message/reply/exit/cleanup stages atomically replace that
same file. Each holds only one observation and fixed case/phase enums (no launch
labels). Missing/unwritable optional diagnostics do not
alter functional outcomes. The usual final summary/counts/oracles are unchanged
and overwrite the stub. Last observed stage is not the actual blocking cause.
Only the historically observed first Agy checkpoint and first OpenCode root-family
case have inner stage updates; other cases are not claimed instrumented. The
original cases_controller is restored byte-for-byte to the pre-TASK034 version.

## Historical evidence and limits

Reuse reviewer cache /tmp/task032-review-ci-47800092025/ and raw Mac log;
no duplicate fetch. Exact06d candidate47800092025 failed Mac first check before
timer/message/model requests; its actual exit/JSON/error are NOT known publicly.
Absent Darwin procStart is allowed under existing generation guards and is not
proof of invalid metadata. Do not infer hosted cause from types_ok=false.

Linux job146563607464 separately passed Codex/Claude/OpenCode/Pi then remained in
first Antigravity ~22m49 until manager cancellation. Existing log/artifact:
/tmp/task033-ci478000-linux-job.log and /tmp/task033-ci478000-linux-reports.zip
(SHA25645393216317ba236a56303965c56f6eeeee3bf1e1473f85eedd99e1ed8de5dc9).
No inner stage or equivalence to older Linux hangs is established. TASK-033
remains0/3; no repeat dispatch, push, native launch or inference was performed.

## Reproduction and validation

From works/, use locked uv. Relevant tests are
`tests/unit/test_claude_channel_readiness.py` and
`tests/unit/test_native_incomplete_report.py`. The latter covers real ordinary
Python-process interruption, runner seeding before a controlled pytest call,
normal full-report replacement, bounded replacement/privacy, and optional write
failure. These controls do not execute a native client.

- Original targeted readiness/progress:33 passed.
- Claude/related regression selection:1317 passed,3197 deselected before Linux
  progress addition. Initial8 failures were added null diagnostic keys; fixed by
  clearing previous keys instead. No old oracle was weakened.
- Progress controls:7 passed; lint/format checks pass (11 changed Python files).
- Initial full portable run:4867 passed,6 failed,18 deselected. The five
  existing Core/PTY tests exposed an unnecessary diagnostic target.path lookup
  and extra save. Reuse the exact TARGET argument and original single save.
  The OpenCode extracted-prefix test needed the actual added progress function;
  it now executes that function and verifies its incomplete fixed-schema output
  while retaining all prior check/owner assertions. See
  [initial failed log](portable-initial-failed.log).
- Original full portable verification: see [round1 portable log](portable-verification.log).
 4873 passed,18 deselected,14 warnings,exit0 in136.78s; no coverage claim
  from --no-cov. Focused corrected Core/PTY/readiness/progress run:57 passed.

Root LICENSE SHA256 remains
fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341.
Runtime source, dependencies, workflows and native request quotas are unchanged.


## Original independent return and correction

Reviewer/1 returned the original submission at aa01b67e with two confirmed
findings; [round1 review](round1-independent-review.md) and305 independent passes
are preserved. First, the new planned ordinary-child interruption test wrongly
added communicate(timeout=10); the correction waits for semantic completion,
retaining nonzero termination, complete incomplete-JSON/no-success assertions and
failure cleanup. Second, the initially approved cases-only instrumentation missed
the actual first historical test_root_family. Manager explicitly corrected scope:
replace that instrumentation, not expand to all cases. Removed launch enums and
restored the original cases controller. The existing actual-prefix test now
executes the real family observer, verifies readiness during both unchanged Core
checks and its subsequent timer observation, and retains original cases assertions.

Corrected focused readiness/progress/OpenCode prefix controls:52 passed. The
first corrected full run was4872P1F: the existing isolated atomic route function
could not resolve a new observer dependency. Moved the observation to its actual
callers, immediately before route waits, preserving the original atomic route
helper and its oracle without test changes. See
[correction initial failure](portable-correction-initial-failed.log).
Expanded corrected focused set, including isolation/atomic-command oracles:
103 passed,1.56s.
Lint/format of six correction files and existing acceptance selection checker pass.
[Corrected full portable log](portable-corrected-verification.log):4873 passed,
18 deselected,14 warnings,exit0 in103.28s. No Linux or native run is claimed. Original full/failed logs remain unchanged.


## Independent acceptance

Reviewer/1 accepted corrected source0b131c37/submission1047a32f at7ace28c1
(checklist783f2d5e), with all six criteria and both findings closed. See
[round2 review](round2-independent-review.md) and its linked exact-source,
verification, isolation and AST evidence. Independent focused305Mac/303Linux
plus51isolation each platform pass; Linux container removed. Collection-only
4873Mac/4867Linux counts do not imply a full Linux run. No native/inference/CI
execution; TASK-033 remains0/3 under manager coordination.
