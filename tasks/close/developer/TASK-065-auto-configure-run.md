---
id: TASK-065
title: Configure only the selected harness before run
priority: 2
points: 3
worker: developer/1
reviewer: reviewer/2
change: CHANGE-017
specs: ["git-harness/FEATURE-001#R2", "git-harness/FEATURE-002#R4", "git-harness/FEATURE-006#R1", "git-harness/FEATURE-006#R6"]
depends_on: ["TASK-056", "TASK-060", "TASK-066"]
---

# Objective

Configure only the selected harness before run. Implement only the exact owner-approved CHANGE-017 contract and this deliverable.

## Scope

Use the same selective configuration operation for config/run; choose explicit
harness then saved harness, otherwise error. Configure only the selected adapter
at actual launch cwd/canonical target, preserving other settings/consent. Read-only
print shows required setup without writes/native initialization. Standalone
config must print concise required native-trust and non-inherited nested setup
actions on stdout unless --quiet, keep stderr empty on success and keep ordinary
nonfatal warnings suppressed. Test normal/quiet/dry-run setup output separately
from run's interactive diagnostics. Test fresh/repeat/saved no-op/explicit switch/
invalid settings/no launch/external target and installed entry points, covering
all seven TASK-056 reviewed scenarios. No new flags or default changes.

## Acceptance criteria
- [x] Fresh explicit selection, saved selection/no-op, explicit switch and external target reuse the selective config operation at the actual launch directory; unrelated settings and native consent are preserved.
- [x] Missing selection or invalid required native configuration fails clearly before launch without overwriting user data; print/dry-run remain read-only.
- [x] Standalone config emits concise required trust/nested setup actions on stdout unless quiet, has empty stderr on success and does not restore ordinary warning output.
- [x] All seven retained TASK-056 scenarios, installed entry points and affected configuration/launch regressions pass; independent reviewer accepts exact source and evidence.

## Execution

2026-12-18 manager created this canonical queued task after direct owner approval of independently PASSed CHANGE-017 R1 packet85c52ffabbfef69ee6296a075fbbc877a5698f00af13d787cbec9f4659b7dfde. This task is not claimed or started.


### Developer/1 final implementation submission

Exact15-file packet ee002cfe263e8b5c0373fa0c74067487c4700b5d40f0b0f61b37a4c9cb636309, no removals,113 runtime hashes. Frozen source under probes/TASK-065-auto-configure-run/packet/sources; SUBMISSION.md, EVIDENCE-MAP.md and verification.json trace all seven056 scenarios, required setup versus ordinary warnings, selected config/run operation and actual target cwd. Original367 source/test/doc baseline and accepted067 packet preserved;3points retained, no invented hours.

Final exact portable stage10:6010PASS,20Native default deselections, no extra exclusions/skips/failures/errors; combined90.759060%, line/branch exact in verification.json, branch85.333795%. Ruff all src/tests/scripts and format12 changed Python, report_ci requirements/summary PASS.298 focused config/launch/interface regressions,27 new setup cases,3 actual installed module/standalone/Git external dry-runs outside repositories and40 diagnostics/preview cases PASS. Native Popen tests retain actual installed preflight and refuse actual Native spawn; PTY/Core/helper fd2 assertions retained with required setup prefix in logs. All intermediate failed receipts remain.

No new Native client/provider/profile/trust/dependency/CLI/env/workflow/build/release/Git-root operation. Required actions are typed normal results, no warning-string parsing or new registry; normal config stderr is empty, quiet suppresses successful output, print/dry-run do not mutate. Interactive setup uses the existing target diagnostics.81 unchanged SQLite ResourceWarnings are recorded without suppression; unrelated connection-lifecycle scope was not expanded. Root LICENSE SHA256 fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341 and protected059 source8 remain unchanged. Changed actual Native/real-TUI claims remain068/070 gates.

Developer checkboxes indicate implementation/evidence completion, not independent acceptance. No self-review or closure. Move atomically without overwrite to global review inbox; manager routes exact source for reviewer/2.

## Review request

Reviewer/2 independently reviews the submitted exact source revision, affected requirements and appropriate functional evidence. Do not implement or perform redundant native runs merely to duplicate accepted evidence. Changes invalidate affected prior approvals.

## Review

### Reviewer/2 independent review (ACCEPT)

- **Verdict**: `ACCEPT` for exact 15-file packet `ee002cfe263e8b5c0373fa0c74067487c4700b5d40f0b0f61b37a4c9cb636309` ([packet.json](../../../probes/TASK-065-auto-configure-run/packet/packet.json), [SUBMISSION.md](../../../probes/TASK-065-auto-configure-run/SUBMISSION.md), [EVIDENCE-MAP.md](../../../probes/TASK-065-auto-configure-run/EVIDENCE-MAP.md), [reviewer-2/verification.json](../../../probes/TASK-065-auto-configure-run/reviewer-2/verification.json)).
- **Integrity**: Recomputed `packet_sha256` exact match (`ee002cfe263e8b5c0373fa0c74067487c4700b5d40f0b0f61b37a4c9cb636309`); 15/15 live files match frozen `packet/sources/` and `source-hashes.json`, 113/113 runtime files match `runtime-source-hashes.json`, 40/40 developer evidence artifacts match `evidence-hashes.json`, and root `LICENSE` SHA-256 (`fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341`) is unchanged.
- **Criteria & Code Audit (`CHANGE-017` `FEATURE-001#R2`, `FEATURE-002#R4`, `FEATURE-006#R1`, `FEATURE-006#R6`)**:
  - `ConfigCommand` and `RunCommand` share `configure_selected()` and `print_setup()` with zero harness-specific command branches; `RunCommand` resolves explicit `--harness` then saved `data["harness"]` else fails clearly before setup/launch, and configures only `(selected,)` at canonical `target.launch_directory` (preserving caller cwd, custom `GIT_HARNESS_DIR`/`GIT_HARNESS_FILE`, unrelated user settings, and manual native consent).
  - `ConfigureResult.setup_actions` (`tuple[str, ...] = ()`) is validated before apply (rejecting non-tuple, empty, non-str, NUL) across all five adapters (`codex`, `claude`, `opencode`, `pi`, `antigravity`). Standalone `config` emits concise required trust/nested actions on stdout unless `--quiet`, leaves stderr empty on success, and keeps ordinary nonfatal warnings suppressed; `config --dry-run` and `run --print` are verified strictly read-only; interactive `run` routes `setup_actions` and warnings to target `diagnostics.log` with zero terminal/TUI chatter.
  - All seven retained `TASK-056` scenarios, invalid user config rejection without overwrite/launch, and installed entry-point dry-runs outside Git repositories are verified.
