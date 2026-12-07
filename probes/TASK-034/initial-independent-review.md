# TASK-034 initial independent source review

Reviewer/1,2026-12-07. Preliminary only, not acceptance. Read task/current
snapshot/readiness requirements and existing Channels selection, Core invocation,
wait loop and failure projection. Failed TASK-033 candidate is preserved in
[its independent observation](../TASK-033/ci-47800092025-independent-review.json).
Manager explicitly confirms its cancellation; series remains0/3, no repeat.

Exact06d controller first core(check,--json) at866 expected0 and failed in core457
before timer/message. Public failure omits actual CLI result; cannot recover it
from current metadata flags. Missing optional procStart is permitted on Darwin,
so types_ok=false does not establish invalid metadata or historical cause.

Existing selected() validates saved target/owner/native SID/process identity and
endpoint syntax. It does not obtain a live availability probe. Registration or
selection observation therefore does not imply the later check must immediately
be idle/available. A correction still needs controlled legitimate initial/readiness
proof and strict result/status/identity/error handling, not a guessed pass.

Existing core() appends private argv/exit/stdout/stderr/time to cli before its
expected-exit assertion; data is available for a bounded closed projection.
Repeated readiness polls must not accumulate an unbounded private history or
project raw buffers. Existing wait pumps the PTY and checks native exit. No source
change is submitted yet; final review will verify those existing protections.
No experiment, native client, CI action, new framework or reviewer product edit.

## Separate minimal Linux diagnostic planning

Latest canceled Linux run passed four adapters, then stopped at first Antigravity;
inner stage remains unknown. Read existing workflow/report flow as requested:
CI206 finish trap already copies /tmp/native-acceptance.json before container
removal, including cancellation. run_native293–341 writes that report only after
pytest.main returns. Antigravity's controller keeps stage in memory and writes
controller.json only at1244 after completion; capsule copies after traced return.
Consequently a private controller-stage write alone is not recoverable in the
existing artifact during a wait. Manager/developer notified that any approved
minimum diagnostic must reach the same report path before a blocking stage and
remain incomplete/nonpassing; full final counts/oracles must stay unchanged.
Manager coordinates whether this belongs in034 or a separate task. No design,
framework, workflow, PID monitor or reviewer code change is implemented.

## Approved coherent diagnostic scope

Manager now includes the narrow report route in034: seed same --report as
INCOMPLETE before pytest; pass its private path only to test capsules/controllers
through explicit arguments, never native argv/environment. Fixed last-observed
phases cover the repeatedly incomplete Antigravity/OpenCode cases. Normal final
report/schema/counts overwrite the stub. Review will verify recoverability,
nonpass partial state, closed fields and unchanged functional oracles, without
new artifact/workflow/timer/monitor/framework.

Read initial Mac diff: wait_ready pins original descriptor and selected native
before/after each Core check; validates identity and exit/availability/status
combinations, waits for idle through existing PTY-pumping wait, and fails owner
changes/unexpected errors. Consecutive identical check records replace only the
last private entry. Existing bounded observe_cli projection retains actual exit
and closed check/error enums. No initial source objection; tests and coherent
report-path implementation await formal independent verification.
