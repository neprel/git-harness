# Core-facing Codex adapter candidate and ended-boot handoff

TASK-011 / approved CHANGE008. Manager directed ordinary adapter integration after
accepted private components and coordinated the following small source changes.
No new owner approval or common interface/field is required.

Adapter now routes its existing methods to the accepted owned process/API/queue,
launch, history, and selective configuration components under the exact Linux ARM
platform boundary. Discovery retains only the verified explicit embedded
SessionStart parent guard; CODEX_THREAD_ID alone and other manual/managed contexts
remain unsupported. The embedded argv guard is unchanged. Existing identity
variables (_GIT_HARNESS_CODEX_REGISTRATION and CODEX_THREAD_ID) are declared for
Core's normal inherited-identity cleaning; native home/auth/config are preserved.

Only previously verified CONFIGURE is declared on the supported platform.
Runtime capabilities, tested runtime versions and optional activation stay
unadvertised. Native ordinary Core composition is still pending. Configuration
wraps the existing Python hook_edit, validates/applies through existing file-edit
rules and reports hook context, trust and direct-session cleanup limitations.
It neither enables hooks nor changes native trust/mode/settings. README and
configuration docs describe this candidate and its pinned direct-binary limit;
no npm resolver or broad platform association is claimed.

The approved existing captured origin was lost through common discover_session:
it reconstructed a NativeSession but omitted history_path/history_context. Two
existing generic fields are now preserved. No native branch, extra interface,
path inference or writer/owner weakening. An ordinary init fake-harness test
captures the discovery result passed to register, verifies both fields and the
CURRENT descriptor-keyed native_contexts slot, with unchanged first-target and cwd
validation. Opaque context remains adapter-owned, not parsed by common code.

Ended-boot branch was separately coordinated by manager/reviewer. Registration
can also recognize a historical instance only from its exact valid CURRENT
proof/selected slot, original owner/descriptor/target/SID/cwd/origin and valid
historical boot different from local_boot. registered_owner stays(None,False),
NativeSession.owner staysNone. No historical PID/birth is inspected/signalled or
restored as current authority, even if the raw numbers equal the new process.
Existing boot/owner/slot data is frozen and rechecked before/after so mutation
cannot pass merely because descriptor and(None,False) stay unchanged. Missing/
invalid proof/slot/boot and same-boot missing owner refuse. The incoming candidate
must still own the exact native SID FLOCK and pass all peer/root/process/endpoint/
Core handoff/CAS checks. Different boot never implies logical writer absence.
Explicit stop/GC and callback authority are unchanged.

393 targeted portable checks PASS17.71s, including8new public candidate tests and
10new ended-boot cases. Logs candidate-focused-final.txt; initial287PASS16.52s,
first393PASS20.05s retained. Adapter and configuration module statements/branches
reach100% in these synthetic checks; not a native support claim. Source current
Python3.13 macOS, private fake homes/config/UDS/FD metadata and Python children only.
No Codex/Claude/version/help/user-state/native-root calls. All child fixtures ended.
Ruff174files/format and workflow lint pass; initial import/line-format issues fixed.

Tests cover ordinary config dry-run/apply/idempotence with user hook groups and
native trust bytes preserved; ordinary run --print cannot spawn; candidate method
routing and exact platform refusals; unsupported env-only discovery; captured
history with unrelated caller home; discovery->ordinary init->CURRENT proof data.
The former generic config-unsupported test used Codex as a hardcoded unavailable
adapter. It now uses an explicit unsupported fixture so the original no-partial-
write requirement remains valid when Codex CONFIGURE becomes available on Linux.
No assertion of runtime support was substituted. Existing foundation-only Codex
method assertions move to the dedicated platform/candidate tests; remaining
unimplemented adapters retain their generic Unsupported checks.

Ended-boot cases cover coincident new/historical raw PID/birth without historical
lookup, real Core register success with new label and retained source, absent new
writer, changed historical owner while descriptor/(None,False) stay equal,
missing/invalid boot/proof/slot, slot owner/boot/target mismatch, same-boot stale
None and unchanged explicit stop without origin requirements. No actual reboot
or new native campaign is needed or claimed for this metadata branch.

Reproduce from works/: uv run --locked pytest -q tests/unit/test_codex_adapter.py
tests/unit/test_codex_handoff.py tests/unit/test_codex_owned_runtime.py
tests/unit/test_codex_owned_launch.py tests/unit/test_codex_api.py
tests/unit/test_codex_storage.py tests/unit/test_codex_configuration.py
tests/unit/test_codex_registration.py tests/unit/test_native_contexts.py
tests/integration/test_interfaces.py tests/integration/test_config_command.py
--cov-fail-under=0. Standard Ruff and scripts/lint_workflows.py checks.

Full candidate matrix/build/wheel checks follow the frozen source checkpoint;
prior2178macOS/Linux results remain qualified a2f225c. Original reviewer must
assess this source/branch/plumbing before exact installed-wheel Linux Docker
composition fixture preflight. Actual ordinary Core run/child handoff, idle root
without inference, native FD ownership, queue idle/busy, resume/context and frozen
receipt cleanup are still required. No package publication/capability/task
acceptance or native execution is claimed here. Native tests ONLY fresh Linux
Docker/private unmounted home/config/state/workspace, pinned clients/local mocks;
never host Codex/Claude/help/version or owner native state.

## Frozen full candidate verification

Product3fb58ec and test correctiondba5eaf:2195 macOS3.13 checks PASS72.40s,
2195 offline Docker Linux ARM3.12.12 checks PASS73.18s;5 native deselected each.
Linux actual branch coverage86.034%, RuffPASS, no mounts/network none, container
removed. Original Linux2194PASS/1 stale capability assertion failure retained;
only the exact approved CONFIGURE expectation changed. Build and29 distribution
checks pass. All72 runtime files match source/wheel/sdist; isolated installed
wheel smoke passes, including11 module digests, selective merge, cold End refusal,
codec/context, candidate routing and bad-args guard without native execution.
Reproduction is in the captured command logs and candidate-package-check.py;
see candidate-verification.json and candidate-package-verification.json.
Native0. Ordinary Core/native composition remains pending, no runtime support
or task acceptance. Source/product unchanged after3fb58ec.
