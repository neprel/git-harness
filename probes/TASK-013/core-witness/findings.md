# Private external OpenCode binding witness

Product3ea7dcb40a817dda0ce2aa89c2747fe91c474bc3 extends the independently assessed
private bridge3ecf991/572600a. Scope: manager-authorized external exact-binding
verification/check and worker gates under approved CHANGE-004. This is a private
component assessment, not full TASK-013 or public capability acceptance.

## Required behavior and implementation

The existing TUI-owned helper remains the only enrollment path. A small read-only
Bun Unix listener now attests only an exact already-enrolled tuple and fresh
challenge. It keeps the existing bounded native route state and tombstones.
The Python client verifies the captured native process birth/boot/namespace,
private socket path/mode/owner, actual Linux kernel peer PID/UID, complete reply
and unchanged endpoint/process. It never enrolls or changes native state.
The listener has finite connections/frames/absolute deadlines. The native owner
removes only its own unchanged socket during disposal; Core gains no deletion
authority. Missing/changed endpoint gives unknown, including on the owned helper
path; inode existence alone never proves activation state.

Private responder identity stores a versioned endpoint/setup and captured local
backend PID/birth/URL. The helper checks the actual backend process; the URL is
also the existing opencode.url descriptor field. No new public CLI field or
common interface is added. No credentials are stored. Backend activity reuses
the pinned API client and its explicit process/version/location checks, with
native auth read only from that captured local backend process. Caller auth is
not copied into another target. This is ordinary native API auth configuration,
not a new broker, credential store or service. View revocation alone never
establishes backend inactivity. Unknown remains unknown; backend activity here
is not a claim of exclusive native history-writer authority.

Public registry/capabilities/config remain unchanged. The test selects the private
WitnessAdapter in its separate controller process to exercise the actual common
check parser/command and Core worker APIs; this is not a claim that the default
installed CLI already advertises OpenCode support.

## Actual pinned native observations

One native2.0.23/LinuxARM TUI uses the real product resources, accepted Core,
original owned helper pipes and existing backend API. Two empty native sessions
are created without inference. The passing run verifies:

- Core init/repeat and A→B route switch retain the previously proved behavior.
- External common CLI check resolves the normal directory target and reports
  current B available:true/status:idle, exit0, after the helper has exited.
- A real inert Core WorkerSpec context publishes a B worker with its observed
  process command, actual PID/birth/proof and held lease. Its initializer checks
  the actual native binding/backend. This is a worker-gate test, not a timer
  scheduler or public installed-worker acceptance claim.
- Cleanup captured under A runs while B's worker is alive. It is refused; B's
  worker stays running and descriptor B remains unchanged.
- The owning integration disposes its own witness while the TUI/backend remain
  alive. Check returns B's unchanged descriptor with available:null/unknown,
  exit5. New worker initialization/publication is refused. The existing worker
  reports unknown and defers delivery, preserving the required unknown behavior.
- Descriptor and owners.json bytes are unchanged by external checks/loss handling.
  The test worker closes its own context/record normally.
- Ordinary /exit gives TUI0; backend remains alive after view exit, then closes0.
  No forced cleanup in the passing run. Zero provider requests/rejections; actual
  child audit control, both-family/DNS denial and full trace audit pass. Container
  removed, no host mounts. Dispose observation is not automatic Core quit cleanup.

[Native report](../native-core-witness-normal/report.json),
[controller](../native-core-witness-normal/controller.json),
[native events](../native-core-witness-normal/bridge.jsonl),
[exact driver](../native-core-witness-normal/driver.json).
The actual source archive/native executable/lock/image/audit module and every
executed Python/TS source hash are recorded; old image base and committed overlay
are distinguished. Native source/byte version remains the previously pinned
2.0.23 commit0fd7e2829449b052abf0078666669302923d77af/binary371820cf... .

First extended run stays failed in native-core-witness-first/, exact script
native-core-witness-first-exact.py. It already observed the check/worker/old
callback/unknown-check results, then its fixture wrongly expected an exception
from WorkerSession.check. The existing required behavior returns an unknown
ProbeResult. Only that fixture assertion was corrected to unknown/deferred;
no Core change or relaxed guard. Its forced TUI cleanup is not relabeled normal.
No additional native run follows the passing normal case.

## Portable/artifact verification and remaining boundary

Eight bridge/witness tests use explicit synthetic native state plus real FIFO/
socketpair/Unix transport. They cover exact current/revoked/unknown/challenge,
endpoint loss, separate backend/view activity, scoped backend auth, and absence/
unknown metadata. Portable macOS models the Linux peer result; it does not claim
Mac native verification. 1444 macOS3.12.13 and1444 LinuxARM3.12.12 tests pass, no
skips/one native deselection; actual branch85.2666%/85.4827%. Ruff/format/workflow
lint/build and29 installed distribution checks pass. All53 packaged Python/TS
sources in wheel/sdist match the exact native-tested committed bytes.
[Verification](verification.json), [macOS](final-portable/full.log),
[Linux](final-linux/report.json), [distribution](final-portable/distribution.log).
All own checks/containers ended. Owner AGENTS.md/LICENSE edits preserved.

Directory-target proof does not settle the material explicit-file launch-context
alias conflict reported to manager. FEATURE-002 distinguishes direct-file new
launch context, while existing captured enrollment has the original runtime
context; manager/owner interpretation is pending. No Core/spec change or weakened
key.launch check was made. Public installation, capabilities, send/admission,
history-writer, reload/recovery and automatic quit cleanup remain unclaimed.
Full TASK-013 stays assigned/incomplete; component review is requested.

Reproduce from works/:

```
uv run --locked pytest tests/unit/test_opencode_registration.py tests/unit/test_opencode_witness.py -q --no-cov
uv run --locked python ../probes/TASK-013/core-witness/generate.py 3ea7dcb40a817dda0ce2aa89c2747fe91c474bc3
uv run --locked python ../probes/TASK-013/run-native-probe.py native-core-witness.py UNUSED_DEST
uv run --locked pytest -q
uv run --locked ruff check src tests scripts
uv run --locked ruff format --check src tests scripts
uv run --locked python scripts/lint_workflows.py
uv build
uv run --locked python scripts/verify_distribution.py
uv run --locked python ../probes/TASK-023/linux-verify.py 3ea7dcb40a817dda0ce2aa89c2747fe91c474bc3 /ABS/UNUSED_OUTPUT
uv run --locked python ../probes/TASK-013/core-witness/verify.py
```

Generation freezes committed works/ and workflows plus the readable wrapper/
controller. Use unused output destinations and exact revision's built artifacts.
