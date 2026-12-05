# TASK-016 staged intent and timeout classification source review

Reviewer/1 accepts3fc89312b5d6e1f39f6c83bdd40d4b004a95e243 (evidence90c1963d)
at scoped source/focused level. This is not a Native timeout fix, reconstruction
of old078 caught fields or TASK-016 acceptance.
[Independent tests/counters/whole-source checks](staged-timeout-independent-review.json).

Three unit corrections target their intended boundaries. Successful committed
WAL read uses existingDEFAULT15 and retains DB/WAL byte equality. Exclusive WAL
read permits actual ordinary setup underDEFAULT15, then consumes the local Budget
clock at metadata entry to <=0.25s. Real SQLite sees the smaller positive remainder,
one metadata/connection is required, and the actual closed connection refuses a
subsequent query. Error5 and real elapsed<DEFAULT remain. No mocked SQLite or
product deadline reset. Deadline-recheck negative performs real HTTP with default
setup allowance, then advances the local clock past the actual deadline exactly
inside origin.recheck; one Budget and one recheck required. This corrects the
old negative that could fail earlier without exercising recheck. Other unit
functions, dedicated drip/expiry/owned-child termination cases remain exact.

Six old/current vectors each OS use controlled pre-phase latency and actual
ordinary CLI/HTTP/SQLite I/O. Current target boundaries are reached; old positive/
lock and earlier-negative gaps are demonstrated. Initial /var alias counter is
explicitly invalid as lock-budget proof; canonical final roots/delay assertions
are used and initial record is preserved. These models do not identify the
historical078 caught cause or list state.

Channels handlers optionally call the existing observe_timeout on ALREADY caught
exceptions. A failing observer is suppressed: original controller exception,
pre-cleanup save, capsule failed result and cleanup remain. The classifier adds
known private tmux -u/-N/-S/-f/devnull forms and exact currentPython -I -B six-arg
channel_controller.py parent shape; unknown inputs remain unknown. Existing
Core kind2 retained, new parent kind3/operation3, capsule caller4. Existing stdout
maxima alone extend kind2->3/caller3->4. Same five fields: command class, operation,
limit_ms, owned caller file/line. No raw argv/path/PID/session/output/traceback
export or new query/process/framework; original numeric quotas/16KiB remain.
Actual command bytes, subprocess deadlines and success/input/close oracles unchanged.

Six ordinary roots each OS exercise actual Renderer/Processes.capture boundaries
with normal/nonzero/stall outcomes, four actual handler success/optional-failure
controls and closed record_failure/stdout transport. Renderer stall classifies
kind1/capture2/limit2000ms; controlled parent stall kind3/operation3/limit1000ms.
Counter parent1s is not a new actual fixture bound. Unknown command/caller remains
null; normal/nonzero outcomes never become a timeout or passing acceptance.
All owned actors end. No actual new Native timeout payload exists yet, so these
codes do not retrospectively decode old078. Lastwait alone remains insufficient.

Immutable archive/fresh external uv locked copy: Mac360PASS20.10s; same read-only
snapshot in disposable --init/networknone/umask022 Linux image with accepted334e
runtime wheel offline/no-deps/uv locked no-sync:360PASS27.44s, zero skips.
Seven independent whole-source AST/scope controls pass: selected3unit functions,
optional handler imports/calls, classifier/caller enum, two stdout maxima and
parameter vectors only; all existing parameterized test bodies remain. Ruff7
modules and acceptance map pass. Runtime/source111, other deadlines/providers/
pins/workflows/specifications/dependencies and all other gates unchanged.

Focused tests use --no-cov; no full-project coverage claim. Reproduce six files
and two counters in executor README from frozen works/, passing exact078 cold/
missing baseline files where no Git history exists. No full-suite/build/Native/
help/version/inference/push/retry/dispatch/Release or reviewer product edit.
Current078 remains failed36ded0e3; all earlier histories/finalized collectors and
ownerLICENSEfac6b5d1 preserved. Exact required CI and workflow archives/owner
handoff remain open, TASK-016 WORK/unaccepted.
