# TASK-016: final aggregate portable/build evidence

Clean committed source `041f084cc9246c7a984cc564f6b8014724497249` passes the
aggregate portable/build checks after R1-R5 source acceptance. No further product
or workflow edit is made. This is not a hosted CI or release-artifact acceptance.

## Results

[Verification](verification.json) retains exact results and limits:

| Check | Result |
| --- | --- |
| [macOS portable](mac-portable.log), Python3.13.0 | 4748 PASS, 18 Native deselected, zero skips; 145.03s; coverage90.95% |
| [Linux portable](linux-portable.log), Python3.12.12 | 4742 PASS, 18 Native+6 Darwin-kernel deselected, zero skips; 145.47s; coverage90.95% |
| Ruff / formatting | All src/tests/scripts pass;333 formatted files |
| Acceptance map / dependency check | PASS |
| Two workflows, pinned actionlint | PASS |
| Clean-source `uv build` / distribution checks | PASS /29 checks |
| Runtime bytes |111 files identical in source, wheel, sdist and Linux installation |

Mac warnings are retained:47 SQLite ResourceWarnings and14 forkpty
DeprecationWarnings (61 total). They do not fail the configured suite; no warning
filter or source correction was introduced. Linux's successful run has no warnings.

[Distribution/source proof](distribution-source.json) verifies that all product,
workflow and specification bytes at this aggregate head equal final accepted
source345a82e4. The R1/R2 review957342a7, R3/R4 review91248b91 and R5 reviewb01fe1ae
are reused. Against failed hosted head39e, runtime, workflows, current/archive
specifications, lock and product license/notice bytes are unchanged. The21 product
paths changed since39e are the already reviewed tests, marker policy and its docs.

## Linux environment failure retained

The first full Linux run produced4733 PASS/9 FAIL in172.81s. Its
[complete tracebacks](linux-initial-environment-failure.log) and
[setup facts](linux-environment-failure.json) remain intact. My initial ordinary
container inherited umask000, making the actual synthetic profile directories0777
and correctly triggering the existing metadata permission guard. Its PID1 was
`sleep infinity` without init; ten orphan zombies remained, and worker-stop and
descendant-wait tests failed. This was not a reason to change product guards.

I recreated only my container with Docker `--init`, set umask022 before pytest so
test actors inherit it, and retained the same committed source/current wheel.
The [same nine cases](linux-environment-focused.log) then all passed in2.11s.
Only after this concrete setup correction did I repeat the full Linux suite,
which passed as recorded above. The initial failed full run was not discarded.
These checks establish the corrected environment as sufficient; they do not
independently isolate every process failure to a particular zombie.

Both runs use the existing ordinary Linux ARM image
`sha256:ddb40b77d46e11b4bdfd255b71c33dfd57f43797c444108ddf9ac812fcd15fe0`, network
disabled, two CPUs/2GiB/PID256/capabilities dropped, UID1000. Source tests are on
PYTHONPATH; the clean wheel is installed offline/no-deps into the existing uv
environment, preserving coherent parent/guarded-child product origin. The
[installed runtime comparison](linux-installed-runtime.json) confirms all111
source files exactly. No image build, provisioning or Native invocation.
[Both owned containers are removed and absent](linux-cleanup.json).

## Build and reproduction

The head was exported with `git archive` into an isolated directory; all product
commands run from its `works/`. Mac uses `uv run --locked pytest`; Linux uses
`uv run --no-sync --project /workspace/works python` in the existing image after
offline wheel installation, sets umask022, then invokes pytest with unchanged
configured defaults. No skip/coverage/timeout override.

Other commands: `uv build`; `uv run --locked ruff check src tests scripts`;
`uv run --locked ruff format --check src tests scripts`;
`uv run --locked python scripts/check_native_acceptance.py`; `uv pip check`;
`uv run --locked python scripts/lint_workflows.py`;
`uv run --locked python scripts/verify_distribution.py`.

Local build artifacts (not the final owner-upload workflow pair):

- Wheel SHA256 `334e67d27cf2fb40efb35daf03f609a4daf3e9faaa4c13b6b8eec4b28ddb0f09`
  (317968 bytes), identical to the earlier accepted runtime wheel.
- Sdist SHA256 `ea795f31dbddff3caec9a9adc0a11b7e267937ce2efcc01c5725d04f0e2fe1c8`
  (318600 bytes), includes current marker/testing documentation.

Local artifact pointer: `/tmp/task016-final-aggregate-build-location`.
Owner's root LICENSE remains SHA256
`fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341`.

Original reviewer should assess this aggregate source/evidence packet, reusing
the three independent source reviews; no redundant full replay is requested.
Manager then selects and pushes one coherent head to trigger normal both-OS CI.
TASK-016 remains WORK until exact CI, coordinated build-only Release, archive
provenance/distribution and owner handoff gates pass. No developer push/dispatch,
manual CI duplicate, Release, Native probe, tag or publication was performed.
