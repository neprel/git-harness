# TASK-018 activation setup-budget error — reviewer/1

Qualified PRRelease46808165800 Linux3.13 job143211333255 failure verified against
live job head/run/conclusion and private99077-byte log SHAbb5e95c7.3449PASS/
0FAIL/1ERROR during retained_views fixture setup; saved-context test body was not
reached. [Facts](review-pr-linux313-setup.json). activation.Budget.remaining raises
at publication with the private helper's2s budget. Actual expiry is established;
detailed I/O/scheduling cause and any production defect are unproved.

The module register helper does ordinary real-file setup and transitions, not a
2s persistence SLA. Dedicated check total-budget test registers first, then sets
fake clock and invokes check_registration with1s; retained-writer guard tests set
their own2s after fixture setup. Separate test_activation_io.py uses explicit0.05s
FIFO/read budgets. Recovery/CAS/context/owner assertions do not require the setup
helper's literal2s. Existing test_claude_channel.py:430 uses duration(DEFAULTS.timeout)
for the same real-file setup distinction. Candidate helper reuse of the existing
normal public default (currently15s) is contract-consistent, not a new default or
runtime policy. Keep every explicit short deadline, uncertainty, owner/CAS and
recovery assertion/production bound unchanged. No blanket timeout adjustment.

Exact submitted source/all activation and bounded-I/O controls review is next;
no acceptance of unsubmitted code or retrospective PASS. Existing CI/Native jobs
continue; no cancel/rerun/push/dispatch/manual/local Native. Whole018 remains
open/016 waits. Reviewer Native/model/client0. Preserve old results, owner files
and pending peer edits; task append left unstaged for executor's next task commit.
