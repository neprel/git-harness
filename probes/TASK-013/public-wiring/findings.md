# TASK-013 installed public registration/probe wiring checkpoint

Product `42e71ab56cc5415d98b438f04505b0320caf0923`.
Initial wiring `fdded308`, portable assertion corrections `873524d5`.
Approved FEATURE-002/003/006/009 and CHANGE-004 govern this component.
TASK-013 remains incomplete/work; this is not full adapter or TASK-018 acceptance.

The public OpenCode adapter now declares Linux2.0.23 PROBE/CONFIGURE and optional
activation ownership. Native registration stays on its actual TUI-owned helper
channel. Unverified shell discovery, SEND, launch and history remain explicit
Unsupported. macOS native capability flags stay disabled. Configuration installs
only the owning package's managed tui.ts/registration.ts, using packaged resources
and existing selective resource edits. No common configuration branch, new public
field/flag, broker, dependency or authentication protocol. Existing native settings
and unrelated plugins are untouched. Ownership signature and platform/lifecycle
limits are documented in works/docs/configuration.md.

The helper reuses the existing installed version/origin/source guard, dispatching
only the two private owning-package entries. Native startup resolves through the
shared Environment/resolve_target once in the actual native location. Configured
names and canonical target are not reimplemented or hardcoded in TS. Captured
helper registration/cleanup and fresh external witness/backend checks retain exact
Core enrollment; no ledger reconstruction or local/native authority relaxation.

Cleanup attempts enabled-history sync with enable=False, immutable owner/source/
enrollment and a2s budget, then attempts5s captured stop in finally even on sync
failure. It cannot enable history. Public history transport remains unsupported;
normal sync errors report a fixed content-free stderr warning. An ordinary helper
regression checks the captured arguments/order and failure cleanup. This does not
claim native host exit awaits plugin cleanup or successful native shutdown history
sync. Explicit manual stop remains the fallback.

## Exact installed native evidence

Final `native-public-wiring-final/` PASSES with the exact built wheel and committed
source overlay42e71ab. Generator verifies every packaged Python/TS byte against
that commit. Controller runs installed Python with-I; it asserts imported package
origin is the private wheel venv, not the source checkout. Existing cached fixture
dependencies are referenced by a private .pth, without new runtime dependencies
or any network installation. Native provider has zero steps/calls/rejections.

Actual pinned2.0.23 LinuxARM binary SHA371820cf2721c90459f9a7c36a3d64ede2250d94af4d1bed3cad37849e200671
and unchanged lock are checked. Native source pin remains0fd7e2829449b052abf0078666669302923d77af.
Image51c96ebc retains provisioning source23e4660; it is explicitly overlaid, not
relabeled as current source. Foundation hash60a77e20, fresh positive child syscall
control and external IPv4/IPv6/DNS denial are mandatory. Both audited roots cover
actual native version and the real controller's backend/TUI descendants. Full
metadata-only audit and container cleanup pass, no mounts/network.

Actual public CLI config first/repeat is idempotent. One root plugin serves three
normal TUI launches: regular default names, agents/role/1 and /2 with state/record
(non-JSON FILE). No nested plugin copies/config roots are substituted. Each owns
its native SID/launch/unique label. Nine actual public check calls (directory,
configured directory, absolute file) return0/available true/idle and preserve
registration/owner bytes. All three TUI exits are0 without forced cleanup; the
backend remains alive after each. Dead-view checks return5/unknown; explicit stop
returns0 without changing IDs/proof. Backend stdin EOF exits0. Provider calls0.
Only this exact LinuxARM pinned scope is demonstrated; no native macOS, SEND,
writer exclusion, reload durability, automatic quit cleanup or history acceptance.

## Preserved failures and earlier passing run

First native run failed immediately after TUI spawn because the test controller
omitted struct import. It retains native-public-wiring-first/ and the exact
native-public-wiring-first-exact.py. Forced owned TUI cleanup is recorded FAILED;
backend exited0/provider0/audit/removed container, no registration claim. The
controller-only import fix and F821 check precede the second run.

Second run at873524d5 passes all three installed native cases, with unchanged
product codefdded308. It remains native-public-wiring-second/ and exact second
script. Final source adds required sync-before-stop behavior, so a separate exact
final native replay was run and passes; earlier runs are not relabeled as42e71ab.

Initial Linux portable run atfdded308 failed three old all-adapters-unsupported/
legacy-only assertions. They now isolate the shared legacy test adapter explicitly
and assert Linux OpenCode opt-in separately. No runtime workaround was added.
That failed run remains public-wiring/linux/. First cleanup unit spy omitted sys
stderr from its synthetic sys object; the fixture now models real stderr.

## Portable/package verification and reproduction

Final1457 portable tests pass on macOS Python3.12.13 and isolated LinuxARM
Python3.12.12: no skips, one deliberate native deselection. Actual branch coverage
85.361489%/85.576235%. Ruff/format/workflow lint, build and29 distribution checks
pass. All54 package Python/TS files match final native overlay, wheel and sdist;
wheel SHAaf57178e7b9c525d45152d3aa109d3389f3c2624a893ab51a8adc796dd163681.
Bun helper endpoint-loss regression still passes. Verification.json records hashes.

From works/, run ordinary checks with uv run --locked pytest; Ruff/format,
scripts/lint_workflows.py; uv build; scripts/verify_distribution.py. Linux driver:

```
uv run --locked python ../probes/TASK-023/linux-verify.py 42e71ab56cc5415d98b438f04505b0320caf0923 /absolute/unused-output-directory
```

For an authorized isolated native replay, rebuild the exact wheel, run:

```
uv run --locked python ../probes/TASK-013/public-wiring/generate.py 42e71ab56cc5415d98b438f04505b0320caf0923
uv run --locked python ../probes/TASK-013/run-native-probe.py native-public-wiring.py UNIQUE-UNUSED-DESTINATION
```

Controller/generator/exact scripts and raw evidence are preserved. All executor
checks/containers ended. Original reviewer assesses this scoped component; no task
move/done or self-acceptance. Native resources clear. Root AGENTS.md/LICENSE and
all earlier evidence preserved. Next SEND work uses the manager/reviewer clarified
ordinary pre/post immutable current verification, exact SID and real receipt under
Core lock; no new native payload fields or broker are required.
