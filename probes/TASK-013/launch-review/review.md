# TASK-013 exact launch / managed connection assessment

Reviewer/1, 2026-11-28. Exact product
`7d1cf41b4a8bfb70c8ea1dcb4ecbff038dfa1a60`, docs-only `a3ff2f2`, evidence `1c590d4`.
**Qualified component verified; no correction requested. TASK-013 remains incomplete.**

## Source/interface review

Reviewed owner-approved LaunchRequest.registration_path and common caller plus
OpenCode owning-package transport, preparation, public launch wiring and managed
connection delta. Canonical target remains distinct from cwd. Private selection
uses existing LaunchPlan.environment copy and declared identity_environment so
inherited selection is stripped before a fresh launch. Parent environment is
unchanged. Prepare consumes canonical FILE without completion, rejects malformed
provided input without default fallback, and uses ordinary configured lookup when
private context is absent. No new public option/environment alias or persisted
schema. Existing Core launch.json/native-owner checks remain in their applicable
phases; no new prepare-time predecessor/authority gate for empty targets.

Ordinary tests distinguish two files with same cwd, default/custom/non-JSON FILE,
manual-native lookup, invalid context, inherited stripping, copy semantics,
platform gates and saved --session argument. These are source/portable results;
only one explicit-file first-start case is independently native-verified here.

Previously reviewed10f4145 creates new runtime0700 before nested launch lease,
without chmodding existing directories. Managed native_client reads connection
info only from the captured backend's own profile after PID/birth/UID checks,
validating private bounded file PID/URL/version/password. No caller-profile or
caller-auth fallback in managed mode. Ordinary stdio uses captured native backend
environment. Credentials remain in native file/client memory; no record or public
wire change, broker or new auth mechanism.

