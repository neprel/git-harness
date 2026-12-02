# Exacte4cb CI green / one manual portable failure

Head e4cba11fc6aa6a976ae07b1e1c8eec7bc23d5ab1. CI46810074529 SUCCESS;
verified Native15570257838 ZIP4ce1d0add3e6bcce1fe7e467ab8ad6fe57aab9d09c23ae7f5cab5044523be103
ALL11PASS/0failure-error-skip/sixJSON, sixportable3450PASS/branches>=85.
PRRelease46810074526 SUCCESS under approved native/build/publish skip policy.
PR checkout9cdd9731b1dc6d9d6cfdf95732dfd783ebe9eb42 has identical full tree.

ONE manual build-only46810946106 was dispatched after CI green, exactrawhead.
macOS3.11 portable job143220702402 fails test_opencode_cold.py276,
test_deadline_kills_owned_fake_command_group.3450tests:3449PASS/1FAIL/0ERROR/
18Native deselected/196.60s. After _call raises APIError, the first exactPID/birth
process_alive sample is True. No later liveness sample is retained; persistent
leak or a failed SIGKILL is not established. Private log68926bytes SHA256
3eedf418877f529f1e55c75322be97994cf3e3a1b697157ba3b2427173764ef2.
Only source/scalar facts exported; raw log stays private /tmp.

Source _call timeout path SIGKILLs its owned process group, waits/reaps the group
leader within2s, then raises uncertainty. The fake descendant inherits the group.
The test immediately samples the descendant once; SIGKILL delivery/descendant
state observation are not a synchronous zero-lag guarantee. Candidate TEST-only
correction: bounded polling of that exact ProcessIdentity until process_alive is
False, using existing DEFAULTS.stop_timeout5s. True or unknown at the bound still
fails. Do not change production timeout/kill/uncertainty behavior, ignore a live
child, send additional kill/retry, or claim this proves the hosted failure's
underlying cause. Dedicated pre-call readiness5s and operation remaining0.05s
stay unchanged. Source contract/composition review before implementation/replay.

Let other existing manual jobs finish; no cancel/re-dispatch/push/localNative.
Build/manual overall result pending and no distribution artifact claimed. Prior
CI/PR/source positives and all older failures remain qualified.018OPEN/016waits.

## Final exacte4cb outcomes

CI SUCCESS and PRRelease SUCCESS. ONEmanual46810946106 FAILonlymacOS3.11
portable; otherfiveportable/fourfoundation/identity/workflowlint/Native PASS.
ManualNative15570557904 ZIP088c42e13a33919597b988d4bacd5f2e551d6486e4d5f4dd3bef74589ef86a49
digest/head verified/sixJSON/ALL11PASS. CI+manual22 actualNative passes, no
failures/errors/skips; each includes exactly one shared cycle, not pairwise
claims. Eighteenportable reports3450each/onefailuretotal/0error-skip/branches>=85,
twelvefoundation jobsPASS. Actual PR checkout and manual rawcommit differ as
recorded; fulltrees equal. Build/publishSKIP and no distributionartifact exists.
All old failed outcomes remain; no cancelled/retried job or secondmanual dispatch.

## Test-only bounded child observation

Manager and original958ddee7 contract comparison support only bounded exactchild
observation after existingkill, not a production fix or proof of persistentleak.
One private test helper polls process_alive(SAMEProcessIdentity) read-only within
existing DEFAULTS.stop_timeout5s. Only knownFalse passes; True/None at bound fail.
Readiness5s, operationremaining0.05s, APIError expectation, originalgroupkill/leader
reaping and runtime uncertainty/source remain unchanged. ASTaudit preserves all
15other existing functions and exact readiness/operation/identity-construction.
Four controlled modes: alreadydead/delayeddeath/persistentlylive/unknown. Delayed
mode startsTrue (oldinstantassert wouldfail), thenFalse; permanent/unknown must
raise atbound.29focused testsPASS4.94s; unusedlocalimport removed/Ruff passes.
No raw bytes or extra signals/RPC/native calls. Fullcurrent/source-controls review
before nextgenuineCI; no localNative/image replay/push/dispatch/manual now.
