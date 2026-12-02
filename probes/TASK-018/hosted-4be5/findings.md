# Hosted4be5 fixture setup error

Head4be5a8e64ca1f79b0eed19d4e32c9708c50529de; CI46808165803 and
PRRelease46808165800. PR checkoutb792a0bdcfab1d086c345764f3a60390bba3bc3a has
identical full tree. PR Linux Python3.13 job143211333255 errors while setting up
retained_views for test_launch_checks_saved_checkpoint_context_beside_known_enrollments[False].
The target test body was not reached.3449PASS/0FAIL/1ERROR/18Native deselected/
47warnings/154.71s. GitHarnessError activation operation exceeded its total time
budget at activation.py120, called from publication via private register helper
at tests/unit/test_activation.py335. Safe source/scalar facts in the adjacentJSON.
Private raw log99077bytes SHA256
bb5e95c7d97b398a921e704b2d62990d1a58473f6088bf817b50b4143fc50e63.
No raw log or credential/session contents exported.

retained_views registers four actual durable modeled enrollments through the
module's private register helper, which imposes2s per ordinary setup operation.
The observed deadline expiry is established; its detailed I/O/scheduling cause
is not. The fixture is not testing a2s persistence SLA. Existing public
DEFAULTS.timeout is15s; tests/unit/test_claude_channel.py already uses
validation.duration(DEFAULTS.timeout) for the same real-file fixture distinction.
Candidate: use the approved normal budget in this private registration setup
helper, preserving all dedicated explicit short-budget/timeout, owner/context,
CAS, rollback/recovery, history and uncertainty assertions. No production budget,
policy/default or Native change. Inspect helper uses and run all activation
controls before original source review; no new framework or blanket latency fix.

Current CI Native and remaining jobs continue; preserve their actual outcomes,
no cancel/rerun/manual/push/localNative. Earlier7032 NativeALL11PASS and its
portableFAIL stay recorded; no retroactivePASS or exact infrastructure-cause claim.
TASK018 open/016waits/rootLICENSE preserved.

## Completed4be5 outcomes and source correction

MainCI46808165803 **SUCCESS**:all11Native/0failure-error-skip, sixportable, four
foundation and workflowlint PASS. Native artifact15569109174 ZIPa00d7f335fc9dffb
1ca9378f0a11cf47a17a423a263648122f323fa112aaa1dd digestverified/sixJSON.
PRRelease46808165800 FAILonlyLinux3.13 fixture setup; all otherfiveportable/four
foundation/identity PASS, approvedNative/build/publish skips.12portable reports
3450each/0failures/oneerror/0skips/branches>=85. No cancel/manual/distributions.
This mainCI success does not erase the independently observed PR setup error.

Private register helper now uses validation.duration(DEFAULTS.timeout)=15s for
ordinary real-file enrollment. Two imports, explanatory comment and only that
helper change; AST audit confirms86 other top-level functions, all callsites and
explicit timeout assertions byte-semantically unchanged. Dedicated check/guard
1/2s and IO0.05s tests stay explicit, including shared-total-budget tests.
207 activation/IO/launch/handoff checks PASS5.55s. No owner, CAS, recovery,
uncertainty, lock, production/default, Native, workflow or package change.
Fullcurrent and original source/controls review precede next genuineCI; no
localNative/image replay or new framework. Actual detailed expiry cause remains
unproved. All earlier failures/positive Native proofs stay qualified.
