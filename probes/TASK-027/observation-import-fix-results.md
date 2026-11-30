# TASK-027 isolated controller import correction

The second authorized capsule (97bbc06/98243dd3) passed TLS setup and syscall
audit controls, then failed before Scenario construction. [Controller stderr](observation-native-result-r1/controller.stderr)
records ModuleNotFoundError: tests during observation_fixture import. The -I
interpreter excludes the working directory; the controller added only its probe
directory. The pytest process had already added works/, masking this defect.

[Capsule](observation-native-result-r1/capsule.json) records all five HTTP counters0,
no rejections, controller exit1. [Driver](observation-native-result-r1/driver.json)
records export0/container_removed=true. The syscall trace has a successful Python
exec and one clone for unsuccessful file-utility PATH probes; it is not a
no-process/no-clone trace. No native executable was invoked. Import traceback and
the unchanged control flow precede Scenario/native PTY construction. Native0,
model0, no eligibility/delivery/busy/history/ordering evidence. The r1 single-run
scope is consumed; no automatic retry occurred.

The minimal correction adds the copied works/ support directory before importing
observation_fixture. It does not add works/src; product imports continue from the
installed wheel. No product, TLS, native request, consent, capability or budget
change. Only the Linux fake driver's evidence destination also changes to retain
the prior cohorts.

[New regression before correction](observation-import-regression-before.log)
fails with the same missing tests module. It starts a separate Python -I -B
process from an unrelated temporary directory with a minimal environment, loads
the actual controller via runpy under a non-main name, and forbids PTY fork.
Thus it checks real isolated imports without running Scenario or Native.
[20macOS checks](observation-import-fakes.log) and
[20exact-image Linux checks](observation-import-fake-linux/fakes.log) pass after
the correction. The Linux driver copies the same fixture/support files, installs
the unchanged wheel offline, and also retains its real Python audit/EOF check.
[Linux report](observation-import-fake-linux/report.json) records Native0/removal;
[changed-script Ruff](observation-import-lint.log) passes.

New [manifest](observation-manifest.json) SHA256
`12ec5c0a6f2f887316b00814776fed62d16451ffc384de3368d115462bdaf4d4`:
17 inputs and the same accepted837f819/wheel80d3c51/95 runtime files. Original
failed bundles remain unchanged. [Preflight](observation-preflight.md) is awaiting
original reviewer exact assessment, then NEW manager scope for a fresh r2 result
destination. No Native invocation is authorized by this correction.
Direct automatic cleanup remains absent; TASK-027 is assigned and incomplete.
