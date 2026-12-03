# TASK-028 R1: imported failure entrypoint now projects before cleanup

Reviewer072631ae returned b5ae2dac because import_controller.main is a separate
entrypoint and did not call the inherited failed-case projector. The prior
ordinary/Channels source and273/274 controls missed this concrete imported
route. R1 was confirmed; the original finding/reproducer and b5 history remain.
The b5 source was not accepted or executed as a new Native validation.

The correction adds only `suppress` and the same optional
`scenario.project_failed_metadata()` call after the imported failure state is
saved, before its existing cleanup. Successful imported main does not call the
projector. Projection failure cannot replace the primary failure result/report
or suppress cleanup. No runtime, Native query/input, scope, budget, workflow,
identity cache rule, file read bound or publication/composer guard changes.

Three regression cases execute the **actual imported main** with an ordinary
fake scenario: normal failed projection, projection raising OSError, and success.
They verify run->project->cleanup versus run->cleanup, original failure/exit1,
primary exception identity active in the handler and unchanged cause/report,
zero filesystem reads without a Native PID, explicit unavailable flags and
retained cached frame. The failure counter separately reproduces the original
missing call using frozen b5 Python source and the reviewer's unchanged original
reproducer. The corrected [counter](check_claude_import_projection_correction.py)
runs actual current main, refuses all open calls, and retains the closed frame
and zero-read metadata flags before cleanup. Two after JSONs are byte-identical.
No Native client or terminal input was used.

Whole-source verification now includes **four** complete module ASTs: ordinary,
imported, Channels and runner. Removing only the approved optional projection
operations restores accepted e4. All mandatory calls/guards/oracles, current
MacClaude3/1375/job30/Linux110, runtime/capsules/support/pins remain unchanged.

277 focused PASS1.48s. Final full **4310PASS/18NativeDeselected/61warnings/90.67%**
branch-measured coverage125.93s. Ruff/format9/workflow lint/requirement map PASS.
An earlier full attempt4309PASS/1FAIL136.97s and subsequent targeted/single runs
hit the unchanged ordinary fake-tmux Python wrapper's original1-second timeout.
Both relevant source files were unchanged. An auxiliary ordinary control with
5-second control-only cap completed literal Unicode stdin/argv round trips in
1.607s and0.309s; this is timing evidence, not a root-cause attribution. No test
or product timeout was edited. The complete final suite passed unchanged.
All failure logs/hashes remain in the verification record.

[Before/after observations](claude-targeted-r1-observation.json), updated
[whole-source controls](claude-targeted-source-controls.json) and
[verification](claude-targeted-verification.json) support this correction.
The prior e4 actual45dd/aa357 remains3FAIL261.42s with unknown physical cause;
source projection is not a Native acknowledgement or product fix. Return to
original reviewer/1 before any manager-selected actual. No new Native run,
accepted-component replay, push/dispatch, source archive or release. TASK028
WORK/TASK016 held/cycle actual blocked by Claude/root LICENSE and peer work kept.
