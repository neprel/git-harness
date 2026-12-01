# TASK-018 finite event-selection correction

Manager explicitly selected this topology after original qualified17dee8d6/
d189e08e source preflight. Preserve that prior two-caller verdict/history.

CI PR: one reusable native gate, six containers/eleven unique Native nodes/one
shared cycle. Release PR: native gate and dependent release-artifact build both
skip by explicit event condition; six portable build/install jobs remain.
Release workflow_dispatch and owner-controlled tag push: native gate/all portable
checks and exact artifact build remain required, six containers/eleven nodes/
one shared cycle. Manual event cannot reach publisher; tag/identity/firstmanual/
exact artifact/OIDC policy unchanged. No native testcase skip within any executing
gate, no repeated global cycle peradapter, no additional owner gate/framework.

Only two Release job conditions plus existing workflow policy controls and docs
change. Native selection/pins/provider budgets/Docker/isolation/exit/export/absence
paths unchanged, so the original actual18Python-only orchestration controls are
reused without another run. Narrow source/event test/actionlint check requested
before corrected push; no Native/model execution in this correction.

## Independent event correction accepted — reviewer/1

Exact `0455af6b6553ffc0875e3edddce9d32416bd12e5`: qualified SOURCE/PREFLIGHT PASS.
Independent isolated snapshot `/tmp/task018-review-events-0455af6b/works`:
28 existing workflow controls PASS5.51s ([log](review-event-controls.log)),
Ruff/format changed test PASS; checksum-pinned actionlint1.7.12 exits0/no diagnostics
([log](review-event-actionlint.log)). Reproduce with locked pytest --no-cov
 tests/unit/test_ci_release.py and python scripts/lint_workflows.py from works/.

Both Release native-acceptance and dependent build have the explicit non-PR
condition. CI remains unconditional for its existing PR/main/manual triggers.
Thus a PR produces one CI native invocation:11 nodes/six containers/one global
cycle. Release PR produces zero native invocations and no release-artifact build;
its unchanged portable workflow still builds and verifies distributions in six
OS/Python jobs. Release manual/tag selects11 nodes/six containers/one global cycle
and keeps build dependencies on portable/foundation/identity/native acceptance.
Failure/skipped dependencies cannot yield a normal release artifact build.
Manual publication remains impossible under the unchanged tag-only publisher;
firstmanual1.0.0/identity/exactartifact/OIDC policy unchanged.

No selection/provider/pin/controller/Docker loop/isolation/exit/export/cleanup delta
from17dee8d6. Reuse d189e08e independent18Python-only Docker controls; no reason to
repeat them for two event conditions. Prior two-workflow topology verdict remains
historical. This corrects finite PR execution count, not actual hosted/native
acceptance. No new Native/model/replay/push/tag/publication/account action. Whole
TASK-018 and portable residual verification remain open. No source blocker for
this exact corrected event topology; root owner files and peer changes preserved.
