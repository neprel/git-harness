# TASK-016 read-only trace: Release gate execution versus accepted CI evidence

No architecture/workflow/specification or product edit is proposed or implemented
by this record. Current Release47502346234 is still inprogress with one known
requiredNativeLinux failure; original normalCI47500545970 accepted ea6f4e1c stays
valid history. WholeRelease completion/original independent assessment remain due.

## Approved sources

- FEATURE-011 R3 requires tests, build, packaged resources/entrypoints/licenses and
  clean installation. It does not state a required second execution of already
  successful samecommit tests.
- R7 defines real same-pin/mode Native/component/cycle behavior and private mock
  isolation, not a number of repeated executions for a release.
- R8 requires the complete portable/native/lint/version gate, only ci.yml and
  release.yml, workflow_call support, Release reuse of the complete gate, and no
  duplicated test jobs. Wording distinguishes neither code reuse nor evidence
  reuse explicitly; it does not explicitly require rerunning a successful
  exactcommit gate at every Release. Do not turn this ambiguity into a new
  product constraint without manager/owner disposition.
- R9 explicitly requires successful tests for the EXACT release commit including
  Native gates, then uvbuild/metadata/license/resource/install checks and the
  exacttestedpair artifact. Publicationdownloads only thatRelease artifact;
  owner uploads1.0.0 manually. The build/install/pair requirement is independent
  of whether prior complete samecommit CI evidence is reused.
- TASK028 owner clarification/final reconciliation (tasklines6131 onward;
  probes/TASK-028/final-reconciliation.md) explicitly implemented CI via
  workflow_call and Release verify calling it once. This is the accepted CURRENT
  wiring, not evidence that the owner independently required a second complete
  execution after a green push. ArchiveCHANGE011 completion identifies the
  owner's minor clarification as onlyCI/Release. The chosen calls currently
  duplicate execution across pushCI and manualRelease, while avoiding duplicated
  job DEFINITIONS.

## Minimum evidence for a possible reuse gate (manager decision, not new requirements)

Reuse could bind a trusted normal ci.yml run in this repository to release HEAD,
exact workflow identity/path, defaultbranch push, current runattempt and final
SUCCESS, with all13 required job identities/conclusions and no skipped gate.
The accepted exact38b packet additionally binds12reportZIPs/22reports/pins/runtime/
Native12eachOS/portablematrix/coverage and original independent acceptance.
This avoids choosing a merely similarly named, unrelated head, partial or old
attempt, skipped jobset or version-only result. Existing source at that immutable
HEAD already enforces the complete CI semantics; no generic attestation service,
new report schema or repeated Native inference is needed for this source trace.
Release identity/version/trustedtag/OIDC/publish-only guards and its actual
uvbuild+29installchecks+testedpairartifact remain required. Two workflows can
remain. Whether R8's current workflow_call sentence needs a minor clarification
is for manager/owner; no implementation or newchange artifact created here.

## Known failure caveat

Current sameHEAD Release failed one required check; it cannot be relabeled green,
discarded, or treated as evidence that the earlier accepted run covered this
failed attempt. Do not implement an anyhistoricalgreen search that silently
ignores a later required failure. Before choosing future evidence reuse, original
reviewer/manager must disposition this retained failure and the intended reuse
policy. The present failed run yields no eligible testedpair while build is
blocked; accepted normalCI is not an owner-upload artifact substitute.

## Concrete completed failure

Linux job145618965469, exact38b, record from SAMEcached57014B log SHA
f01afdd60a9083ed3742ce65e9a325d3499913cb75e72fd77a4a5dd4bd5df1f8:
OpenCode test_launch_configuration_and_nested_targets,1FAIL3PASS50.78s. Closed
facts AssertionError cases_controller.py244 first-explicit -> launch_case173:
`assert checked.returncode == 0, (checked.stdout, checked.stderr)`.
The call completed with nonzero status; exact exit/stdout/stderr/publicJSON reason
were NOTretained. Line175 availableTrue/sameSID assertions were not reached.
Earlier source waits registration.is_file thenreads/binds matching Nativeowner/
target/cwd; that is not proof of a currently successful publicprobe. Do not claim
startup/readiness/budget/availability as actualcause from this missing data.

Metadata TLS timeout occurred BEFORE first rawfetch/directorycreation; one
read-only metadata retry succeeded. Completedlog thenfetchedONCE private0700/
0600, finalcollector nowreuses exactcache withoutrefetch. No Native/Release retry,
sourcefix/push/tag/publish/settings action performed.
