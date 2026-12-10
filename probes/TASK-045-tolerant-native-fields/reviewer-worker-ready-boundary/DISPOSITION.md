# Independent read-only worker-ready boundary disposition

Conclusion: a minimal final nonwaiting readiness observation has NO CONTRACT
BLOCKER under existing FEATURE-004R3 bounded-checks/verified-initialization
contract. It is eligible as a product bugfix, subject to exact implementation
review and focused controls. It is not proof of the historical483560 cause.
No product change or implementation acceptance is made in this assessment.

Independent submitted-control snapshot run7P/0.33s,0failures/errors/skips,
one harmless unregistered unit-mark warning from external probe collection.
Original peer source/evidence unchanged. Strictly timely case: parent last read
starting at14.99, actual worker/lock/proof/record/atomicready publication14.995,
all existing parent validation guards independently passed, parent wakes15.001
and current while-condition raises worker_start_timeout without rereading ready,
then terminates child. This establishes a lost already-published valid ready,
not merely the initial15.01 late-publication control. Actual hosted child stage/
publication time remains unavailable. No parent-held mutation-lock self-deadlock
is present in this inspected sequence; external historical contention unproved.

Contract basis: current FEATURE-004R3 requires background success only AFTER
successful initialization and bounded checks/shutdown. FEATURE-001R1 defines15s
per transport operation and timeout/uncertain5, success for acquired lease and
published record. Neither defines a strict ready-publication timestamp cutoff.
FEATURE-004R4 created_at is process birth, explicitly not record creation time.
Current ready/proof/record protocol has no authoritative readiness timestamp;
current parent already validates after reading ready without a deadline recheck
before success. A strict 'published before deadline only' guarantee cannot be
derived from these files or enforced by reordering one time check.

Smallest legitimate scope: keep original deadline calculation; inspect the
existing bootstrap on the final parent observation even if scheduler wake is
at/after deadline; apply EVERY existing ready validation (running lease, original
owner/current enrollment, exact record, fingerprint, child PID or validated
duplicate). If still starting/unready at expired deadline, return SAME timeout5
without another sleep/polling interval. Preserve child exit handling, malformed/
unverifiable proof rejection, no adopted/reselected owner, exception cleanup and
duplicate behavior. No new grace duration, deadline reset/extension, timestamp,
protocol or child initialization shortcut, input/timer/admission retry, Native run.
Final validation must not publish or manufacture readiness or create new work.

Important limit: a final nonwaiting read may ALSO see valid ready published just
AFTER deadline (for example existing15.01 control), because there is no trusted
publication time. This is compatible with bounded observation/verified-result
semantics, but it MUST be recorded honestly. Do not describe the change as
accepting ONLY predeadline publication or preserving a strict publication cutoff.
If a strict cutoff is intended instead, that is an unresolved additional contract
requirement and cannot be achieved by this proposed reorder under the explicit
no-new-timestamp/protocol scope. No such strict requirement is in supplied R3/R1.

Required focused evidence for an implementation: actual timely14.995 ready /
late parent wake succeeds with original proof validation; late-already-ready
case explicitly documents result; still-starting at/after deadline immediately
times out without extra wait; malformed/owner/record/fingerprint/lease/PID or
duplicate errors and exact cleanup remain failures. Reuse existing controls/test
homes, do not invent full-suite/Native/historical-cause evidence.

All440 current frozen source/CI bytes and LICENSE independently unchanged.
Evidence: submitted-control-snapshot.py, controls.xml/log, control-results.json,
verification.json. No product edits, new dependencies, Native or CI actions.
