# TASK-016 read-only audit: exact CI evidence versus repeated execution

Reviewer/1 finds no independently traced owner requirement to execute the full
matrix twice for one unchanged commit. The binding release requirement is
successful tests for the exact release commit, including advertised Native gates.
Repeated execution is the current implementation of complete-gate reuse. This
read-only assessment changes no workflow/specification or failure verdict.

[FEATURE-011 R9](../../specs/current/git-harness/FEATURE-011.md) explicitly requires
successful exact-commit tests, uv build, clean distribution checks, one tested
workflow artifact and separate non-rebuilding publish job. It does not separately
say a second test execution is required after an already successful exact-commit
CI. R7 allows reuse of qualified current-pin evidence while retaining hosted gates.
The owner's first-version plan still requires the exact tested pair from a
build-only workflow run; prior CI/local archives cannot substitute for that pair.

Current R8 explicitly retains two workflow files, CI workflow_call support and
Release reuse of the complete gate. Git blame traces that paragraph to39e6798d
current-spec synchronization after TASK-028 acceptance. TASK-028 owner-clarification
entry says simpler visible workflow purpose/list, then records workflow_call as
the selected mechanism. ArchivedCHANGE-011 completion describes the owner's minor
clarification as only CI and Release. Thus there is an authoritative current
reusable-workflow contract, but no separately evidenced owner intent that unchanged
Native tests must execute again rather than their exact successful result be
verified. The current `verify: uses ci.yml` necessarily runs them again. Do not
silently delete R8/gates or present that design choice as an independent owner
product requirement. Manager should reconcile the wording/task contract before
any implementation; this audit requests no owner approval or source change.

The simplest trustworthy evidence-reuse alternative would keep CI owning every
required test and have Release verify a specific completed successful CI run for
its exact commit and expected workflow/gates before building. Existing identity/
read_json machinery can perform a small read-only check; no orchestration framework,
registry, new workflow/dependency or duplicated test definitions is needed. Bind
repository/workflow/event/head/run identity and all13required successful jobs so
an unrelated, skipped or partial run cannot satisfy it. Record the CI provenance
in the Release result. Keep current identity/version/default-branch safeguards,
build/clean-test the new workflow pair, artifact binding, manual publication skip,
OIDC separation and publish download-only exactpair. The CI workflow_call capability
can remain while the manager clarifies gate-result reuse. This is a reviewable
contract outline, not approved implementation or a new optional latest-run policy.

Changing the reuse mechanism cannot erase a known later failure or supply missing
distributions. Current Release47502346234 remains independently unaccepted pending
complete evidence; no retry/build substitution. Successful normalCI47500545970/
exact38b remains qualified evidence, not proof the repeated failed check passed.
The known failure must be assessed and any changed contract must preserve every
required criterion. No waiver, timeout increase, new Native run or next dispatch
is selected here.

Partial concrete evidence: completed Linux job145618965469 cached57014B SHA
f01afdd60a9083ed3742ce65e9a325d3499913cb75e72fd77a4a5dd4bd5df1f8, exact Release/
head identity independently checked. Closed raw log maps opencode-cases
AssertionError to cases_controller244 first-explicit launch_case ->173
checked.returncode==0. Actual nonzero code/stdout/stderr and physical cause are
unretained. Earlier binding/process/target assertions passed; following175
availability/SID check was not reached. No retained TLS/certificate cause supports
attributing this Native check to a metadata network error. Do not infer transient
startup or choose a readiness correction from the source similarity alone.

The still-unexecuted own final collector was atomically updated to reuse those
SHA-verified same-run cached raw bytes, avoiding another fetch. Same-run watcher
48764 owns collection after whole completion; old finalized collectors preserved.
Final artifacts/reports/jobs remain to be assessed. No product/spec/workflow edits,
Native/help/version/inference/replay/push/retry/Release/tagpublish/settings action.
