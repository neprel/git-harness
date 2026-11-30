# Normal HOME config discovery and launcher witness preparation

Source snapshot1ac3a6c.

PREPARATION ONLY; manager authorized this focused correction, no new owner wait.
[Exact preflight](sidecar-config-preflight.md) retains documented native sidecar
setup/modelAPI0 and existing runner/consent/isolation. Prior a4b6184 remains a
bounded missing-marker observation, not native support/absence proof.

Official docs provide HOME/.gemini/config. The retained network-only trace could
not show reads; native fs.ConfigDir name/abstract filesystem path does not settle
XDG redirect. Do not attribute old failure to XDG. Use documented normal HOME with
ALL Native XDG overrides removed (HOME/TMPDIR remain private), retain exact safe
config readbacks and command/marker path/stat/hash BEFORE spawn. Invalid command
refuses beforeNative. This removes fixture ambiguity without alternate planting.

A fixed small private tracer shim preserves ALL original network syscalls/options/
-s0 payloadsuppression and adds only openat/openat2 plus-y directory-fd paths.
No common helper/parser change or -P filter; no read/write/execve/env payloads.
Retain full bounded rawtrace and first128 private config/profile openattempts with
actor/controller distinction/flags/result. Failed open is not parse/activation.
Also capture8private runtime/launcherlogs max64KiB/512lines each, redact sensitive
lines/existingopaque patterns, reporttruncation and skip symlinkescape. No raw
system/model body or authstore exported. Startup/control/End remain separate.

From works/:

```
uv run --locked pytest ../probes/TASK-026/test_sidecar_config_preparation.py --no-cov -o addopts='' -q
uv run --locked ruff check ../probes/TASK-026/file_witness_strace.py ../probes/TASK-026/sidecar_config_probe.py ../probes/TASK-026/test_sidecar_config_preparation.py
uv run --locked ruff format --check ../probes/TASK-026/file_witness_strace.py ../probes/TASK-026/sidecar_config_probe.py ../probes/TASK-026/test_sidecar_config_preparation.py
```

6macOS3.13PASS/0.07s/RuffPASS;6privateLinuxARM3.12PASS (stdout exact in
sidecar-config-preparation-linux.json),166inputhashes/importPASS. Actual Linux
strace with SAMEshim and unchanged run_audited_client passed its mandatory
positive-grandchild/network checks, retained generated config filename, and DID
NOT retain generated filebody. Native0/no binarycopy/modelAPI0; preparation
container removed/absenceverified. No old12/22/native/fullcohort replay.

Tests: networkargv retention/-s0/nopathfilter; actualnewcontroller oneFakeView sees
HOME/noXDG/bothconfigs/commandstat beforeNative; nonexecutable refuseload; bounded
redactedlaunchererrors/symlinkrefusal; fileopenactor/controller/ENOENT distinction;
actualcapsule fake-tracer remains startup-only/API0/notacceptance. Initial5checks
passed; added command-executability refusal and directory-fd tool option before
finalfreeze. Focused reruns required after those changes, no Native retries.
Initial lint long literals fixed. No extra service/framework/control design.

Manifestd8917488373c6899685ca074155aee71ce40fdb3f19fc4b00906295b721b02de
binds166inputs retaining all162prior source bindings; historydeb77bb and87raw
ledgerfiles/rootownerLICENSE-AGENTS intact. Same12/25/85s/16MiBparent2MiBchild/
export-remove-absence bounds; originalexactreview then managerONE actualscope/
freshsidecar-config-result. No currentNativeauthority,026incomplete/015held/018open.
