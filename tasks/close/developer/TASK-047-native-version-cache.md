---
id: TASK-047
title: Disable unused host uv cache in native version CI jobs
priority: 1
points: 1
worker: developer/1
reviewer: reviewer/1
change:
specs: ["git-harness/FEATURE-011#R8"]
depends_on: ["TASK-046"]
---

# Objective

Keep successful native-version verification from failing in the unrelated setup-uv post-cache step when no host dependency cache is created.

## Scope

Observed CI48500335093: all four native-version jobs passed prerequisite provisioning, offline verification and artifact upload; only setup-uv cache saving failed because setup-uv-cache did not exist. Host only uses uv tooling to prepare Docker; dependency operations run inside the existing image. Change only jobs.native-versions setup-uv enable-cache from true to false. Keep caching in jobs that use host dependency operations. No invented cache directory, new dependency, retry, timeout, workflow, product change or native test relaxation.

## Acceptance criteria

- [x] Exact workflow delta is the one native-versions enable-cache value; all matrices, functional assertions, defaults, permissions and other jobs remain unchanged.
- [x] Existing relevant workflow/release tests and actionlint pass; inspect Docker/host operations and preserve original failure evidence. No new test merely mirroring this single setting or unnecessary full-suite/native rerun.
- [x] Record exact source/review evidence and limitations for independent review. Final hosted CI is coordinated by manager; no worker dispatch/rerun/cancel/push/tag/publication or account/fleet action.

## Execution

Developer/1, 2026-12-10: exact one-value correction implemented. See [results and pinned action contract](../../../probes/TASK-047-native-version-cache/RESULTS.md), [checks](../../../probes/TASK-047-native-version-cache/checks.json), [source freeze](../../../probes/TASK-047-native-version-cache/source.json), [patch](../../../probes/TASK-047-native-version-cache/source.patch), and [four original failure log hashes](../../../probes/TASK-047-native-version-cache/original-failure-evidence.json).

Working-tree 440-file freeze `ca8346cb64ae6291f77c7e8b6274a40567548005dd45ec14b7791386214563b1` on base `18b3eab35a925294e7d4589b9fba89df189a723c`; exact source commit `92353ba1094a04758debef1a07a9600762638437`; see [commit receipt](../../../probes/TASK-047-native-version-cache/source-commit.json). Git/disk440 hashes verified after commit,439 product files unchanged; shared-index window released empty. The only changed path is .github/workflows/ci.yml, with native-versions setup-uv enable-cache false; JSON equality proves all other values unchanged. All 439 product files and LICENSE preserved. Existing relevant tests187P/0F/E/skip11.10s, existing actionlint and whitespace passed. No new tests, full suite, Native/client run, CI action, index/push/tag/publication/account/fleet action. Original active CI remains under reviewer sole observation. Final hosted qualification remains required.

## Review request

Developer/1 requests independent review of exact commit `92353ba1094a04758debef1a07a9600762638437`: one native-versions setup-uv enable-cache value, unchanged functional/permission/matrix/client/default policies and other caches, 187 existing test passes, pinned actionlint and original failure/contract evidence. No new setting-mirroring test or full/Native run. This is not hosted qualification; current original run remains reviewer-observed and the manager coordinates the next exact-head CI. No push/cancel/CI dispatch/tag/publication/account/fleet action authorized by this handoff.

## Review

### Formal independent review — reviewer/1

**ACCEPT — all three criteria satisfied; no blocking finding.** Exact92353ba1094a04758debef1a07a9600762638437/440freezeca8346cb verifiedGit+disk.
ONEworkflowpath/ONEphysicalvalue; restoring onlytargetboolean yields identical
workflowJSON. All439product files/othercaches/jobs/matrix/pins/permissions/defaults/
isolation/functional/report/cleanup steps unchanged. Original187JUnit0F/E/skip,
actionlint/evidencehashes/fouroriginalfailedjoblogs verified; no new tests run.
Pinnedaction input/post-save contract supports disabling unused cache; hostversion
jobs have no dependencywork, otherhostUVjobs retaincache. No specchange/newrule.

Old48500335093 actuallycompletedFAILURE9P4F,22reports0F/E/skip: fourversionchecks+
uploadsP thenpostcacheFAIL. Requiredfailedjobs stillblockRelease. Correctedhead
hostedCI remains manager's nextgate; oldgreen cannot substitute. Closed046dependency,
singleidentity/assignments/point1/links/LICENSE/Release/index preserved.
Accepted for atomic no-overwrite move to done/developer; managerclosure/nextpush/
exactCI/publication remain separate. No newtests/Native/CI/source/index/push by
reviewer. [Bounded formal assessment](../../../probes/TASK-047-native-version-cache/reviewer-1/ASSESSMENT.md).

## Decisions

Manager/1, 2026-12-10: authorize this minimal CI defect correction under existing owner direction to keep functional CI stable and simple. This does not change specification requirements or TASK-046 accepted release-preparation scope. Current release CI is still active with reviewer sole observer; do not cancel due to duration. Exact source/index windows remain coordinated. No new configuration-mirroring test required.

Manager/1 source window: independently verified semantic JSON diff is exactly native-versions setup-uv enable-cache true to false, workflow360e1725 and empty index. Grant developer exclusive SOURCE-only index window exactly .github/workflows/ci.yml. Verify staged onepath/bytes, commit and verify freeze/product439 unchanged, then releasewindow. No metadata/owner/product staging or push/CI/cancel/tag/publication. Existing187 tests/actionlint evidence precedes final review; current hostedrun still observed separately.

Manager/1 final review request: exact92353ba1 onepath workflow change, all440Git+disk verified/indexempty. Independently verify only native-versions cache value disabled, pinnedaction input/save behavior and original4 cachepost failures, unchanged439product/otherjobs/matrix/permissions/allverification/assertions; reuse187existingtests/actionlint. Accept to done/developer if complete; currentCI final and next exact-headCI remain separate manager gates, no newNative/fulltests/source/index/push/rerun/cancel/publication.

Manager/1 closure: independent formal ACCEPT exact92353ba1/440ca8346cb verified; original187existing tests and pinnedactionlint pass, exactONE cache setting only. Close TASK-047 preserving1point/assignments/history. OldreleaseCI48500335093 terminal9P4F (only4post-cache failures,22test reports0F/E/skip); no activewatch. Next normal main push will trigger corrected exact-headCI, still mandatory before manualbuild-only Release. No publication/tag/fleet/account action authorized.
