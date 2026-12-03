# TASK-028 Codex Darwin writer helper — developer/1

Manager authorized the minimum equivalent observation in the existing helper
after [source assessment](codex-macos-writer-assessment.md), not a general lock
owner API. This checkpoint implements that branch without changing platform
gates, pins, native fixtures, public interfaces or the sole handoff call site.
It does not enable or prove actual macOS Codex integration.

In `writer_active`, the Darwin expected-process path runs only after the existing
SID flock attempt conflicts and while the existing coordinator FD remains locked.
It reads one known candidate PID's libproc FD inventory with a 4096-entry bound
and overflow sentinel, then vnode metadata for only its vnode descriptors. A
positive match requires a regular file with exact SID device/inode and the
successful-lock flag. PID/birth liveness is checked before and after observation;
SID and coordinator path inodes must still equal the held descriptors.

The helper's explicit precondition is the exact pinned server and native
no-unlock/open-FD invariant established by the source assessment. The sole
expected-process caller still verifies server bytes/context before and after,
loaded root SID/rollout, endpoint identity, ended predecessor and unchanged Core
handoff/intent. This does not turn sticky FWASLOCKED into a generic ownership
receipt. The existing generic activity check and Linux procfs path are untouched.

Permission failures, malformed/truncated inventory or vnode metadata, process
lifetime change, and namespace replacement refuse. A concurrently closed FD
(EBADF/ENOENT) can be skipped but cannot establish ownership. No other PID is
queried and no native lock is created, removed or explicitly unlocked by this
observation. Existing lock release on context exit remains unchanged.

Verification from `works/` on macOS ARM64, no native client:

```sh
uv run --locked pytest --no-cov -q tests/unit/test_codex*
uv run --locked ruff check src/git_harness/harnesses/codex/runtime.py tests/unit/test_codex_darwin_writer.py tests/unit/test_codex_handoff.py
uv run --locked ruff format --check src/git_harness/harnesses/codex/runtime.py tests/unit/test_codex_darwin_writer.py tests/unit/test_codex_handoff.py
```

564 PASS in 7.46s; Ruff passes. The focused writer/handoff/runtime set is 90 PASS
in 3.88s. Real ordinary Python child control verifies held-coordinator writer,
blocked coordinated close, disappearance while child remains alive, FD reuse
for a different locked inode and normal exit zero. Portable controls cover exact
PID/inode/flag, mismatches, bounds, permission failures, partial metadata,
concurrent closure, expired budget and changed process lifetime. Three existing
handoff cases verify the Darwin observation runs under coordination, requires
the exact prior server check and refuses changed SID/coordinator namespaces.
Existing Linux FD-record tests explicitly select their Linux proof on every host.

The first focused attempt had one test-fixture failure because the child stdin
pipe was omitted (86 PASS/1 FAIL); adding that pipe corrected the fixture. No
native result or product conclusion was drawn from that attempt.

[Whole-module AST control](codex-darwin-writer-controls.json) proves the baseline
runtime is identical after removing only the new Darwin branch, helper and sys
import. Original source review is pending; actual Intel native proof, remaining
Codex pin/platform/fixture composition, Claude and the shared cycle remain open.
Pi2567ca8d/Agy90245489/OC11878ce1 accepted; TASK-028 WORK, TASK-016 held.
No local client, new session, native run/retry, push, dispatch, release or archive.
