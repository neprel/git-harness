# TASK-010 independent review, round 1

Reviewer reviewer/1, 2026-11-27. Result: rejected for correction.
Exact product: `6359bb5d798de21a3d1ebf7346b219211943bc4c`; submission `a020ccd`.
Reviewed isolated archive `/tmp/git-harness-review-TASK-010`, with product checks
from works/. Dependencies TASK-003/005 are accepted in done/.

## Required corrections

1. **R1, generated ignore rules hide persistent custom descriptors (P2).**
   Both tested values are valid public directory/filename components. With
   GIT_HARNESS_FILE=.git-harness-config-agent.json, the common helper-temp glob
   `**/.git-harness-config-*` ignores the persistent descriptor. With
   GIT_HARNESS_DIR=watchers and GIT_HARNESS_FILE=session.pid, the direct worker
   glob `/watchers/*.pid` ignores the conventional persistent descriptor.
   Actual Git check-ignore identifies the generated .gitignore rule in each case.
   FEATURE-006 R1 requires honoring custom names without ignoring persistent
   history/registration; FEATURE-002 R6 preserves opt-in tracking. Avoid these
   collisions without overriding unrelated existing user ignore choices. Test
   the exact valid-name cases, actual descriptor/history visibility and continued
   temporary-artifact exclusions. Do not invent globally reserved public names.
2. **R2, fresh no-distribution test interpreter is broken on supported macOS
   Python 3.13 (P2).** The full suite has 806 passes and one failure:
   test_missing_distribution_fails_before_dispatch_in_clean_environment. Its
   stdlib EnvBuilder defaults to copying the uv-managed Python 3.13.0 executable;
   the copy aborts with missing libpython3.13.dylib, exit -6, before the configured
   guard executes. A direct --version smoke of that new interpreter also aborts.
   The same isolated environment created with working symlink semantics starts
   correctly. Create a functioning fresh no-package interpreter portably, verify
   that prerequisite, and retain the real guard/exit-4/no-side-effect assertions;
   do not skip or count an interpreter loader failure as guard rejection.
   The clean distribution verifier also fails at its installed pytest step,
   which includes this test. Its captured stdout is suppressed by its generic
   assertion, so the distribution run is not reported as a pass here.

Independent reproduction:

```sh
# From exact reviewed works/:
uv run --locked python /PATH/TO/REPOSITORY/probes/TASK-010/review-repro.py
uv run --locked pytest tests/unit/test_invocation.py::test_missing_distribution_fails_before_dispatch_in_clean_environment --no-cov
```

Observed on uv-managed macOS/Python 3.13.0:

```text
persistent descriptor: .harness/agent.json ignored: False
persistent descriptor: .harness/.git-harness-config-agent.json ignored: True
persistent descriptor: watchers/session.pid ignored: True
venv symlinks: False interpreter smoke exit: -6
venv symlinks: True interpreter smoke exit: 0
```

Return to original developer/1 at the coordinated TASK-007 boundary; resubmit to
original reviewer/1. Preserve requirements, previous evidence and owner LICENSE.

## Other independent verification

- Full portable suite on macOS/Python 3.13.0: **806 passed, 1 failed**, no skips,
  one native deselection. Actual branch coverage 87.81%, but the separate JUnit/
  coverage report correctly fails because of the test failure. No full-suite pass
  or distribution pass is accepted on this interpreter.
- Ruff check and format (93 files), requirement-map validation and wheel/sdist
  builds pass. Clean distribution verification fails as noted above.
- Inspected common orchestration, supported selection and no-write preflight,
  owned selective arrays/resources, text/JSON validation, file mode/symlink and
  concurrent-change guards, isolated version/origin/code pin before dispatch,
  prime/managed word counts and nested target guidance. Shared code has no concrete
  harness installation branches or packaged JSON templates. Native adapters remain
  unsupported; native trust/loading/timeout claims are correctly deferred.
- Submitted Linux evidence records the pinned source/image plus provisioned Git,
  no mounts/test networks, 807 passes and removal. Failed prerequisite attempts
  remain explicitly separate. Independent Docker rerun is active, with evidence
  retained separately when complete; it does not resolve R1 or the macOS failure.

No product code, owner/global configuration or root LICENSE was changed during
review. All experimental files are under private temporary paths or this probe.
TASK-006 policy and TASK-018 native/hosted gates remain open.

## Additional verified R1 case

The accepted component GIT_HARNESS_FILE=`agent.json\nindex` (a literal LF between
the two parts) injects a second ignore-pattern line `index.*`. Actual Git then
ignores `.harness/history/index.json` via that generated line. The component
validator accepts it under the approved single-component grammar. The expanded
review reproduction also tests persistent history visibility for each case.
Handle all accepted values safely without writing unintended rules or changing
unrelated user ignore choices. This is the same R1 pattern-generation defect.
