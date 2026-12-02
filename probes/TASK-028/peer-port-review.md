# TASK-028 Darwin peer source review

Reviewer: reviewer/1. Date: 2026-12-02.
Source: `6d430c4454d61d896fbda53bd683b338d03488a7`.
Baseline: `31e86c8aec59613e350e7a2f98038a0dd1d831d8`.

SOURCE/CONTROLS PASS for the three peer primitives. No concrete defect found
within this checkpoint. TASK-028 remains in work; no native macOS capability or
whole-task acceptance is granted.

## Independent verification

An isolated git-archive snapshot of the exact source, running commands from
works/, passed **148 tests in 3.62s**:

```
uv run --locked pytest --no-cov tests/unit/test_codex_api.py tests/unit/test_opencode_witness.py tests/unit/test_pi_protocol.py
uv run --locked ruff check src/git_harness/harnesses/codex/api.py src/git_harness/harnesses/opencode/witness.py src/git_harness/harnesses/pi/protocol.py tests/unit/test_codex_api.py tests/unit/test_opencode_witness.py tests/unit/test_pi_protocol.py
uv run --locked ruff format --check src/git_harness/harnesses/codex/api.py src/git_harness/harnesses/opencode/witness.py src/git_harness/harnesses/pi/protocol.py tests/unit/test_codex_api.py tests/unit/test_opencode_witness.py tests/unit/test_pi_protocol.py
```

[Controls](peer-port-review-controls.log), [style](peer-port-review-style.log),
[scope facts](peer-port-review-scope.json). Real private Python child socket
servers verify all three returned PIDs are the actual child, not the observer;
existing wrong-PID/UID refusal and protocol controls pass. The Darwin fixtures
exercise kernel credentials instead of substituting fake tuples. No coding
client, user profile, paid inference, hosted dispatch or publication was invoked.

Apple's [public socket header](https://raw.githubusercontent.com/apple-oss-distributions/xnu/main/bsd/sys/un.h)
defines SOL_LOCAL=0 and LOCAL_PEERPID=2. Its
[getpeereid manual](https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man3/getpeereid.3.html)
confirms the effective UID/GID signature and error convention; the
[public type header](https://raw.githubusercontent.com/apple-oss-distributions/xnu/main/bsd/sys/_types.h)
defines both UID/GID as uint32. Explicit ctypes signatures and actual OS errors
match those interfaces. This uses the native stream-socket peer PID rather than
opaque token decoding or a caller-PID assumption.

Independent whole-module AST comparison against the parent is identical after
removing only the Darwin branch and ctypes/sys imports in each of three helpers.
The six product paths are exactly three helpers plus their tests. Original Linux
logic, platform/capability gates, pins, ownership/protocol/history behavior,
dependencies and workflows are preserved. No additional abstraction is needed.

## Qualifications

The successful hosted Intel Python-only preflight used source31e86c8a, excluded
this peer port and invoked zero native clients. Its independent live run/artifact
verification remains environment-only proof, not hosted peer or client parity.
The executor's macos-peer-controls.json status says uncommitted because it records
the earlier trial; the reviewed source is now committed6d430c44. Preserve that
historical record unchanged.

Codex writer attribution is separate: the recorded Darwin F_GETLK PID=-1 does
not establish a writer PID. The current checkpoint does not weaken that guard.
Actual five-client functional parity and the shared hosted cycle remain pending;
TASK-016 stays held. Static artifact verification may continue independently;
no newer advertised Antigravity pin is adopted by this verdict. This review
creates no new native execution gate or blanket rerun requirement.
