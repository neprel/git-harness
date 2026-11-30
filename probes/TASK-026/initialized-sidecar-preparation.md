# Initialized-profile sidecar source preparation

PREPARATION PASS, Native0/model0/API0. Exact implementation and finite proposal:
[preflight](initialized-sidecar-preflight.md), initialized_sidecar_probe.py and
[169-input manifest](initialized-sidecar-manifest.json), SHA256
942e9e7fa1e9c9cbe55fc2d34ef71bf7e7456fce51cfe98a1f0a65e4d774e8f8.
All166 previous d8917488 inputs retain their exact hashes; three new inputs are
controller, focused tests and preflight. No product/common/parser/fixture changes.
Two explicit ordinary phases; normal first exit is mandatory before stopped-
profile enablement and configured launch. No live reload/restore/listener layer.

11 focused macOS checks PASS0.05s; Linux ARM11 PASS0.07s. Ruff check/format PASS.
[Linux preparation](initialized-sidecar-preparation-linux.json) verifies169 exact
inputs, no client binary, normal View/Renderer imports (only file-b Python data
prerequisite), networknone/no mounts/ports/DNS127. Container
e6a516a639f4dbdedbb5904f5e9154fc4db3bb2db5ef3a306f33d69622bff335; removal0
and independent absence verified. Native was never copied or executed.
The unchanged shim's real generated-file/full-network/grandchild privacy control
remains in sidecar-config-preparation-linux.json and is not replayed unnecessarily.
No prior6/12/22 tests or full suite rerun.

The retained preparation manifest27e8ec59 describes the SAME169 source bytes but
accidentally inherited old native_tuis1/separate_submits0 metadata despite its
explicit ordinary_launches2. Before review corrected final manifest above to
native_tuis2/separate_submits1/fixed /exit and per-phase provider budgets. Preserve
[original preparation manifest](initialized-sidecar-preparation-manifest.json)
and raw Linux ledger unchanged. Host comparison verifies identical169 inputs;
metadata correction requires no repeat process/test execution. No Native scope
was granted or consumed against either manifest.

Initial source generation used a root-relative path from works and failed before
writing any file; corrected path, then Ruff formatting/import/nested-if fixes.
A later metadata edit similarly failed before mutation and was corrected. These
preparation errors caused no Native launch or evidence overwrite; final focused
checks pass. Existing actual failures/audits/raw ledgers remain frozen.

Original reviewer exact-source preflight is next, followed by manager finite
TWO-phase execution authority. No automatic Native replay. Task026 remains
incomplete;015 held/018 open. Root owner AGENTS/LICENSE edits remain unstaged and
unchanged. Private history checkpoint deb77bb remains intact.

## Independent preflight finding R1 — reviewer/1, 2026-11-30

Required correction before execution. Reviewed6836f1a/finalmanifest942e9e7f;
independent11focused tests PASS, but they do not cover configured-phase early
sidecar startup against retained owner.json. ReviewerNative0.

P2: initialized_sidecar_probe.controller leaves initialize's ROOT/owner.json in
place until AFTER configured View construction returns (View near line289,
publication near295). sidecar_marker.main waits only while owner.json is absent,
then calls collect ONCE. If the managed command starts during configured View
construction, it immediately consumes the exited initialization PID/birth. It
can export failure/false origin before the new owner is published, causing a
false startup-negative under the intended normal setup.

Independently reproduced by invoking actual controller('configured') with isolated
config/accepted initialize report and a fake View whose constructor reads owner.
Initialization owner100/birth5 is visible inside construction; configured owner
200/birth6 is published only after return. Old process absence was simulated;
no native process was started. Existing11checks do not detect this race.

Minimum correction: remove stale owner record after validating initialization
owner absence and before configured spawn, so existing bounded marker wait sees
only a fresh current-phase record. Add a focused configured-controller early-
startup case verifying absence before spawn and current publication afterward.
Do not add an ownership framework, retry, new service or extra native launch.
Update exact source/input binding and submit to same reviewer. Manager's
conditional execution scope requires PASS without correction, so it is not
activated by this review. Task remains with original developer/1; no Native run.
