# Observed full composition: exact readiness refusal captured

FAIL first startup,0USER/0provider requests. Exactb5f4d6a/capsule2b461886 after
27dd029. No automatic replay. Raw original private exception preserved in
startup-exceptions/exceptions.jsonl and controllerfinally; healthfake separate.

APIError from owned.root159 via launch._bootstrap119/run237/main329 says owned
endpoint has no available direct root. DTO: loadedtrue/direct_inputtrue,
parentNone/ephemeralfalse,activeflags[],BUT statusnotLoaded. ID/cwd/path recorded.
Client.thread had validated SID/session/version/cwd/typedfields and complete
loaded list; owned.root singleton/requestedID checks passed. With these exact
values, status notin(idle,active) is the ONLY failing predicate at this guard.
Existing _bootstrap waits only when root returnsNone; it doesnot wait for this
valid-but-notready status and private main exits5 after ownchild cleanup.
This is a concrete NEWcaptured refusal, not reconstruction of old8fa reason.
notLoaded is NOT ready and is never registration/admission success.

Pinned official360319 source separates thread-manager IDs from watch-manager
status: thread-processor2971ff lists thread_manager IDs; thread/read live view
uses threadwatch status; thread-status384-387 defaultsmissing watchentry to
NotLoaded, while upsert sets is_loadedtrue (mapmaintenance separatelyawaited).
Thread-start attaches listener thenupserts status1654ff, so another connection
can see registered managerID before statusready. Exact sourceblob/hash in
owned-server-source manifest, MIT notices retained. This source distinction
supports bounded STARTUPreadonly readiness polling, not normalprobe relaxation.

No Core registration/receipt/SIDFD/timer/check/model/send/history/resume/import
or later proof reached. Two knownnative childPID/births55/77 inventoried, then
gone; controllerforcedcleanupempty and knownremainingempty. Helper errorcleanup
signalled its TUI/backend; no normal view/flush acceptance. Coreactual5 surfaced
truthfully instead of secondaryobserver error.

Complete threeCore/native finallyexports, raw exception/PTY/proofs/native state/
audit/providerempty manifest retained; driver copy0 and containerremovedtrue.
PrivateunmountedHOME/networknone/pins unchanged. ChildIPv4/IPv6/DNSdenials and
positiveauditPASS; copiedfulltrace audit_networkPASS offline. No provider
rejections or calls, hostnative/config/session/socket access, credentials or paid
inference. Product/fixture unchanged afterrun. No fullruntime/TASK acceptance.

Next proposed correction remains private startup only: when all existing exact
identity/ownership/direct/non-ephemeral/parent/loaded guards pass and status
notLoaded with noactiveflags, return no-ready-candidate to existing15s bootstrap
loop. Require subsequent full idle/active proof before register. Ambiguity,
wrongSID/cwd/version/home/peer, inactive/missingloaded, unexpectedflags/state,
ephemeral/parent mismatch remain refusals. Ordinaryruntimeprobe/send unchanged.
Verify source/fakes before any productcorrection/native rerun and return exact
sourcecheckpoint to originalreviewer; no new timeout/feature/framework.
