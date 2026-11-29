# TASK-014 private startup frame correction

Manager authorized this minimum source correction after originalreviewer's
startup-parent-assessment. Existing source requirements003/005/010 and approved
Probe-only009 remain unchanged. No common API/field, persistent history schema,
new store/service/registry, full argv, dependency or native pin change.

The original r1 startup rejection remains generic and failed; this corrects the
source-established argv incompatibility, not a retrospectively attested unique
runtime predicate. Both earlier scoped run bundles remain immutable. No further
real native invocation is authorized by these checks.

The installed extension captures only canonical process.argv[1], whether its own
resource was explicitly selected, and official SDK ctx.mode. The private frame
requires mode tui; hasUI is not used because SDK RPC also hasUI. It never sends
full argv, other argument values or API keys. The original OS argument vector
is still cross-checked when present. The documented titled form pi is accepted
only together with actual kernel parent PID/birth/UID/executable, exact pinned
Node/CLI/all165module bytes, cwd/profile, SDK SID/file/directory/mode and exact
installed extension/configured-local or selected-resource route. Original frame
and stable parent checks remain. Title or SDK entry alone supplies no ownership.
No managed-run-only condition or ancestor-autoload claim is introduced.

All new fields are existing native-owned pipe/RPC facts and original-receipt
context, not additions to common NativeSession or persisted history_context.
Registration still binds the actual startup socket kernel peer, then the Core
receipt/owner/SID. Original-receipt cleanup and known replacement checks stay.

Python helper failures emit one fixed whitelisted diagnostic code; the extension
prints only a recognized code or a generic fallback. Exception contents, paths,
native bodies, full argv/environment and secret argument values are never echoed.
This allows a future real rejection stage to be recorded without weakening it.

startup-parent-before.log reproduces old rejection of the documented titled
parent. startup-parent-focused-final.log:112pass. Tests retain kernel UID/PID/
birth/build/resource/profile guards, distinguish tui/rpc/json/print, validate
selection types and original-kernel agreement, enforce nested explicit/local-link
selection without ancestor inference, preserve unrelated extensions, exercise
actual Core import/cold reads and verify diagnostic redaction. Ruff passes.

extension-fake-process-title is a standalone pinned Node22.19 source test with
the SDK import replaced by fake-sdk and a synthetic Python Core helper. It sets
process.title=pi and confirms Linux /proc/self/cmdline contains only pi while
JavaScript process.argv[1] remains available; it exercises the candidate extension
with that state. It also checks RPC refusal before helper calls, known/unknown
diagnostic codes, secret argument exclusion, reload/old-instance fences and owned
helper deadline. Report records0Pi/0model calls/native_claim=false and container
removal. It is not real Pi/SDK/Core acceptance. Earlier source-only snapshots
extension-fake-titled-parent and their logs remain qualified separately.

Reproduce from works/:

```sh
uv run --locked pytest -q --no-cov tests/unit/test_pi_native.py tests/unit/test_pi_registration.py tests/unit/test_pi_managed.py tests/integration/test_pi_public.py tests/integration/test_pi_import_selection.py tests/integration/test_pi_cold_checkpoint.py
uv run --locked python ../probes/TASK-014/run-extension-fake.py NEW_SOURCE_ONLY_DESTINATION
```

The second command never invokes Pi or the real SDK/model. Original failed native
trace and primary source links are in startup-parent-source-question.md. After
original source review, build/check the new exact wheel, freeze corrected
preflight, and obtain manager's separate ONEcase scope before any real client.
