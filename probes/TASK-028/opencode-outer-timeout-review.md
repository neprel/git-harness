# TASK-028 independent OpenCode outer-timeout assessment

reviewer/1 verified46940958640 attempt1 exactbc5afea5582b98e5f4835b419be0b584c9997c2a/
workflow_dispatch/finalfailure, Macjob143675058742 failed/directLinux skipped.
Live artifact list total0/empty. Private raw34917B/SHA
e6483b7781f89b01c8eff8a88db8bfcabce872f4971000ecce82a45c0e07dbd0/mode0600
verified. Actual log confirms confinedcommand timeout120, runnerexit4 and missing
works/reports/macos-opencode.json. No testcase verdict/report/pytest summary
retained. Do not assign4FAIL, Nativefix outcome or fabricated case milestones.
Executor evidence hosted-intel-opencode-fixture/; reviewer adjacentJSON.

Exact runner catches subprocess.TimeoutExpired with IsolationUnavailable and
prints native_isolation_unavailable for both: prefix does not establish a new
confinement failure. communicate raises before buffered stdout/stderr export;
no partial child results can be recovered from saved log.

Source acceptance map selects4sequential OpenCode nodes. Each unchanged fixture
allows100s for its controller, while outer communicate uses120s for all four.
This source-bound mismatch plus actual outer expiry supports composing a finite
allowance; it does not identify the running case or physical delay. Manager
selected4*existing100+DEFAULT15=415 for OC acceptance/adapter on bothOS, retaining
controller100/job20/product/negative/guard/quota/isolation120/Agy763 paths. No
per-case reset/framework/latencySLA/guaranteedfit inferred. Exact source correction
requires independent review before manager next hosted validation; no unchanged
120retry.

Prior46937766481 qualified2PASS2FAIL and Agy90245489 remain valid in their scopes.
No Native/replay/run/sourceedit by reviewer. TASK028WORK/remaining scenarios/
adapters/all-fivecycle pending; TASK016held. Owner/peer changes preserved.
