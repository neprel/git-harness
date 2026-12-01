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
