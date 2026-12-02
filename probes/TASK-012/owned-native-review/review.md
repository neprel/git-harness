# Installed/Core native fixture preflight: corrections required

Reviewer reviewer/1. Fixturee492a23, Native0stagingf2671aa. Productc1c595d/
wheel11a449 public source accepted50b8390; basic import inactivity still open.
No native execution cleared. Task remains with developer for fixture corrections.

R1 — first launch cannot start its private tmux server. Scenario.tmux always
prefixes tmux -N, including launch's new-session on a fresh socket. Retained primary
tmux3.3a/tmux.1 lines197-201 explicitly says -N prevents server startup even for
new-session/start-server. This is the correct product read-only policy but the
fixture explicitly creates a new private server. Drop -N only for that intentional
fixture creation; retain it for later operations. Add a fake checking creation
versus read-only argv. Independent exact frozen controller fake mirrors the
primary-source no-server contract and refuses the first command; no real tmux.

R2 — timeout skips mandatory evidence copy. Manager independently found this:
run(docker exec115) can raise TimeoutExpired; outer except then finally removes
the container, while copy exists only after a normal result. Independent source
control-flow review confirms. Use bounded mandatory finally copy before rm on
execution failure/timeout, preserving partial stdout/stderr and truthful failure
statuses. Add success/native nonzero/exec timeout/copy failure/copy timeout/remove
failure driver fakes. No need to execute another native case to verify this.

R3 — cleanup ignores advertised controller deadline. Scenario.remaining clips
normal RPCs to90s, but cleanup sleeps25*.1 then waits .5+1 per known PID without
remaining-budget checks. Exact frozen fake starts cleanup at90s with three known
processes and ends at97s; with the allowed128 tracked descendants it can far
exceed audit103/exec115. Outer caps remain hard fallback, not a90s controller
bound. Clip/reserve cleanup within existing scope and always save truthful current
state/remainder on expiry; do not increase budget. Add a deadline-expiry cleanup
fake. This is fixture boundedness, not a new process census or framework.

Reproduce R1/R3 from works/: uv run --locked python
../probes/TASK-012/owned-native-review/repro-bounds.py. Reads exacte492 controller
through one read-only Git command, executes only fake subprocess/process/time
objects; no tmux/Docker/native. bounds.json preserves results. Existing13 fakes
pass but omit fresh-server creation, controller cleanup deadline and driver export
failure paths.

Evidence-claim qualifications: current controller records common CLI argv/results,
screens and provider/native history, but does not directly record common transport
raw buffer/operation sequence inside its separate CLI child. Source plus received
exact payload can support that path; do not claim actual raw-buffer capture unless
observed. Likewise no trigger worker is created; empty worker records/clean helper
exit do not prove stopping a real original timer. Narrow the stated evidence or
coordinate a minimal existing worker check; no extra user turn/model/view is needed
or authorized by this observation. These are explicit limits, not permission to
add an observability framework or broaden the finite native objective.

Other checks complete: frozen resources/driver SHA/Git/compile, exactc1 support
archive, retained wire-source SHA, all Native0staging raw Git bytes,81installed
runtime readiness/native0/remove0 verified. Source/package acceptance50b8390
stands. Controller uses actual public registry/installed CLI without facts/adapter
patches; configuration setup is actual publicAPI, not cap-gated CLI acceptance.
Ordinary default-mode positive screen remains a checked premise, not a guessed
permission change. Protocol unknowns must stop without extra native scenarios.

Correct source/fakes/new freeze before manager's conditional TWOviews/ONEUSER+
ONEknownTITLE/2modelcalls/90-103-115/private456image case. No retry, budget increase,
owner confirmation, common/product edit or import-success claim. Reviewer native/
Docker0; owner files/peer changes/prior failures preserved.

## Corrected exact preflight accepted:c3f5af4/readinessd087b7e

R1/R2/R3 closed for this freeze. Only explicit fresh fixture creation omits -N;
subsequent/cleanup operations retain no-start policy. Driver mandatory finally
export precedes removal after success/nonzero/exec timeout, keeps partial native/
export/removal output and independent failure statuses. Staging-only export is
truthfully not applicable. Work deadline85s reserves cleanup through original90;
no per-PID blocking waits, recorded known bound256 and unknown/remaining expiry
fails with saved state.103audit/115exec unchanged; export/remove15s budgets are
separate bounded forensic operations, not extra native execution allowance.

