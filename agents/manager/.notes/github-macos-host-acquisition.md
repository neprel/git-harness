---
type: Finding
title: GitHub macOS capacity cancellation precedes job execution
description: Empty-runner macOS acquisition cancellation is an external capacity failure, not a tested product result or a job execution timeout.
generated:
  by: manager/1
  at: "2026-12-22T18:00:39.199380+00:00"
tags: [ci, github-actions, macos, availability]
---

On2026-12-22, run51097438972 attempts1/2 on public neprel/git-harness cancelled macos-15 jobs after about15minutes with empty runner_name/steps and explicit hosted-acquisition/capacity annotations; another Macportable cell succeeded. Actions is enabled and macos-15 is a supported standard ARM label. This evidence establishes no product test execution for cancelled cells, not an account quota diagnosis.

GitHub maintainer's2026-11-20 response in runner-images15291 says no machine becomes available in time; ARM macos-15/macOS26 and sometimesIntel are affected. Cancellation after15minutes is automatic and retries are not reliable; no per-label status page exists. GitHub's2026-12-13 community answer attributes peaks to growth outrunning Mac capacity, with tentative January additions/January–February improvement, not a promised recovery date. Paid larger Mac SKUs were reported less pressured; do not provision paid resources or switch platforms without authority. Global operational status does not prove label availability. Increasing workflow job timeout does not address this pre-execution acquisition outcome.

Use original job annotations and runner/steps plus current official guidance to classify ENVIRONMENT; preserve completed checks and required missing gates. Avoid blind whole-cohort retry loops or declaring Native pass from skipped execution. A selected retry is scheduling, not a code fix; changing OS/architecture/pool or using local substitute requires honest verification scope and applicable authority.

Sources: https://github.com/actions/runner-images/issues/15291 ; https://github.com/orgs/community/discussions/211885 ; https://docs.github.com/en/actions/reference/runners/github-hosted-runners ; original https://github.com/neprel/git-harness/actions/runs/51097438972/job/157796298805 . Time-sensitive capacity/plans require rechecking on reuse.

## Carried records receive new job IDs

On2026-12-23, CI51358065086 selectiveNative rerun produced attempt2 job IDs for all seven names. FivePASS records had exactoriginal started_at/completed_at/steps/runner; portableMac remained unexecuted with original cancellation time/empty steps/nullrunner, although virtualstarted_at/id/run_attempt changed. These are carried execution records, not reexecutedjobs. The actualNative rerun had newexecutiontimes. An attempt1 portablejob rerunPOST returned403 (onlycurrentattemptjobsallowed); use currentvirtualjobID when scheduling its first actualretry. Compare actualstep/executiontimestamps and artifacts, not only jobID/run_attempt, before claiming repeats orcarriedresults.

Evidence: manager/1 independentAPIcomparison repos/neprel/git-harness/actions/runs/51358065086/jobs?filter=all; oldportable158670745542, latestvirtual158682988216; publicjobIDs only, no rawNativebuffers. Applies to observedGitHubAPIbehavior, not a guarantee that every newID is carried.
