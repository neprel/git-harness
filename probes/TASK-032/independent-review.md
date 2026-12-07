# TASK-032 independent acceptance

Reviewer/1,2026-12-07. **Accepted** source `f25a2bf2`, submission `9211200e`;
all five acceptance criteria satisfied. TASK-030/031 dependencies are done.
No blocking defect or specification conflict remains.

Read complete source/test diff, relevant current R6/R7 requirements, controlled
programs and preserved evidence. Historical CI waits remain distinct: prior
first Antigravity versus later first OpenCode; neither retained the inner
controller/tracer/stdio boundary. No historical fix/common-cause claim. Earlier
live-tracer and rejected daemon-mode observations are explicitly qualified.

Independently reproduced the **exited tracer** defect using exactaa41 helper and
the saved ordinary control in private Linux Docker. Actual tracer wait returned
-9 while its tracee held stdio; old helper stayed pending until manual release.
With exact corrected source, helper returns-9/exact stdout/stderr and cleans the
owned tracee without manual release. This proves the narrow error/EOF correction,
not either historical hang. Healthy actual strace/controller0 and7 retain
natural descendant lifetime until controlled release; no audit shortcut.

Only existing Processes.capture is reused. Original strace argument-list AST is
exactly unchanged, including-f and full destination auditing; post-spawn audit
still fails closed. My early prelaunch error-masking finding is closed by the
started-child guard and ordinary missing-tracer/spool-error regressions. Original
return codes, exact output, cleanup/error cases and missing-audit refusal remain.
No broker, census, daemon mode, new timer/framework or product behavior change.

Independent checks from works/:

- `uv run --locked --no-sync pytest --no-cov -q tests/unit/test_native_isolation.py tests/unit/test_process_file_capture.py`:
  **67 passed in2.73s** on macOS. Ruff check/format for both changed files passes.
- Same selected tests in private Linux: **66 passed,1 Darwin deselected in0.39s**.
- Real Linux strace controls: failure cleanup/output/status as above; healthy
  root0/7; actual loopback0/7 accepted with exact output; non-loopback0/7 rejected.
  Existing actual child IPv4/IPv6/DNS denials and positive syscall audit pass.
- Every developer source/evidence length/hash verifies; working works/.github
  equals reviewed f25a2bf2. Exact two copied Linux source hashes also verified.
- [Independent control output](independent-linux-controls.log) and
  [container identity/isolation](independent-container.json) record the ordinary
  controls. Networknone/no mounts/init/2CPU/2GiB/256PIDs/capdropALL+SYS_PTRACE/
  no-new-privileges; imagee969475f. All control processes ended before container
  removal; removal and absence independently verified. No coding client ran.

Developer's failed instantaneous-death probe remains preserved, followed by
positive PID/birth end observation without a new deadline. Collection counts
4840Mac/4834Linux are not full-suite passes. No reviewer full/native matrix run,
inference, CI/push/cancel or publication. Owner LICENSE fac6b5d1…, AGENTS.md,
peer changes, original evidence and accepted history remain untouched.

If native CI still waits, the smallest missing observation is controller/tracer
liveness versus stdio EOF at the current case/stage. This acceptance does not
claim that healthy controller or tracer waiting is resolved. Manager selects
the next coherent CI push.
