# TASK-039 independent evidence acceptance

Reviewer/1. Accepted investigation probe/evidence e8d05975, submissione8284be6;
all four criteria verified. This accepts findings, not a runtime or oracle change.

Independent replay from works/: uv run --locked python
../probes/TASK-039/owner_order.py. All five actual ordinary controls reproduce
executor output byte-for-byte; [original reviewer output](reviewer-owner-order.jsonl).
Stderr is empty. Existing register/CLI/worker publication/lease/SIGTERM/TimerRuntime
initialize and actual tick/check_owner/finish execute. Only run-loop scheduling
is replaced by stdin gating, with ordinary captured owner processes and isolated
HOME/state/workspace. No native/SessionEnd hook or polling-loop behavior is proven.

| Case | Worker result | Important observed boundary |
| --- | --- | --- |
| clean stop, owner live |0|captured stop before gated tick |
| original owner ended, stop first |0|owner exit0 observed before captured stop |
| original owner ended, check first |6/owner_changed|tick released after actual owner exit |
| live replacement |6/owner_changed|stale captured stop refused6; successor preserved |
| missing local owner proof |6/owner_changed|captured stop refused6; original remains live |

All cases remove worker records, preserve registration and deliver nothing.
Captured PID/birth/agent identity and event ordering are checked; all owned children
are reaped. Replacement/unverified6 is a required refusal, not cleanup success.
The actual CI timer status6 does not establish which demonstrated mechanism ran.
No retrospective error category, hook ordering or native cause is inferred.

44 existing shutdown/timer tests independently pass in4.04s; [raw log](reviewer-focused.log).
Ruff check/format pass. Probe bytes match e8d05975. Initial15s stop-argument output
is preserved and equals final DEFAULTS.stop_timeout5s output; product budgets were
not edited/increased. No new test expiry, elapsed assertion, sleep ordering or
retry. Entire works/.github remains byte-identical to frozen5814ae29. Dependencies
TASK-032/038 accepted and owner LICENSE fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341 preserved.

## Requirement trace and concrete fixture alternative

Current FEATURE-004 R3 requires exit on registration removal/owner change and
resource release; R4 verified worker identity and graceful/confirmed termination.
FEATURE-002 R5 requires safe original-worker stop and refusal of stale cleanup.
FEATURE-008 R1 requires captured original receipt for final sync/stop, even after
sync failure; its R2 End evidence records timer stopped without assigning exit0.
FEATURE-001 R3 assigns6 to conflict. No current product requirement found makes
original-worker exit0 mandatory after native End. CHANGE-011 owner-approved parity
requires same functional cleanup; it does not explicitly assign worker status0.

Zero-only is an existing accepted fixture oracle/historical TASK-028 observation.
TASK-031 AC2 and TASK-038 AC2 explicitly preserved it for their narrow changes;
they do not independently create a universal runtime zero-on-owner-death contract.
The demonstrated stop/check ordering can therefore explain a stronger fixture
assumption without authorizing a runtime redesign or treating all6 as success.

Concrete test-only candidate is0or6 in the exact controlled Darwin End case,
conditional on ALL later functional proof: known original PID/birth event and
flags, native0, timer alive before End then absent/no records, unchanged descriptor,
actual automatic unsynced End-history append/prefix/cursors and successful manual
no-op without native/history mutation, no forced fixture/worker cleanup. Permit
history(native) to execute and retain validate_automatic after observing status;
keep other helper contexts/default strict and reject signals/other statuses.
Retain actual signed status and never label6 original_worker_exit_zero=True.
All unknown/replacement/identity negative controls remain refusing. This verifies
required outcomes; it does not prove why6 occurred. No such change is implemented
by this task or acceptance. Manager subsequently reports owner approved this exact
fixture-only alternative ('Да, поправить только тест'); next narrow task and
independent implementation review remain separate.

## OpenCode disposition

Reused accepted TASK-032 independent actual tracer/root0/7/descendant evidence;
no duplicate healthy-tracer replay. Current family controller marker follows its
finally cleanup and report/transcript writes, but precedes print/SystemExit.
Both passed and failed/forced paths reach it. It proves neither process/tracer/
outer capture/test completion nor a blocking function. Current traced capture
still waits for strace root and retains full destination auditing; no change is
justified by controller-return alone.

The proposed minimal next observation is actual closed result, forced_tui,
forced_server and existing tui_exit/server_exit at that SAME incomplete marker.
It resolves whether the marker followed a passed/natural or failed/forced branch,
without new report route, PID census, monitor, deadline, audit/lifetime change or
hang-fix claim. Use a closed result enum, bool flags and signed integer-or-unknown
exits; retain incomplete/non-success semantics and normal final replacement.
This is a source-supported diagnostic proposal, not authorization to implement.

No native client, Docker, inference, CI/push, runtime/workflow/dependency/oracle
edit by reviewer. Prior evidence and all causal limits retained. TASK-033 remains
incomplete0/3; no support/stability/new successful CI claim.