Independent29 source/driver fakes PASS: creation/readonly argv, expired and128live
identity cleanup, clipped socket cleanup, original request/CLI/onboarding guards,
real timer owner/liveness refusal and10driver outcomes including combined native
timeout+copyfailure. All source/driver hashes match committedc3f, compile, c1support
archive exact, wire provenance exact; classify/admit/parser/HEAD/response ASTs
unchanged from first freeze. New Native0readiness raw Git bytes/commands all0,
installed exact81/runtime origin/native0/rm0 verified. No native replay by reviewer.

Manager-authorized ONE nonfiring1h public timer added only in fresh phase, known
PID/birth/original owner captured, normal helper finalizer must remove it before
cold resume. No second timer/native turn. Evidence claims now separate unit raw
bytes/prior receiver feasibility from this current actual common-path exact
provider payload; no unobserved common raw-buffer capture claimed. Real timer
stopping is now an explicit required assertion rather than empty-record inference.

Clearance ONLY manager's single conditional TWOviews/ONEUSER+ONEknownTITLE/two
model calls/onefreshtimer case, actual installed/public Core methods without
registry/native-fact patches. Image456eb1/nativecfb9/c1source/wheel11a44981files;
driver9bd50bb3/controllerfde0c3fd/probe3d468e3a/wirebb1cec11. Work85+cleanup5 total90,
audit103/exec115. Ordinary private consent/default mode positive screen required;
no new permission setting, no hostnative/client/state/paid inference. Preserve all
HTTP/raw/metadata/trace/exits/copy-before-rm and truthful forced/known cleanup.
Stop any outcome, no automatic retry/model/view/budget increase. Basic import
inactivity remains open; no import-success/capability/whole task acceptance.

## Failed actual case qualified:2c34751

Independent offline assessment verifies11 raw SHA/Git entries, exact cleared
controller/driver/image/wheel81 provenance,14 screens and copied trace audit.
Actual last screen matches retained manual empty composer at3.273809s. Controller
then raises GitHarnessError('target has no registration file'); actual read_registration
wraps FileNotFoundError, and frozen controller wait_empty omits that type. The
separate repro-publication.py executes exactc3 controller wait against a real
missing temporary registration and reproduces the escaped cause (no native).
The source preflight fakes/review missed startup publication waiting; this gap is
recorded rather than treating the result as product initialization failure.

No registered owner/public probe view was observed (views[]/CLI[]). Timer/message/
reply/sync/resume/clear not reached. Provider requests0/rejections[]/HTTP[]/proxy[].
Forced cleanup0.573170s/knownremaining[], copy0 BEFORE rm0 verified in command
records. This is not normal native/helper/Core finalization or worker stop proof.
The separate accidental invocation without --execute-native is stage-only0attempts/
rm0, not an additional native run or a relabeled result.

Do not conclude that product init succeeded or failed: fixture abort at3.27s was
before the15s product init window elapsed. Native sessions/Core proof snapshots
were not captured and remain unavailable after removal; do not reconstruct them.
Original failed status/raw preserved, no native replay by reviewer.

Next source-only correction should boundedly wait for exact unpublished startup
registration and a known dead predecessor during cold startup; corrupt/mismatched/
unknown-owner records must not fabricate readiness or hide real failures. Add
missing-then-ready/corrupt/dead-predecessor fakes. Bounded read-only selected proof
and known-PID native metadata snapshots can explain actual startup observations;
no broad tracing framework, credential reads, authority changes or product
registration guess is justified. Return new exact freeze for separate review and
manager coordination before any further execution. Same finite scope, no automatic
retry. Basic import/capabilities/task acceptance remain open; reviewer native0.

## Publication-wait exact preflight accepted:27fa263/readinessc6cd6fb

The startup fixture error is corrected narrowly: unpublished selected descriptor
or exact dead predecessor waits only with this pane's captured parent/birth,
current boot/harness/requested SID/predecessor digest and live descendant launch
child. Corrupt/foreign/malformed/dead/unknown evidence is fatal. Pending permits
waiting only; readiness still requires actual public probe/current owner-to-pane
ancestry and exact socket/pane. No registration or ProbeResult is synthesized.
15s init/12s empty cap remains; work85/cleanup<=5 absolute90/audit103/exec115.
Early-failure cleanup now also stops at began+5, retaining truthful uncertainty.

Bounded read-only diagnostics select this target's descriptor/owners/launch and
known-PID native session files only, plus directory stat/PID birth facts. Each
opened regular canonical file records at most64KiB raw/base64/SHA/inode/UID/mode.
Missing is recorded as an observation, not inactivity; bad/incomplete capture
fails. No auth/config/key store or process/directory census. Raw per-file captures
are observations, not atomic multi-file snapshots or admission authority. Cleanup
captures pane text/dead status before signals within remaining budget.

