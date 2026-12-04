# TASK-016 R3/R4 independent review

Reviewer/1 accepts only the R3/R4 source correction at exact8e34453599f3ef3afd3090d1d0cbea028da386c3
(evidence-only followup ba59642f). TASK-016 remains WORK/unaccepted; R5 remains open
and39e final CI remains failed. [Independent verification](portable-platform-exec-independent-review.json).

Six changed test modules match their approved requirements and unchanged runtime
platform gates. OpenCode retains Linux support and adds the approved MacIntel
expectation; Pi requires Linux/aarch64 or Darwin/x86_64; Antigravity requires
Linux/aarch64-or-arm64 or Darwin/x86_64. Unsupported expectations remain explicit.
This repairs six stale assertions without publishing a new runtime capability.
Common public probe/send/history/origin/enrollment assertions remain unchanged.
The OpenCode launch/history loop exception now uses the same supported-platform
predicate, retaining dedicated tests for those implemented paths.

The ordinary guarded Python helper counter now checks exact argument tail, actual
kernel executable samefile as the parent's executable, and configured command
samefile as current sys.executable. This verifies executable identity across an
argv0 alias. The real child PID/birth/parent, initialized response, cwd/environment,
stdin/stdout exchange, expected post-ready failure, closed stderr capture and
original three-second limits remain intact. No new helper or launch change.

Immutable Git archive + fresh external locked/copy environment:256 macOS tests
PASS4.82s. Read-only same snapshot in an existing disposable Linux image, network
none, explicit shell entrypoint and uv --locked --no-sync:256PASS5.23s. Installed
runtime used accepted wheel334e67d2 after offline/no-deps reinstall, avoiding a
mixed source/installed origin; source controls prove runtime unchanged. Docker
--rm removed the container after normal0. No client/help/version/inference calls.

Both OS ordinary four-actor counters independently pass: nominal and canonical
argv0 alias accepted; changed tail and cat with spoofed Python argv0 rejected;
all actors normal exit0. These actors do not reproduce CPython's framework launcher.
Actual39e logs establish the original framework argv0 mismatch; the corrected
ordinary fixture now executes its full existing protocol/capture assertions.
Linux module-local MacIntel expectation model6PASS0.30s verifies the changed
predicates only, not a Darwin kernel or hosted Intel acceptance. Its read-only
pytest cache warning does not alter results. No full suite/build/Native replay.

Five whole-source AST/scope controls and18 existing pure platform predicates
independently rerun against fixed51cfa94f baseline and submitted8e344535 end SHA.
All runtime/Native fixtures/guards/workflows/pins/protocol/query/input/deadline/
dependencies/lock/specs unchanged. Ruff passes all six changed Python modules.
Reproduce focused commands in the developer README from frozen works/. Reviewer
ran the source-control script with actual repository read-only Git access and
frozen snapshot product reads, fixing its end SHA instead of using mutable HEAD.

This closes R3/R4 at source/focused-test level. Only a later exact required CI can
verify the final hosted matrix; the outstanding Claude Native failures and release
artifact gate are not satisfied by these portable checks.
