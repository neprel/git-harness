# Reviewer/1 TASK-016 main57 split kill source/contract assessment

READONLY assessment. No concrete requirement conflict with accepting an actual
valid split kill syscall alongside the existing complete form. Scope: trace parser
and its existing content-free Python proof controls only. Not a product/runtime
change or a demonstrated whole-lifecycle/native pass.

Independent live artifact15585189683 matches manual46841798561/exact57de91dc,
ZIP SHA6d95dcea4791dc62aac97b03d8d398b7c6c144cbc6990de781c8ed827cd521a3 and all
six saved report bytes. Result11tests/1FAIL/0errors-skips: only ClaudeChannels.
channel_trace.py is byte-identical to the failed source. Failure is StopIteration
at71: next() searches exclusively for a literal complete exact-worker kill0 row.
Controller_exit0 plus the reached source path proves prior controller/result/
normal-exit/forced-cleanup/history/owner/runtime/provider checks executed as
specified before the separate lifecycle oracle. This does not prove all remaining
trace/audit ordering assertions or make the native test pass.

Saved scalar facts: exact hook-to-worker kill1, complete0, unfinished1,
hook kill resumed-zero1; worker SIGTERM from hook1, complete-zero exit1,
terminal-zero1. These establish observed row categories, not same-call pairing,
argument spelling beyond the counters, timestamp order or timeout completion.
Do not infer actual complete lifecycle/product success or guarantee the proposed
parser change resolves this run. Actual matching rows/order are not exported.

Minimal compatible parser scope:
- Preserve existing complete-call behavior and timestamp semantics.
- Recognize the exact hook PID entry kill(exact worker PID, SIGTERM unfinished).
  Require a later same-hook kill-resume returning literal zero, bound to that
  outstanding call; do not borrow another PID/worker/signal/call's zero result.
  A conflicting intervening same-hook kill must not supply a false pairing.
- Use the positively observed call-entry timestamp in the ORIGINAL strict
  child-death < hook-start < signal < worker-entry/end < hook-exit < exact wait0
  < parent-exit ordering. Independently require matching resume after entry and
  before hook exit. Do NOT require resume before worker exit: a signal can be
  handled and the worker can exit while the sender's return is observed later.
- Retain exact worker SIGTERM si_pid=hook, actual zero worker exit evidence,
  parent/hook independent zero proofs, exact wait, submitted time, hook<3s,
  all controller/history/owner/timeout/isolation/report protections unchanged.

Meaningful Python proof cases can mutate a LOCAL COPY of the historical redacted
trace (leave original bytes unchanged): complete success; split success with
resume before worker exit and also after worker exit but before hook exit;
missing/foreign/resume-before-entry/nonzero resume; wrong worker/signal/entry PID;
mispaired intervening call; resume after hook exit; original strict-order failure.
Same proof must never accept counts, process death or controller0 in place of
actual matching zero syscall evidence. Reuse trace_rows; one small helper is
sufficient, no generic trace framework/new schema/flag/dependency is necessary.
Existing scalar export already bounds the observed failure; no raw trace export
or broader diagnostics is required for this source correction.

No tracked writes, implementation, Python test execution, Native/model/client,
image/build, retry/dispatch/push/branch/tag/publication operation from this review.
Private verification JSON: /tmp/task016-review-main57-trace-artifact.json.
Manager chooses concrete implementation scope, followed by exact-source/affected
Python-control review and the already specified new-head hosted gates. No new
owner approval or extra local Native/full-suite replay is required by this ruling.
All earlier failed runs and unknown qualifications remain preserved; TASK016 OPEN.
