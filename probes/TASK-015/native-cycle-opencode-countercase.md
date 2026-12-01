# TASK-015 instrumented startup and uninstrumented countercase

Single authorized OC-only diagnostic frozen4d877f2b/390inputs/111wheeld817/
image50eda completes OBSERVED, not a route/cycle/newturn pass. Existing read-only
recorder shows actual PID221/nested cwd, current session route and matching root
info with no parentID. Public actual current registration/probe IDLE succeeds.
No console errors, Main/AUX/GET/requests/rejections0. Forced diagnostic close and
private service stop0; runtime unchanged. Full audit 358146bytes,
driver 9.699727s, export0/remove0/actualabsence verified in
native-opencode-startup-observation/.

This differs from r6 in both a two-message fixture source (versus actual Claude
four-event source) and the added observer. Do not claim a fixed init cause,
observer non-interference, uninstrumented pass or completed receiving turn.

The accepted byte-identical observer only polls SDK cache/route metadata and wraps
console.error. Pinned primary [SDK data layer](https://raw.githubusercontent.com/anomalyco/opencode/0fd7e2829449b052abf0078666669302923d77af/packages/client/src/solid/data.ts)
implements session.get as a store lookup, with explicit sync a separate method.
[TUI data exposure](https://raw.githubusercontent.com/anomalyco/opencode/0fd7e2829449b052abf0078666669302923d77af/packages/tui/src/context/data.tsx)
spreads that native data layer. This supports read-only cache observation, not
proof that plugin ordering/timing cannot affect startup; no warming/polling fix
or native getter side-effect is inferred.

Minimal next countercase: SAME zero-Main fixture/Core OpenCode startup without
the recorder. Make existing method's observer installation optional/defaultoff;
mark presence explicitly in report. No new flag/node/framework/mode/configuration
or product change. Old instrumented implementation remains reproducible in Git
ce8d8de7; optional true branch retains exact byte-copy for controls. All existing
identity/probe/provider/isolation/bounds/view+service/container cleanup apply.
If registration succeeds, fixture-source versus actual handoff remains unresolved;
if it fails, instrumented difference remains an observation, not a causal fix.
No full-cycle or accepted source/Claude TUI replay, no user/model request.

124focused/owning controls PASS0.68s/Ruffformat2 verify both observer-presence
branches and one actual intercepted OpenCode-only launch. Current390manifest
7b6397e7c6dcd102e9c0010b0c3634cd65d3120cf79bac2a2ad55d90471ce0f5;111runtime/wheel/image/budgets unchanged.
Original review of this two-branch countercase/qualified result precedes ONE
uninstrumented observation. No further Native execution yet.

## Independent qualified observation/countercase review — reviewer/1

Qualified SOURCE2c757f0733aeddd8fea0e96a1d3e79ece5ae2d7f PASS. Independent
124controlsPASS1.26s/Ruffformat2 in /tmp/task015-review-2c757f07/works. Same earlier
cycle protocol/controller + Claude metadata/composer command.
[Independent controls](review-native-cycle-opencode-countercase-controls.log). Native0.

All7 observation rawitems/symlink bytes exact2c757f07; full LF-complete358146-byte
audit passes,9.699727s driver/serviceStop0/export0/remove0 and actual Docker
absence verified. Instrumented observer PID221/nested cwd, current session route
and matching root info without parentID, actual public registration/idle, zero
errors/Main/AUX/GET/provider requests/rejections and explicit forced diagnostic
closure verified from retained report/source. This accepts bounded instrumented
startup observation only, not a completed source handoff, new turn or exported
suffix. Two-message fixture versus r6 actual Claude four events AND recorder
addition remain separate differences; missing-init cause is unproved.

Independently checked the two pinned primary source URLs above: client data.ts
get(sessionID) returns cached session info, and the TUI spreads that session
interface (separate title methods do not replace get). This supports no explicit
sync/warming call by the recorder; it does not establish timing/plugin-order
non-interference or explain the instrumented success.

Correction only makes existing recorder install optional/defaultFalse and reports
its presence. The default diagnostic entry invokes it without observer, creates
no observer plugin/TASK013 observer environment, and retains the same single
OpenCode Core run/fixture seed/zero-user-input/provider/current-owner/cleanup
path. Explicit True still copies byte-identical observer for source controls.
No new flag/node/native mode/product change or extra TUI. Both branches' actual
launch interception/observer presence tests pass. No blocking source issue found.

All390 frozen inputs match committed2c757f07, manifest
7b6397e7c6dcd102e9c0010b0c3634cd65d3120cf79bac2a2ad55d90471ce0f5.
Runtime111/wheel/image/view/request/time budgets unchanged. ONE uninstrumented
countercase ready for coordination under existing in-container source/package
parity, isolation/audit/view+service/container cleanup. Success would still leave
fixture-versus-actual-Claude source difference unresolved; failure would not
prove a causal observer fix. No full-cycle repeat/new pair/gate or TASK-015/
hosted/release acceptance. Earlier failures/evidence/qualifications preserved.
