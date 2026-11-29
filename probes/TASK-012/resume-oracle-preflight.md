# Exact test-only resumed screen correction

Prior ONE case1ffb3e9 remains overall failed. Retained resumed actual screen has
historical prompt plus two-space continuation indentation and exact fixed reply.
Unindented PAYLOAD substring is false; original exception is bare AssertionError
without a recorded line. Product/runtime bindings stay b89b6c1/wheel3079e68d/image456.

Only controller historical-screen oracle changes: exact full rendered payload
lines and full reply line, with known native history indentation. No strip/trim/
normalization of actual payload; same Unicode/multiline literal still delivered
and exact canonical event/prefix comparisons remain. Seven regressions use saved
actual resumed screen with original SHA-verified bundle; altered whitespace,
Unicode, payload and reply substrings refuse. All60 fixture tests pass; Ruff/format
pass. Driver, observer, probe, wire, product and support archive unchanged.
resume-oracle-bindings.json freezes exact current resource hashes. No new native
or container invocation; manager explicitly permits source/fake delta preflight
without another native-zero/full-product repeat for this unchanged binding.

Reproduce checks from works/:
uv run --locked pytest -q --no-cov ../probes/TASK-012/test_owned_native_source.py ../probes/TASK-012/test_owned_native_driver.py ../probes/TASK-012/test_owned_probe_observer.py

Manager conditional ONE coherent SAME case after original reviewer failure
qualification and exact delta clearance. Same two views/ONEUSER+ONEknownTITLE/
two fixed calls/ONE nonfiring fresh1h timer/85protocol+atmost5cleanupTOTAL90/
audit103/exec115. Purpose completes previously unreached clear/differentSID refusal
and normal resumed original-owner finalization, while keeping coherent fresh
history/timer and cold resume path. No extra UI/model/time, product change or
native-fact/result patch. Private unmounted Linux Docker/audit/denials/mocks,
HTTP/stages/partial exports before removal unchanged. Any outcome back to reviewer;
no automatic retry. No current execution before exact independent delta clearance.
R1 import/fullTASK-012/018/capabilities remain open.