- **Independent Verification**:
  - `ruff check src tests scripts`, `ruff format --check` (12 changed Python files), and `python scripts/report_ci.py --requirements`: **PASS**.
  - Affected config/run/diagnostics/adapter/interface suite replay: **346 passed, 0 failed, 0 errors, 0 skipped** (46.76s); 94% combined coverage across the 8 modified runtime modules (`commands/config.py` 98%, `commands/run.py` 97%, `harnesses/base.py` 97%, `opencode/configuration.py` 100%, `pi/configuration.py` 100%, `codex/configuration.py` 94%, `claude/configuration.py` 87%, `antigravity/configuration.py` 83%).
  - Cross-checked developer full portable receipts on disk: 6,010 passed, 20 native-only deselections, 90.7591% combined coverage / 92.8586% line / 85.3338% branch (>=85%).
- **Bounded Scope & Limitations**: Zero native coding-client invocations, owner config/profile changes, or dependency/CLI/workflow additions. Installed Git Harness dry-run checks verify entry points outside Git repos only and do not qualify live native clients or real TUI behavior (gated in `TASK-068`/`TASK-070`). Transitioning atomically to `tasks/done/developer/TASK-065-auto-configure-run.md` for manager closure.

## Decisions

Estimate and dependency definitions match the approved full-release plan. Only canonical close/ tasks satisfy dependencies; do not bypass blocked work. Use uv and existing approved test tooling. Native clients run only in isolated Linux Docker or hosted macOS with local mocks, never the owner's installed clients/profiles or paid inference. Preserve Git history, original failed evidence, licenses and unrelated owner files. No unapproved dependencies, transports, CLI options, new workflows or scope expansion. Report material gaps before changing the contract.


2026-12-18 manager assigns065 after all actual dependencies056/060/066 closed. Begin read-only design and scoped probe/test preparation while067 is independently reviewed: its full113runtime/submitted30files/default-test collection remain unchanged. Shared base/configuration/docs are part of that boundary; do not invalidate the reviewed source. Once067 is accepted/closed or reviewer confirms the exact boundary cleared, proceed with065 source changes without another generic approval hop. No fake067 dependency is added.


### Developer/1 read-only preparation

Verified056/060/066 close records and assigned sole personal065. Read approved017 FEATURE001R2,002R4,006R1/R6 and applicable003R6; reused task-solve. probes/TASK-065-auto-configure-run/DESIGN.md and TEST-DRAFT.md cover the shared selective operation, actual target cwd, typed required setup results versus suppressed warnings, and all seven retained056 cases. review-boundary.json verifies067 exact e75c7bda submitted30 files/full113runtime/current tests. No product/default-test/doc/config changes or executed qualification; wait for067 exact-review boundary clearance before implementation. Original3points; no fabricated hours.


2026-12-18 manager closed067 after independent acceptance. The exact-review source hold is cleared; proceed065 implementation from its persisted design/test draft with no additional approval hop.065 remains sole personal assignment.069 is now eligible but queued until personal work can be submitted safely. Future065 edits are not implicitly covered by prior067 qualification; record cumulative source/evidence normally.


### Developer/1 implementation resumed

Verified persisted reviewer/2 ACCEPT for067 exact e75c7bda and manager explicitly cleared the exact-review hold after closure.065 remains sole personal task, dependencies056/060/066 closed, original3points. Pre-edit source/tests/docs baseline copied and hashed under probes/TASK-065-auto-configure-run; accepted067 immutable packet preserved. Proceed under existing authorization from DESIGN/TEST-DRAFT; changed bytes receive new cumulative evidence. No new Native/provider/owner profile/dependency/fleet work.


2026-12-18 manager routed exactee002cfe to original reviewer/2 for independent selected-only setup and public output/preview review. Reuse/cwd/selection, structured setup actions, consent/user configuration preservation and seven retained scenarios must be verified against approved017. Full113runtime/submitted15files/default tests stay unchanged while review proceeds;069 may prepare read-only only. No installed-native or live-TUI qualification inferred from installed Git Harness dry-run tests.


### Manager closure — 2026-12-18

Close TASK-065 after independent reviewer/2 ACCEPT of exactee002cfe. Shared selected-only setup, canonical cwd, typed required actions, quiet/read-only/trust/user-file preservation and seven original auto-config scenarios verified. Original3points and prior evidence retained. No actual native/TUI support is qualified here. Full release61points now40closed/21remaining;069 source-review hold clears, while068/070/071 gates remain required.
