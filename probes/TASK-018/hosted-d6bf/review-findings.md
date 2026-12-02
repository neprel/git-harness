# TASK-018 negative-I/O effect-phase assessment — reviewer/1

Qualified d6bf CI46813008861/macOS3.12 job143227670182 failure verified by live
head/run/conclusion and private73453-byte log SHAd6b22a6d.3452PASS/2FAIL/0ERROR.
[Verified facts](review-ci-macos312-phase-facts.json). Agy invoke reports no child
start; count/reap assertion not reached. Claude reports UNAVAILABLE/no native
write. Child creation/request bytes/dispatch counts and exact underlying failure
paths are unobserved. No hosted deadline/OSError/send/Native cause is established.

The tests intend post-effect behavior but their short total budgets include
owner/configuration validation and setup. Earlier2s Agy fixture correction was
source-tested, not a guarantee of child startup within that budget. Native.invoke
can return before _run/Popen, so result.started=false does not test post-start I/O.
Claude exchange verifies before connect and again before request; attempted=false
errors legitimately mean unavailable. Its0.05s total request budget does not
establish HTTP bytes were transmitted, so UNCERTAIN cannot be required on this
unobserved pre-effect path. Production status mapping must remain unchanged.

Candidate contract-consistent TEST-only composition: ordinary setup uses the
existing approved normal budget and actual ownership/configuration path; phase-
local fault/budget starts only after observed real child creation or actual HTTP
request transmission. Keep excess-output proof>native.LIMIT (not timeout alone),
sleeper zero bytes, one child/reap, and one request/no retry/UNCERTAIN only after
possible write. Existing local budget/Popen/transport hooks suffice; do not add a
framework, bypass verification, fake status result or enlarge runtime defaults.
For output-bound coverage, the test must allow real bytes to reach the limit;
a new short timer before interpreter output is not an established output phase.
For lost-response coverage, distinguish setup elapsed from bounded I/O/fault
observation; no new whole-setup latency SLA is implied. Preserve dedicated
explicit whole-operation budget and socket-deadline tests, all real production
limits/uncertainty/refusal/cleanup behavior. No extra native call or message retry.

Exact minimal submitted source/controls review follows. These are requirements/
composition observations, not implementation acceptance or a retrospective fix
of d6bf. Current other jobs continue; no cancel/rerun/push/dispatch/manual/local
Native/image run. Whole018 remains open/016 waits. Prior genuine native/CI positives
and all failures remain qualified. Reviewer Native/model/client0. Task append
left unstaged beside pending executor edits; owner/peer files preserved.
