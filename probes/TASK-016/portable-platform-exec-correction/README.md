# CI39 R3/R4: platform expectations and actual Python executable identity

TASK-016, developer/1. Narrow portable-test correction over separately accepted
R1/R2 source51cfa94f. This does not fix R5 or the complete current release CI.
Exact39e Mac3.11/3.12/3.13 each failed the same six platform capability assertions,
one Python argv0 assertion and the R1 host fixture. Full packet and independently
corrected source mapping are preserved; later assertions were not reached by the
original argv0 failure, and no tail equality is inferred from that failure alone.

## R3

Five test modules explicitly recognize already approved MacIntel support beside
existing Linux rules: OpenCode capability/activation, Pi public metadata, and Agy
candidate/writer capability expectations. The original negative branches and all
common functional/history/owner/uncertain-send/receipt checks stay intact. Tests
use their approved OS/machine inputs, not a copied runtime capability boolean.
No runtime capability, requirement, adapter or Native guard is changed.

A module-local MacIntel-input [baseline](modeled-baseline.json) reproduces all six
stale assertions over ordinary LinuxARM metadata/fake operations. The same inputs
pass all six corrected cases. This is a test-predicate model, not Darwin kernel
execution. Existing source gates are independently evaluated as18pure predicates
covering supported and unsupported OS/machine pairs without imports/Native queries.
Actual MacARM and LinuxARM affected-file runs each pass256tests. All other module
statements remain exact by whole-source controls.

## R4

The guarded helper counter kept the same PID/birth/parent and initialized-response
proof, then compared full cmdline to a configured virtualenv Python path. Hosted
Mac returns a framework Python.app argv0; lexical argv0 equality is not executable
identity. The fixture now requires actual kernel executable to be the parent's
Python executable, configured command to name the current interpreter, and exact
argument tail. PID/birth/parent, cwd/environment, original stdin/stdout protocol,
post-ready failure, closed stderr capture and existing deadlines remain unchanged.
No new helper process/wrapper or actual launch command is introduced.

Four [ordinary Mac actors](mac-exec-counter.json) and the same [Linux actors](linux-corrected.json)
exercise nominal/canonical argv0 positive cases, changed-tail refusal and a foreign
cat executable spoofing Python argv0. Kernel identity and tail checks refuse the
latter two; all actors exit normally0. This is not a framework launcher or Native
replay: the original hosted failure supplies that argv0 observation, while the
actual current guarded-helper test supplies the full unchanged protocol checks.

## Checks and reproduction

[Verification](verification.json), [five whole-source controls and18pure gates](source-controls.json)
and [Linux cleanup](linux-cleanup.json) preserve provenance. Mac256PASS4.40s;
Linux256PASS4.91s, modeled six casesPASS0.38s; Ruff/format332/requirements PASS.
No full-suite, package rebuild, image build/provisioning or Native/inference replay.

From works/:

```
uv run --locked pytest tests/integration/test_interfaces.py tests/integration/test_pi_public.py tests/unit/test_activation.py tests/unit/test_antigravity_history.py tests/unit/test_antigravity_write.py tests/unit/test_claude_channel_failure_capture.py -o addopts='' -q
uv run --locked python ../probes/TASK-016/check_python_exec_identity.py
uv run --locked python ../probes/TASK-016/check_portable_platform_exec_source.py
```

For the ordinary LinuxARM expectation-input counter, use a coherent current
installed runtime plus repository tests and run
`uv run --locked python ../probes/TASK-016/check_mac_capability_expectations.py`.
The counter against frozen39e test files fails six stale assertions; no Native client is invoked.
Existing Linux image identity and accepted334e runtime wheel are recorded in cleanup.
An initial container mixed copied source imports with an older installed runtime:
two guard-dependent tests correctly refused it. Installing the exact accepted
wheel offline/no-deps and removing source PYTHONPATH made the runtime coherent;
no installation guard changed. The foreign-actor counter also needed a real stdout
readiness handshake before inspecting process facts. Earlier intermediate outcomes
are retained in verification instead of attributed to product defects.

No Native/local client/help/version, hosted retry/Release dispatch, tag/publication
or settings change. Original review before manager's one coherent correction head;
current fullCI39 remains failed and R5 is a separate source/evidence investigation.
