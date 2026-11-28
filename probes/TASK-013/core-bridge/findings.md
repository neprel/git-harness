# Private OpenCode TUI/Core registration bridge

Product3ecf99147b76645e62d68ece486be2b77ec40802 (initiale0130eb). Scoped by the
owner-approved CHANGE-004 and the manager's clarified TASK-013 minimal native
bridge step. This verifies the private component, not full TASK-013/native
support or delivery/history authority. Public registry/capabilities/config and
common Core files are unchanged.

## Implementation and observations

Private registration.ts consumes actual pinned TUI context and route, captures
fixed target/launch/process plus a fresh token, and creates one owned subprocess
with bounded stdin/stdout. registration.py verifies its native parent and uses
accepted Core registration directly through a private adapter object. Core mints
final agent/runtime labels under lock; the native route stores the exact final
enrollment and returns challenged acknowledgements. Receipts/enrollment/key are
deeply frozen for deferred callbacks. Repeated init reuses the committed tuple;
route change permanently retires the previous token. Native view revocation
stays separate from logical backend/writer activity.

The exact native v2.0.23/LinuxARM test creates two empty sessions through the
existing API and opens one real TUI. The test wrapper imports the actual product
TS module; the helper runs the actual committed Core library in the locked
virtualenv. No neutral adapter replaces native route state in this run.

- Initial session receives its final Core enrollment and published descriptor.
- Repeat init returns the identical receipt/label; nested key is frozen.
- Native route A→B in the same process retires A, enrolls B and publishes a new
  Core label under the accepted old-revoked/new-current policy.
- A callback captured under A runs after B publication. Core refuses its expected
  old owner; descriptor B and its label remain unchanged.
- TUI exits0 through ordinary /exit; plugin dispose is observed. The separately
  owned backend remains alive after view exit, then exits0 when its stdio is
  closed. No forced cleanup in the passing run. This observes disposer invocation,
  not automatic Core quit cleanup or asynchronous cleanup completion.
- Zero provider requests/rejections; mandatory actual child audit positive
  control, IPv4/IPv6/DNS denial and final complete trace audit pass. All network
  destinations are loopback; container removed and no host mounts used.

[Exact native report](../native-core-bridge-stream-fix/report.json),
[controller](../native-core-bridge-stream-fix/controller.json),
[native events](../native-core-bridge-stream-fix/bridge.jsonl),
[driver identity](../native-core-bridge-stream-fix/driver.json).
Source revision/archive, actual native executable SHA/version/ARM ELF, unchanged
lock, accepted audit module60a77e... and every executed product module hash are
recorded. Native image51c96e... retains its documented23e4660 base; the committed
works/ overlay is explicitly identified and not relabeled as that old base.

## Preserved failures and necessary stream correction

First run used system Python; helper did not complete. A separate read-only
image check established that interpreter lacks psutil. It did not capture the
child's exact stderr, so that observation alone is not an exclusive root-cause
claim. Locked virtualenv imports psutil/namer successfully. An initial environment
check incorrectly used distribution name unique_namer as a module; corrected
namer import passes. No dependency/pin change was required.

Second run used the correct interpreter but still refused the helper. A bounded
same-scope diagnostic called the same main function with owned stderr/fd metadata
capture. It conclusively observed native-owned stdin/stdout S_IFSOCK49152 and
FIFO-only constructor refusal. Bun's pipe option uses Unix socketpairs here.
The product reader now accepts both FIFO and socketpair streams with the same
framing/deadline/ownership checks. A real socketpair regression passes. This
removes an unsupported implementation assumption; it changes no approved
interface, Core rule or product requirement.

All three failed runs remain failed, with forced TUI cleanup/no support claim;
backend shutdown/audit/zero provider requests and container removal are retained.
Their exact scripts are native-core-bridge-first-exact.py,
native-core-bridge-second-exact.py and native-core-bridge-diagnostic-exact.py.
No further native run follows the successful stream-fix run.

## Portable and artifact verification

Five bridge tests exercise real Core enrollment/receipt/repeat/switch/captured
cleanup with explicitly synthetic parent/native state, real FIFO/socketpair I/O,
EOF/invalid frames/deadlines and regular-file refusal. These tests do not prove
native origin or support; the actual pinned run above supplies native behavior.

1441 macOS3.12.13 and1441 Docker LinuxARM3.12.12 portable tests pass, no skips,
one deliberate native deselection. Actual branch85.6410%/85.8242%. Ruff/format,
workflow lint, build and29 installed distribution checks pass. All packaged
Python/TS sources in wheel and sdist match exact native-tested committed bytes.
[Exact verification](verification.json), [final macOS](final-portable/full.log),
[final Linux](final-linux/report.json), [distribution](final-portable/distribution.log).
Initial1440 results under portable/ precede socketpair correction and are retained
with that qualification. All own checks/containers ended; owner AGENTS.md and
LICENSE edits remain untouched.

Reproduce from works/:

```
uv run --locked pytest tests/unit/test_opencode_registration.py -q --no-cov
uv run --locked python ../probes/TASK-013/core-bridge/generate.py 3ecf99147b76645e62d68ece486be2b77ec40802
uv run --locked python ../probes/TASK-013/run-native-probe.py native-core-bridge.py UNUSED_DEST
uv run --locked pytest -q
uv run --locked ruff check src tests scripts
uv run --locked ruff format --check src tests scripts
uv run --locked python scripts/lint_workflows.py
uv build
uv run --locked python scripts/verify_distribution.py
uv run --locked python ../probes/TASK-023/linux-verify.py 3ecf99147b76645e62d68ece486be2b77ec40802 /ABS/UNUSED_OUTPUT
uv run --locked python ../probes/TASK-013/core-bridge/verify.py
```

Generation freezes committed works/ and workflows into the native script. The
small controller/wrapper/body remain readable alongside the exact scripts.
Early generated*.json files retain original Python-literal producer output;
generated-final.json is canonical JSON. Current generated script hash matches
exact successful driver input. Reproduction destinations must be unused; source
and artifact comparisons require this revision's built wheel/sdist.

## Remaining task boundary

This helper's verification channel lasts only for its owned invocation. Ordinary
external check/send/config are still unsupported; no public availability,
installation, admission, native history-writer, reload, recovery-race or automatic
quit-cleanup claim is made. Existing private API/history components remain
qualified separately. Full TASK-013 stays assigned/incomplete. Independent
component review is requested before any public capability decision; no task
move to review/done or specification/archive change is made here.
