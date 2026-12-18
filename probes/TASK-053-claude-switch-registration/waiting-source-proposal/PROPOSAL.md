# TASK-053 waiting paths and single-client setup correction proposal

Developer/1, 2026-12-17. Read-only follow-up after manager reported owner-requested cancellation of CI50010360696. No new execution, retry, source/timeout/CI change or owner-state access. Candidate a8b/1.0.5 remains frozen. This proposal separates a demonstrated setup defect from unlocated hosted waiting; neither portable PASS nor elapsed duration establishes Native success/failure.

## Demonstrated setup mismatch: smallest correction

The one authorized diagnostic failed before controller/managed Claude with missing manifest `elf_machine`. The unchanged `--client claude` Linux ARM64 provisioner supplies correct executable/hash/architecture but only its `--client all` branch checks the ELF header and publishes that field. Both existing Claude capsules unconditionally include it in Linux report selection. [Actual diagnostic](../default-import-diagnostic/RESULTS.md) remains immutable.

Propose exactly `works/scripts/provision_native.py` plus `works/tests/unit/test_provisioning.py`, subject to manager's bounded implementation grant. Extend the existing Linux ARM64 Claude header-verification/publication branch to the single selected Claude path, reusing the same ELF64/little-endian/e_machine183 validation before manifest publication. Keep all-client behavior, other adapters, macOS/x86 single-client selection, latest resolution, integrity checks, manifest version, refusal of existing destination and no-execution provisioning unchanged. Do not invent a default183 field, loosen capsule validation, hand-edit the diagnostic manifest, or select all clients merely to hide the mismatch.

The narrowly bounded existing condition can include the single Linux/aarch64 Claude case in addition to `args.client == "all"`; do not broadly enable ARM logic on x86 or alter Pi provisioning as collateral work. Existing `native_platform` and selected client already establish the exact platform. No helper/framework/dependency is needed.

Meaningful verification after authorization: in the existing mocked provisioner test home, synthesize a single selected Linux ARM64 Claude executable with valid header and assert verified183 plus architecture in the manifest; wrong ELF magic and wrong CPU must refuse without publishing the manifest. Retain existing combined/macOS/Pi controls and integrity tests. These controls perform no network/client execution. No capsule/runtime/fixture-input/source-guard correction is justified by this pre-start failure. A new Native diagnostic remains separately unassigned; the original one attempt is exhausted.

## Actual source waiting chain, not a hosted phase attribution

| Location at frozen a8b | What is awaited and current exit evidence |
| --- | --- |
| `scripts/run_native.py:517` onward | `pytest.main` runs selected cases; ordinary Claude final summary is assembled after return. Its `progress_report` selection is limited to cycle/OpenCode/Antigravity; the ordinary/imported Claude path does not publish that progress stream. Absence of an inner result is not proof of which Claude case ran. |
| `claude/import_capsule.py:345` and `native_isolation.py:443–468` | `run_audited_client` defaults timeout=None and passes that to `_run_traced`/owned capture. It waits for controller/tracer completion; it does not impose an aggregate deadline. Network audit/owned cleanup remains present. |
| `claude/controller.py:343` | `remaining(maximum)` rejects an existing unexpected mock request, otherwise returns maximum. It is not an elapsed session budget. Historical85/90/103 prose is not an active aggregate expiry in this candidate; current event-driven policy is documented in testing.md. |
| `controller.py:505–535` | Attach waits for the known private tmux client to appear; client exit raises. No claim that this was reached in hosted CI. |
| `controller.py:896–952` | Onboarding reacts to exact current theme/key/security/trust/MCP screens; dead pane raises. An unrecognized live screen can keep this loop waiting. `wait_screen` likewise waits for its exact predicate while checking pane death. No actual hosted unrecognized-screen observation was obtained. |
| `controller.py:863–893` | Startup wait requires exact empty-input/owner proof. Positively pending startup checks the exact retained permanent-init marker and fails if present; an alive pending helper without that marker, or non-ready registered input, can keep waiting. Generic warning is not failure. |
| `controller.py:1014–1066` | Imported Core message waits for same runtime, available/idle/safe_terminal and actual successful admission. Only two exact deferred pre-admission races may continue; ownership changes/other errors refuse. Uncertain possible writes are not retried. |
| `import_capsule.py:295–301`, `import_controller.py:155–163` | Provider marks main-seen, waits for allow-response; controller touches allow-response after message admission and waits for fixed reply. The capsule finally also touches allow-response when the audited controller returns/errors, before leaving the provider context. This is a deliberate controlled ordering, not evidence of a demonstrated deadlock. |
| `controller.py:1072–1082`, `564–574` | Normal exit waits for exact native/Core exit proof, then waits for private attached client detachment. Both can remain pending while the required state is absent; emergency owned cleanup is separate. |
| `offline_provider.py:472–494`, `import_capsule.py:405–409` | Provider/proxy teardown shuts down servers and joins their threads after controller return/context exit. There is no observed hosted teardown stall here. |

Other required Claude cases and the shared cycle also contain event-driven waits. The shared cycle checks the same permanent Claude-init marker while an unsatisfied Claude phase is starting. Do not attribute the aggregate Linux step to imported Claude, registration, provider, teardown or any client based on duration or this source inventory alone. Saved foundation artifacts are version gates, not functional inner-case attestations.

## Smallest waiting correction decision

There is currently no demonstrated waiting defect to patch. Keep the existing owner/consent/composer/prefix/admission/possible-write/cleanup protections and event-based policy; adding arbitrary time caps, weakening predicates, extra provider allowances or generic-warning failure would change behavior without evidence. Do not broaden the verified manifest fix into controller changes.

Use reviewer-harvested terminal logs/original reports to identify the last concrete case and observation first. If they expose a definitive existing failure state that a wait fails to propagate, propose a correction at that exact owning existing wait and its current unit home. If cancellation leaves no such observation, report hosted qualification INCOMPLETE/cancelled with phase/cause UNKNOWN; a later focused attempt needs manager sequencing. No new observer, progress sidecar, service, wrapper, subscription, scenario or Native attempt is proposed by this report. Manager owns any changes to the qualification plan.

## Preserved boundaries

The verified setup fix affects test preparation, not product runtime. It cannot recover TASK053's owner extended/unregistered import and cannot prove a complete switch/message/resume contract. Owner recovery stays guarded. Source/manifest/format implementation remains unmodified. Adjacent receipt verifies exact read source hashes, all440 frozen files, clean product/workflows/index and root LICENSE. Prior diagnostic and all previous evidence remain unchanged. TASK053/054 remain WORK; no closure or independent acceptance is claimed.
