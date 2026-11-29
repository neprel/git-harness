# TASK-014 final source checkpoint before native preflight

Product dbe827e follows accepted source component4cac2d9, public composition7d4cec4,
missing-source21a6c3b and reviewer M1 correction dbe827e. Original reviewer closed
M1 with focused Mac/Linux tests. Full TASK-014/native acceptance remains pending.

From works/, uv run --locked pytest -q:2568passed/8native deselected on Mac3.13.
final-source-full.log. Actual branch coverage3664/4300=85.20930232558139%; combined
coverage is not used as branch proof. final-source-coverage.json records totals.

Same2568pass/8native deselected offline LinuxARM Python3.12 installed final wheel,
actualbranches85.34883720930233. final-source-linux/linux-report.json and full.log;
driver final-source-linux-check.py copies all tracked works/workflows current bytes,
installs wheel offline --no-deps, uses no host mounts/network, exports and removes
the container. No coding client/SDK/model invocation. Prior failed setup evidence
and preceding public/restore checkpoints remain separate and unchanged.

uv build --out-dir dist/task014-final-source passes. Unchanged distribution verifier
passes29checks against uniquely staged artifacts;45cleanwheel regressions pass,
all91Python/TypeScript files agree exactly across source/wheel/sdist. See
final-source-package/package-report.json, distribution.log and clean-wheel-2.log.
The eight unregistered pytest-mark warnings are from intentionally isolated
-c /dev/null clean-wheel checks, not test failures. Ruff src/tests check and224file
format pass. No dependency/nativepin changes or package publishing.

Wheel65385c81132fb67d915e7cde93e268808eebf4702cf520767b3301a5335e3c82;
sdist4d0dda20ed95406181de0a9355ca44e0c845f42e6a7e3a2a1c19a6f1d693a7e2.
Final artifacts remain under works/dist/task014-final-source; older build outputs
are retained. Root owner AGENTS.md/LICENSE are untouched and unstaged by developer.

Public capability support/tested_versions remain empty. Exact configured extension
installation is available through public configure for native preflight; this does
not bypass or change common CLI capability policy. Native finite objective/source
fake tests and hashes are in installed-core-native-preflight.md and accompanying
scripts. No native execution is cleared by these source/package results.

The earlier public-package driver initially printed a stale manual count39;
its actual clean-wheel-2.log reports44, and package-report.json/controller count
were corrected. That prior cohort predates MissingHistory/M1 and is not final proof.
