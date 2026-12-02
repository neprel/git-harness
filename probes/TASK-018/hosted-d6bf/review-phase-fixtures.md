# TASK-018 effect-phase fixture review — reviewer/1

Exactdab9a578 phase logic is source/controls qualified; one minimal test-contract
correction remains before final submission approval.

Agy normal setup uses the real Budget and real ownership/configuration path;
actual Popen establishes one child, then one real phase-local budget is created:
0.05s sleeper/normal15s output. Not reset per read. One attempt/child/reap, actual
read bytes>unchangedLIMIT versus0 remain asserted; setup diagnostics are bounded
attempt count/exception class/started boolean, no raw bytes. Production whole-
operation budgets and dedicated short deadline cases remain unchanged.

Claude actual Handler reads/parses one HTTP body, records its send path/message,
then closes without a reply. Normal setup15s, one request/UNCERTAIN/no retry are
retained. No arbitrary sleep is used to establish phase entry. HTTP request bytes
are real; this is possible-write uncertainty, not claimed native admission.

R1: the final time.monotonic()-closed_at[0]<0.5 imposes an untraced half-second
wall-clock response SLA. FEATURE001 normal requested budget15s/FEATURE003 bounded
transport and uncertainty rules do not require this new post-fault scheduling
performance limit. closed_at is recorded just BEFORE shutdown, so the measured
interval includes closing/scheduling too. Moving the old threshold does not prove
readiness and can reintroduce an unrelated shared-runner timing failure. Retain
real one-body EOF/UNCERTAIN/no retry and the existing finite requested budget;
remove this extra0.5s criterion or use existing finite requested-budget semantics,
without adding arbitrary wait. Keep the explicit short socket/whole-operation
budget tests unchanged. No product deadline/status or guard change is requested.

Independent116 focused controls PASS3.98s; Ruff299/map/workflow lint pass.
[Controls](review-phase-fixture-controls.log), [style](review-phase-fixture-style.log),
[map](review-phase-fixture-map.log), [workflow](review-phase-fixture-actionlint.log).
Raw executor full JUnit/coverage recomputed3454PASS/true4551of5348=85.097%.
[Portable report](review-phase-fixture-portable.json).54 other test functions AST
unchanged, including dedicated short-total/socket-deadline/nonsend cases. Runtime,
Native fixtures/scripts/workflows are byte-unchanged. Live15572191284 digest/head/
run and six JSON archive members verify d6bfNativeALL11PASS; old CI portable
failures remain failed/causes unknown. [Facts](review-phase-scope-and-native.json).
No Native/image replay is needed for this test-only correction. Exact minimal
R1 delta review precedes manager's next genuine gate; no push/dispatch/manual/
localNative/cancellation from this review. Whole018 remains open/016 waits.


## R1 closed / updated exact submission

Qualified SOURCE/CONTROLS PASS exact30c294b437c74b969439f73e4d8bd2268e4bfa18.
R1 CLOSED: one normal timeout value is shared by the SendRequest and finite
post-body/fault observation, replacing the unsupported500ms criterion. No wait,
input, status mapping or production budget changed. The timestamp remains just
before socket shutdown, after the actual body read; it is fault-initiation time,
not a claim that shutdown completed at that instant. Real one request/message,
EOF,UNCERTAIN/no retry checks remain. Agy phase logic is byte-unchangeddab9.

Independent exact-revision4 affected controls PASS6.58s (lost reply, dedicated
short socket deadline, two real child negative-I/O modes), Ruff check/format299
PASS. [Controls](review-phase-r1-controls.log), [style](review-phase-r1-style.log).
Prior independent116 phase controls3.98s/map/workflow lint remain applicable;
all other functions, dedicated short-total/nonsend/socket tests/runtime/Native/
scripts/workflows/package inputs unchanged. Prior29 distribution checks apply.
Current updated executor full run is in progress at this boundary; no new full
result claimed, and no second source acknowledgement is needed when ordinary
verification completes. Native d6bfALL11PASS proof and old portable failures stay
qualified; no historical cause/fix or retroactive CI PASS claim.

No source blocker to manager-coordinated ONE canonical push/normal genuine CI
at reviewed source after ordinary checks, preserving existing gates. Required
current green checks before one manual build-only Release. No local Native/image
replay/new selector/framework/unchanged retry/push/dispatch/manual by reviewer.
Whole018/final current CI/tested manual distributions remain open;016 waits.
Reviewer Native/model/client/push/dispatch:0; owner/peer/history preserved.
