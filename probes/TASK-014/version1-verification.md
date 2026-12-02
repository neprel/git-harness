# Version1.0.0 source/package checkpoint

Owner-directed metadata commit29e22d3 changes only pyproject/runtime version,
uv.lock's git-harness project entry and README's current wheel example. Locked
editable metadata and console version agree1.0.0. All other dependency records,
native pins, accepted historical artifacts and the wrong-native-version0.1.0
fixture remain unchanged. No tag/publication is made.

The current conservative Pi source remains private/all public capabilities
unsupported. Base CHANGE-009 probe forwarding is approved; its proposed R1 extra
write selector/creation-origin capture remains unimplemented pending owner reply.
The source-only extension brief is probe-selection-r1-source-brief.md.

Final gates:2542portable pass on macOS Python3.13 and2542pass against the installed
1.0.0 wheel on offline Linux ARM Python3.12.12,8native deselected each. Actual
branch coverage is85.0140713% Mac and85.1313321% Linux; combined coverage is not
used as branch evidence. Ruff/format229 files pass. Build and29standard staged
distribution checks pass;28focused clean-wheel regressions pass. All91runtime
Python/TypeScript files match source/wheel/sdist. Exact artifact hashes and counts
are in version1-verification.json. No native client/SDK/model is executed.

Linux source export uses only tracked works/ and root .github/workflows files,
current working-tree bytes including corrected tests. No mounts, network none,
existing private image and dependencies, current wheel installed with uv
--offline --no-deps, container removed. See version1-linux/{linux-report.json,
linux-commands.json,full.log,coverage.json}. This is portable package execution,
not native Pi acceptance.

Retained qualified failures:

- version1-portable.log: one existing inactive-test spy rejected the new approved
  keyword. Its correction now asserts exact selected path while preserving the
  former native cwd/context checks;30focused pass in selector-correction log.
- version1-portable-r1.log:2539pass, but separately computed actual branch coverage
  was84.9672%. Added required proof/history-pin change and unknown backend lifetime
  checks; both stability-coverage log and full-r2 now verify the guards and exceed
 85% actual branches. Full-r2 is the final single-run2542 result.
- version1-linux-initial-failed/: isolated cache lacks hatchling for rebuilding an
  editable1.0.0 install. Corrected driver installs the already built exact wheel
  offline without dependencies; no network/cache provisioning is needed.
- version1-linux-incomplete-export-failed/: full installed-wheel tests exposed
  old/missing CI scripts/workflows because the first export copied only src/tests/
  lock/project. Export now includes all tracked product files and root workflows;
  current corrected run passes. Original scripts/errors/cleanup remain unchanged.

Reproduce from works/:

```
uv run --locked pytest -q
uv run --locked ruff check src tests scripts
uv run --locked ruff format --check src tests scripts
uv build --offline --out-dir dist/task014-version1
uv run --locked python ../probes/TASK-014/version1-package-check.py
uv run --locked python ../probes/TASK-014/version1-linux-check.py
```

Drivers create fresh evidence destinations; preserve/choose a new destination
when reproducing rather than overwriting the retained bundles. Native authority,
full-task acceptance and release readiness are not established by this checkpoint.