Pinned primary upstream profile/connection semantics support this compatibility:
[global roots](https://raw.githubusercontent.com/anomalyco/opencode/0fd7e2829449b052abf0078666669302923d77af/packages/util/src/global-roots.ts),
[service configuration](https://raw.githubusercontent.com/anomalyco/opencode/0fd7e2829449b052abf0078666669302923d77af/packages/cli/src/services/service-config.ts),
and repository's exact pinned client Service.Info/server-process source. Native
profile state/filename are native conventions, separate from configurable Git
Harness DIR/FILE. No user credential store or unrelated profile is inspected.

## One unchanged installed native replay

From works/:

```
uv run --locked python ../probes/TASK-013/run-native-probe.py native-managed-launch.py launch-review/native
```

Exact script74535940.../unchanged driver/image51c96ebc...; old23e4660 provisioning
base plus7d1cf41 overlay are explicitly separate. Embedded source archive equals
git archive and all56 wheel Python/TS files match commit. Docs-only delta changes
no runtime/test/workflow bytes. [Source verification](source-verification.json).
Actual pinned OpenCode2.0.23/LinuxARM/binary371820cf.../lock pass.

Installed-I public config, preview and run use the real managed default service.
Preview creates no registration/runtime. Rendered prompt/input-echo gating is
fixture-only. Actual Core launcher child is native TUI; its own helper enrolls
exact one.json in the intended cwd. Conflicting inherited private target is
replaced; default registration is not created. Public check returns0/available.
Core/TUI normal exit0; backend survives view exit and native service stop exits0.
Two fixed local provider calls, no paid inference/rejections. Fresh child syscall
positive control, IPv4/IPv6/DNS denial, full metadata-only destination audit,
loopback-port observation and container removal pass. No host mounts/network;
finite resource bounds. [Native report](native/report.json),
[controller](native/controller.json), [driver](native/driver.json),
[commands](native/commands.json). Native slot is released.

Causal comparison verified statically: control10f4145 and fixed7d1cf41 embed the
SAME gated controller SHAe668d1e2...; only runtime wheel-source delta is witness.py.
Prior gated control check5 versus fixed check0 is not conflated with earlier input-
readiness/runtime-permission failures. All ungated, duplicate and reconstructed
controls remain qualified at their exact revision; no failure is relabeled.
No native generated password value is recorded in review evidence.

## Portable checks and limits

Exact git archive `/tmp/git-harness-review-TASK-013-launch`, macOS CPython3.13:
**1496 pass**, one deliberate native deselection,8 warnings, actual branch
**85.31914894%**. [Full log](full-portable.log), [coverage](coverage.json).
Ruff/format pass (130 files). Executor1496 Linux/build/29 distribution/sdist reports
inspected as executor evidence, not independent reruns. Actual native Linux and
56 exact installed-wheel sources independently verified above.

This verifies canonical-selection/managed connection source and demonstrated
one-file first-start case. Native two-file same-cwd/default/custom directory/
saved resume and history integration remain their required separate checks;
macOS/all-route/full TASK-013/018 acceptance is not granted. No new native campaign
or owner requirement is introduced. All checks/container ended; no product/spec
edit/task move. AGENTS.md/LICENSE and peer changes preserved.
[Summary](verification.json).

## Normal saved resume: independent source assessment

Requested by manager/1 and developer/1; proposal
`../launch/normal-resume-source.md`. Current qualified source1fad4b6/a184b55.
No product/spec edit, native run, or resume acceptance in this assessment.

Result: the proposed narrow activity correction is consistent with existing
FEATURE-002 R4, FEATURE-005 R5, FEATURE-009 R1/R2 and CHANGE-004 D4. It combines
positive original-view death with an independent fresh query of the same live
captured backend; it is not view-death/revocation alone as writer proof. No new
persistence/interface requirement or changed activation-verification result is
needed. The observed saved-resume unknown5 remains until correction verification.

The native API basis is concrete: pinned protocol groups/session.ts documents
session.active as foreground Session drains owned by this OpenCode process,
with absent sessions inactive. The native server handler maps session.active to
running entries. Existing Client.busy checks health PID/version, exact SID/cwd,
that active map and health again. WitnessAdapter separately rechecks captured
backend PID/birth liveness after the call. Those are already the bounded native
activity semantics used for busy and live-revoked probes. For this same backend,
adding exact original-view PID/birth positively dead as the alternative to a
positively revoked live view removes an unnecessary socket proof from an exited
process. It does not assert that one API inventories every external client or
that a dead backend rules out a restarted writer in another process.

Minimum source correction boundary:

- Keep boot/namespace/SID/cwd and exact captured backend/profile checks first.
- Fresh running drain remains BUSY/available true even with a dead old view.
- Only a successful inactive result for that same still-live captured backend
  plus process_alive(original key.process) is exactly False permits offline/
  unavailable. Do not use falsiness (which would include unknown) or endpoint
  absence. Retain existing total deadline and post-query identity validation.
- An unknown original-view process remains unknown. A live view with missing or
  uncertain witness still remains unknown; existing CURRENT/REVOKED paths retain
  their meanings. Do not change verify_activation or manufacture a binding state.
- Leave backend-dead/restarted-origin behavior out of this correction. Shared
  launch continues to verify every distinct retained source, local live owners,
  exact launch handoff, current descriptor/history pin and pre-spawn checks.

No requirement for a new writer registry, arbitrary-client census or a native
lease is introduced by this source assessment. Such a redesign would be outside
this scoped correction. A time-of-check observation is not a guarantee against
future native input; preserve the existing repeated guards instead of claiming
that the Core target lock freezes the native API.

Focused verification should cover idle/busy crossed with dead/unknown/live view,
actual ended OS process and PID/birth semantics, live endpoint-loss preservation,
wrong backend/profile and backend change during the query. Existing revoked/
CURRENT checks and all retained-source launch guard tests must remain intact.
Then the coordinated single native saved-resume proof must demonstrate normal
first exit/backend alive, read-only preview without mutation/spawn, actual same
SID loading previous context, fresh Core activation/label, one subsequent fixed
turn, stale callback refusal and normal exits/service stop/audit/provider counts.
An SID-only successful invocation is insufficient: native --session may create
missing history on first prompt. Cold recovery/import/write/Mac/fullTASK013 are
not accepted by that narrow proof.

Sources inspected: exact existing api.py/witness.py/launch.py/activation.py,
local pinned0fd7e282 protocol/groups/session.ts lines273-280 and
server/handlers/session.ts lines182-186, and the prior launch-case observation.
These native files belong to the existing selected-source evidence. No new
native campaign or new owner policy is needed for this existing-behavior
correction; substantial cold-origin proposal remains a separate owner decision.
All reviewer source checks ended; native slot clear.

## Normal saved resume: focused correction verification

Exact product `3a86674a10825723d3feefa5687223c4cc1df582` independently assessed
from isolated git archive; no correction requested. The seven-line addition
follows fresh same-backend SID/cwd/activity validation, post-query backend
PID/birth recheck and busy-first return. Only `process_alive(key.process) is False`
and remaining budget allow the new offline result. Unknown/live witness paths
and verify_activation remain unchanged. No backend-origin, persistence or
CHANGE-006 implementation is introduced by this correction.

357 independent macOS Python3.13 focused checks pass in17.29s. Command from exact
snapshot works/: `uv run --locked --python 3.13 pytest tests/unit/test_opencode_witness.py tests/unit/test_opencode_api.py tests/unit/test_launch.py tests/unit/test_activation.py tests/integration/test_run_command.py tests/integration/test_launch_handoff.py --no-cov -q`.
Changed witness source/test pass Ruff and format. Existing live endpoint-loss,
CURRENT/REVOKED, send, handoff, duplicate-launch and all-retained guard cases in
the selection pass. New matrix uses an actually exited child and actual process
birth comparison; backend-exit during query and exhausted deadline remain unknown.

Independently repeated immutablea184 control with only the changed witness test
overlaid, explicit oldsrc PYTHONPATH and pre-pytest import-origin assertion:
[Full old control](normal-resume-old-control.log) has exactly2 expected failures
(dead/reused original view + inactive backend incorrectly unknown),8 preservation
passes in1.22s. Both those cases pass in corrected source; busy/unknown/live and
backend-change/deadline controls are preserved. No native source edits or mock
replacement of the new branch itself were used.

This verifies the focused activity correction only. No new native/full/Linux/
build campaign ran. The already-coordinated single actual same-SID saved-resume
oracle remains needed before a resume support claim: loaded previous context,
new turn/fresh activation/label, stale callback refusal and normal lifecycle.
TASK-013 remains assigned/incomplete; CHANGE-006 is separately owner-approved,
not implemented/accepted by this check. Reviewer checks ended/native slot clear;
no product/spec edits and AGENTS.md/LICENSE/peer changes preserved.

## Saved-resume controller preflight after two fixture failures

Developer requested source/type/flow inspection before another bounded repeat.
Controller inspected SHA256
`47803253cc10c90049eb38aa705ea22b20ac78059d75de1ef06fc274fdcfa620`.
This is a preflight only, not native execution or resume acceptance.

No further definite assertion/API type error identified. Verified against exact
3a86674 imports that ActivationKey has `token`, EnrollmentRequest/state and
EventKind/Role names exist, stop_workers accepts expected_enrollment/adapters,
and Client.export accepts the cursor used. Compiled source in memory without
executing it. The earlier `view_token` attribute is absent. Inspected remaining
message/export prefix checks, timer schedule/start/read/stop and stale cleanup
against product signatures/behavior; first timer tick is one hour, not immediate.
The generated provider hook separately requires the resumed request to contain
both original and appended text, rather than treating rendered text alone as a
resume oracle. Exact old/new descriptor SID/label/token and view process checks
precede append; after append, exact original SID's official export must contain
the ordered old/new messages and preserved original prefix. Native status and
service cleanup remain bounded/unforced on success. Existing failure capsules
must stay preserved and cannot establish new-turn/stale-cleanup success.

The corrected readiness uses actual session route plus old rendered context and
Build under the existing timeout, rather than home-screen placeholder. Its route
predicate currently accepts any session; subsequent same-SID descriptor and exact
SID exported appended-turn assertions prevent that alone from causing a false
resume pass. A direct matching SID route assertion would be clearer, but is not
a newly required product check or evidence of a product defect.

Source preflight does not guarantee a pass in the real native client. No timeout
relaxation, product change, extra campaign or inferred support. The already
coordinated bounded fixture repeat remains separate from CHANGE-006. All source
checks ended; reviewer holds no native slot.

## Qualified installed saved-resume evidence assessment (41b3bb0)

Exact product3a86674, docs2ffacab, evidence41b3bb0 assessed; no correction
requested to the qualified same-live-backend component. Prior independent357
focused tests/old control remain the product verification; no repeat suite,
build or independent native replay ran for this evidence assessment.

[Independent capsule/package provenance](normal-resume-provenance.json): all
three capsule archives equal exact3a86674 git archives, all archive/wheel/driver/
fixture statements are identical, and57 final installed runtime source hashes
match exact source and wheel bytes. Final wheel SHA
0dc764f9683e7888032e595270c131f670e2541f977e4f27ca8ea035fb00af8a.
Only controller changed: first-to-second replaces home-only readiness with actual
resumed route/old context/Build; second-to-final corrects view_token to token.
Final controller hash is exactly the preflighted47803253. No product, timeout
or native guard relaxation across retries. Both original failed records remain
qualified and preserved; neither proves appended turn or stale-cleanup success.

Inspected final controller/report, actual native case rows, provider context
boolean and driver records. Recorded successful oracle performs both public
Core.run invocations with normal exits0. After first view exit, exact original
process is dead and same managed backend remains alive; preview0 preserves
all target/runtime proof bytes. Second TUI loads sameSID and original text,
fresh label/token/native process; official export preserves old ordered prefix
and cursor while adding exactly one user/assistant turn. The deterministic
provider actually receives original and appended context (stored only as boolean).
Old enrollment verify remainsUNKNOWN. Real shared captured cleanup with old
binding refuses6 and preserves new one-hour timer plus descriptor/proof bytes;
manual current stop0 removes it. This is shared callback-guard evidence, not an
exited old helper executing again. Same backend alive after second exit;
official service-stop0, forced_tui false. Three provider requests/no rejections;
read/preview do not independently invoke inference. Existing pinned client/audit/
child-positive/external-denial controls, networknone/no mounts and container
removal are recorded. No paid inference in review.

README/configuration qualification matches this particular same captured live
backend case and keeps live/unknown endpoint loss and busy refusal. This closes
the previously observed dead-view/live-backend preview refusal for the tested
route; it does not imply missing-history restoration, cold/restarted backend,
public native writes, interrupted imports, macOS or fullTASK013/TASK018/routes.
Executor29distribution checks inspected, not independently rerun. No full-suite
claim added. TASK013 remains work/incomplete, CHANGE006 separate. Reviewer
checks ended/nativeclear; no product/spec edits; owner/peer changes preserved.
