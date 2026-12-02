# TASK-018 manual macOS descendant-liveness observation — reviewer/1

Qualified manual46810946106 macOS3.11 job143220702402 failure verified by live
head/run/conclusion and private68926-byte log SHA3eedf418.3449PASS/1FAIL at
opencode cold test276; after expected APIError the first exact PID/birth alive
sample isTrue. [Facts](review-manual-child-liveness.json). No later sample is
retained, so persistent leak, failed SIGKILL or precise scheduling cause is not
established. Original manual failure remains failed.

Source _call creates a new owned session/group; fake descendant inherits it.
Timeout branch issues SIGKILL to that group, waits/reaps the leader within2s,
flushes output and raises uncertainty. Waiting for the leader does not itself
prove every descendant has reached a known-dead observable state in the next
instruction. The successful-operation group check remains a separate path; it
is not reached after this timeout error. FEATURE005/009 retain scoped cleanup
checks but specify no zero-lag test observation SLA.

Candidate TEST-only bounded polling of the SAME captured ProcessIdentity is
contract-consistent: use existing duration(DEFAULTS.stop_timeout), accept ONLY
process_alive(identity) isFalse, keep pollingTrue/None and fail if either remains
at the bound. No new kill/retry, ignoring a live child or unknown-as-success.
Readiness5s/operation remaining0.05s/expected APIError and all production kill,
leader reap, uncertainty, total operation budgets and success-path cleanup must
remain unchanged. This is post-operation verification, not an extension of the
runtime operation deadline or new public guarantee. Appropriate controls should
show delayed known death succeeds and permanently live/unknown states fail.
Exact minimal source/control review follows before any new gate; no implementation
or historical-cause acceptance at this source-only composition stage.

Recorded main CI/PR positives remain qualified separately; this assessment does
not cancel remaining manual jobs or claim a release distribution. Let their
actual outcomes finish. No new local Native, push/dispatch/re-dispatch/manual,
tag/account/publication action. Whole018 remains open/016 waits. Reviewer
Native/model/client:0. Preserve owner files and pending peer records; task append
is left unstaged with executor's pending changes.