Independent44 source/driver checks PASS. Additional reviewer exact frozen wait
check uses real temporary descriptor publication and synthetic unit owner/view:
missing pending -> one0.15s sleep -> published view, no readiness before publication.
Native facts are fake unit values only, no native subprocess. Existing failure
repro remains frozen atc3 and raw2c34751 unchanged. All resource SHA/Git/compile,
source support archive and new Native0readiness raw Git/commands0/runtime81/rm0
verified. Controller02c51f2d, provider3d46/driver9bd50/wirebb1c unchanged.

No further preflight defect found. Clearance ONLY manager's NEW single conditional
same TWOCoreviews/ONEUSER+ONEknownTITLE=2model calls/ONEfreshnonfiring1htimer case,
actualpublicsourcec1/wheel11a449/image456/privateLinuxARM/mocks/audit-denials.
85work+<=5cleanup TOTAL90/audit103/exec115; no newpermissionmode/hostnative/paid
inference. Return ANY outcome/raw/capture omissions/exits/timer/copy-before-rm
truthfully. No automatic retry, model/view/budget increase, product/capability/
whole-task/import-success claim. Prior failure init outcome remains unknown;
reviewer native/Docker0. Basic import inactivity still required and OPEN.

## Minimal membership delta cleared:7aee3b4/readinessda1db7f

Reviewed only the controller guard delta from accepted27fa263: runtime-text helper
PID must already be in the observed owned-tree map with the exact captured birth
before track can add/refresh it. Unobserved PID/null birth cannot widen cleanup.
Owner-to-pane proof and all existing public observations/input/waits stay intact.
Independent two focused regressions (foreign birth400/null) PASS; previous full
preflight/fakes remain applicable. No broad recheck/native campaign.

Changed controller matches committed7aee3b4, compiles, SHAb1b35c22. Native0 readiness
raw Git bytes/commands0/runtime81/rm0 verified; runtime/sourcec1/wheel11a449/image456/
driver9bd50/probe3d46/wirebb1c/support archive unchanged. Readiness attempts0 and
executor's unstarted second-case record preserved; no native execution by reviewer.

Exact delta accepted for the SAME existing manager-conditional ONEcase scope:
2Coreviews/1USER+1knownTITLE=2model calls/ONEfresh1htimer/85work+<=5cleanup total90/
103audit/115exec. Priorfaaf8 source snapshot preserved but superseded for actual
execution by this new controller. No product/scope/budget/protocol/authority change,
no retry or capability/task/import acceptance. Return any actual raw outcome with
truthful capture/cleanup and copy-before-rm. Basic import inactivity remains OPEN.

## Second actual case qualified failed:3367e78

Independent12 raw SHA/Git entries, exactb1b35 cleared controller,30screens,
31selectedmetadata rows, copied trace audit and actual copy0 BEFORE rm0 verified.
Registration succeeded with relevant-lizard-1xa3/SID7d749393-44f1-4b62-9210-
1407b9093b9f. Fifteen ACTUAL public views report availabletrue/statusunknown/
safe_terminalfalse/reason owned input cannot compare exactly. The final exception
is bounded empty-input wait timeout, not unpublished registration. Cached
startup_pending_error is only an earlier transient; no repetition of first cause.

Raw descriptor/owners and nativePID83 record decode with matching SHA; same SID,
idle interactive/cli2.1.295, observed birth agreement, both native directories
UID0/mode0700. launch intent is absent after successful init. This qualifies
selected registration/native association, not safe terminal input or completion.
The source reason identifies capture_visible returning None; individual capture
subguards remain unresolved. Offline real match_visible accepts last3 external
saved frames/cursor, but these are not the two internal frames/geometry sampled
inside each public probe. Do not infer any one internal predicate passed/failed
or eliminate its final matcher solely from external screen agreement.

No timer/check/message/reply/resume/clear reached (CLI[]); provider0/rejections[]/
HTTP[]/proxy[]. Pre-cleanup pane still alive; no normal Core/native/helper exit
status. Forced cleanup0.468714s/knownremaining[], not normal finalizer/timer proof.
Prior first failure2c34751 remains unchanged; basic import inactivity still OPEN.

Accept these only as qualified failed evidence. Source/raw or private literal
Python/OS narrowing can isolate the presentation stage without another native
client, positive fact fabrication, guard relaxation, timeout increase or expanded
observer campaign. No causal/product fix is approved from this result alone.
No further native execution/capability/whole-task acceptance. Reviewer native0.
