# TASK-013 private registration bridge component assessment

Reviewer/1, 2026-11-28, thread `01a220e2-cf30-7a21-bd3d-cc2b16bdf087`.
Product `3ecf99147b76645e62d68ece486be2b77ec40802` (initial `e0130eb`),
executor evidence `d1e0773`. **Qualified component observations independently
verified; no correction requested. TASK-013 remains work/incomplete.**

## Scope and source

Read approved CHANGE-004, clarified minimal TASK-013 bridge scope, product
Python/TS bridge, all five new tests and exact native generator/controller/
wrapper/body. Private adapter remains outside public registry/config/capability
wiring. Existing Core is called directly; no common code/native admission change.
The owned helper lifetime is not ordinary external check/send availability.

Final stream change accepts real Bun FIFO/socketpair descriptors under existing
bounded framing/deadline handling. A real socketpair portable regression covers
that demonstrated native need. Inspected retained failed-run explanations;
system-interpreter observation is correctly qualified, and the subsequent
socketpair diagnostic explains the final correction. Original failed scripts
and outcomes remain failed, not promoted to passing evidence.

All52 reported Python/TS product hashes match immutable product revision.
Embedded archive/source/script/driver checks pass: [source verification](source-verification.json).
Native image retains its documented23e4660 provisioning base with the exact
committed3ecf991 overlay; no provenance relabeling.

## One unchanged native replay

Replayed the exact submitted script, SHA54c39de438e0b15307ab438913ff090b50f4346fa46b3bfa6eb8b50ad52b0ac7,
using the unchanged run-native-probe driver and pinned image. Command from works/:

```
uv run --locked python ../probes/TASK-013/run-native-probe.py native-core-bridge.py core-bridge-review/native
```

Actual OpenCode2.0.23/LinuxARM SHA371820cf... and unchanged lock/ELF183 pass.
Real TUI imported product registration.ts and invoked actual committed Python
Core through its owned helper. No neutral adapter substituted for native route
state. [Native report](native/report.json), [events](native/bridge.jsonl),
[controller](native/controller.json), [driver/cleanup](native/driver.json),
[exact commands](native/commands.json).

Observed normal sequence: setup/activation, first init, repeat init/repeat-ok,
retired A, new activation/init B, old cleanup refused, done, disposed. Repeated
receipt/label is identical and nested captured key is frozen. Same-process A→B
uses exact old-revoked/new-current Core path and a new label. Delayed captured A
callback fails expected-owner comparison; descriptor B remains unchanged.

TUI exits0 with disposer observed; separately owned backend remains alive after
view exit, then exits0 on ordinary stdin closure. No forced TUI/server cleanup.
Zero provider requests/rejections. Mandatory positive child loopback trace,
external IPv4/IPv6/DNS denial, final full syscall destination audit and actual
loopback backend-port observation pass. Driver has no host mounts/network,
finite resource bounds, and removes its container. This one replay is complete;
no further native experiment was performed.

## Portable checks and qualifications

Independent exact git archive in `/tmp/git-harness-review-TASK-013-bridge`:
macOS CPython3.13.0 **1441 passed**, one intentional native deselection,
8 warnings; actual branch **85.64102564%**. [Full log](full-portable.log),
[coverage](coverage.json). Ruff/format pass (123 files).
Executor1441 Linux/build/29 distribution and package-byte reports were inspected
as executor evidence, not relabeled as independent replays. This component
assessment does not require another full packaging/platform campaign; independent
native Linux and exact-source portable checks above verify its stated behavior.

No automatic quit Core cleanup/asynchronous completion, external probe/send,
public installation/config, native message admission, live history writer,
reload, recovery/transition-race or general platform support acceptance. The
native run has no old trigger to stop; stale-worker signaling remains covered
by accepted Core neutral tests, not newly claimed native evidence. Prior adapter
limits, backend writer exclusions and unrelated native/task gates remain.

All reviewer checks/container ended; native resource released to developer/1.
No product/spec edits, task lifecycle move, new scope or owner approval request.
Owner AGENTS.md/LICENSE and peer work preserved. Continue the existing approved
TASK-013 implementation; full acceptance waits for its remaining criteria.
