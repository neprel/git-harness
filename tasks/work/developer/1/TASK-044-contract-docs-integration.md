---
id: TASK-044
title: Verify latest contracts and update current user documentation
priority: 1
points: 13
worker: developer/1
reviewer: reviewer/1
change: CHANGE-012
specs: ["git-harness/FEATURE-003#R6", "git-harness/FEATURE-006", "git-harness/FEATURE-011", "git-harness/FEATURE-007", "git-harness/FEATURE-008", "git-harness/FEATURE-009", "git-harness/FEATURE-010", "git-harness/FEATURE-012"]
depends_on: ["TASK-041", "TASK-042", "TASK-043"]
---

# Objective

Demonstrate current all-five contract behavior with latest clients and publishable
documentation that does not claim a fixed harness release allowlist.

## Scope

Root/works README, current works/docs and maintained specification references,
installed-package/portable/native integration and documented actual limitations.
CHANGE-012 contract application/archive remains manager authority after closure.

## Acceptance criteria

- [ ] Remove concrete harness release support tables and obsolete pinned-build/CPU
  claims from README/current user documentation, including setup, CLI guidance,
  sources/testing references. Explain actual functions/interfaces/limitations.
  Exact observed client versions remain in technical reports/manifests; retain
  Python requirements, internal schema names and historical task/archive/upstream
  evidence without rewriting them as new acceptance.
- [ ] Verify installed-package config, ownership, check/message, lifecycle,
  watcher/timer/stop and portable/native history against the approved existing
  contracts. Use the latest resolved clients in isolated Linux Docker/hosted
  macOS with private state/local mocks; no paid inference or owner configuration.
  Same per-adapter native selection and one shared cycle, no universal pair replay.
- [ ] Real latest-contract changes produce concrete findings and required adapter
  corrections, not skipped gates, old-version fallback or weakened assertions.
  Coordinate substantial public-interface/scope changes before implementation.
  Verify affected approvals/coverage for the final exact source.
- [ ] Record exact tested artifacts/results and material limits. Prepare reviewable
  patch release/install guidance for owner-started supervisor bootstrap; do not
  publish/tag, replace native sessions or install triggers without authorization.

## Execution

TASK-041/042/043 are closed. Manager assigns developer/1 the eligible integration work. Evidence:
probes/TASK-044-contract-docs-integration/. Manager coordinates hosted CI and
release selection after independent review; no independent push or dispatch.

Initial preparation: removed application release labels/build-policy text from
current READMEs/docs and native configuration guidance; raw historical evidence,
Python/internal format and Git Harness own installation pins remain. Acquisition
supports the existing GitHub job token only at the official latest API boundary;
Linux uses an ephemeral BuildKit secret and macOS a preparation-step-only env.
No token is in npm/native process environments or reports. Provisioning/CI182P;
Ruff/import formatting corrected. Existing Docker is Linux/aarch64; checked only
uv0.13.0 in its old image, zero native clients. Next build is a new latest image,
not reuse of those old clients. See probes/TASK-044-contract-docs-integration/PLAN.md.
No push/dispatch/publication or owner-native execution. Exact candidate and hosted
plan will go to manager before any such coordinated external execution.

Linux r1 acquisition complete in a new snapshot/image: actual Codex0.174.0,
Claude2.1.337, OpenCode2.4.6, Pi1.8.0, Antigravity1.5.26. Exact source hashes,
image ID and actual install manifest are in linux-r1-*.json. All5artifact integrity
and installed origin checked; job token absent from final image env/files.
The four existing offline version foundation gates all pass with actual child
network denials, fresh private state and container removal; no model inference.
Existing per-adapter acceptance then one cycle is now running serially in separate
offline containers, stopping at the first concrete failure. No owner-host native
execution or old-client fallback. Snapshot is a local preflight, not final hosted
exact-source acceptance. Current docs/CI label cleanup continues independently.
Portable first run had only one old Pi warning-text assertion; worker updated it
to required entry/uncertainty wording, preserving idempotence/user resource guards.

First concrete latest functional failure: Codex0.174.0 existing acceptance
failed in4.30s with HistoryConflict at codex/storage.py:_locate, after _index
returned no usable exact-session rollout. Current reader names state_5.sqlite;
actual missing-path cause is not yet confirmed. Sanitized failure frames/report,
actual artifact hashes, exact image/source and container removal are retained in
linux-r1-acceptance-codex.* and linux-r1-acceptance-results.json. Serial loop stopped;
no remaining adapter or cycle is claimed. Investigate actual latest storage/API
contract before any broad change; preserve original assertions and no old fallback.

Codex diagnosis and correction checkpoint: see
probes/TASK-044-contract-docs-integration/CODEX-DIAGNOSIS.md. Diagnostic-only replay
preserved the failure and found an exact matching index row only after the first
lookup; filename/schema selection was not the cause. Manager confirmed narrow
live owned-peer path capture is in scope. Correction uses existing thread/read,
original owner/peer/root validation and shared budget, then unchanged storage
checks. Cold authority unchanged. Targeted runtime/API/storage188P and Ruff pass;
native replay remains required. Prior preparation portable5116P, coverage90.93%.

Corrected portable regression:5130P/18native deselected/61warnings,90.94% total
coverage. Runtime/API/storage192P includes wrong native SID/cwd and shared budget.
The r2 unchanged Codex case passes initial queue/uncertainty/live/cold portions,
then fails resume before registration. Two diagnostic-only captures pass; no
cause is confirmed and neither erases the original failure. A small failure-only
closed exit/known-warning projection was added to the existing fixture.

Independent Claude r2: ordinary positive message after the unsent negative and
C-c clear returns deferred3/none, "session cannot safely accept input". Closed
projection saved; safe refusal is retained. Channels controller866 fails its
obsolete literal client SHA before functional assertions; corrected only to the
parent's actual verified acquisition record plus same executable/verify_client.
Remaining active fixture literal hashes are Node prerequisites or mock prompts.
Imported case submits but fixed mock rejects a request; the wait for FIXED omits
its existing unexpected-request guard and does not finish. Closed flags/routes
were captured, then only the owned container stopped/removed. This case is
aborted/incomplete, not a timed failure or pass. The route already matches the
fixture's beta=true route; request-shape cause remains unconfirmed. Existing
remaining(1) guard is now called in that loop, preserving FIXED/history checks.
Existing closed CLI diagnostics are enabled on Linux too; imported first rejected
classification exports only whitelisted reason/shape facts. Fixture224P; Ruff and
native selection completeness pass.

R3 exact product snapshot and installed source-matched wheel are recorded in
linux-r3-source.json/linux-r2-wheel.json. It derives offline from the same newly
resolved latest r1 acquisition; no older client is substituted. Codex, Claude and
OpenCode existing selections now run independently in private unmounted containers
with original confinement/resource limits. R3 results remain pending. No staging,
push, hosted dispatch, publication or owner-native execution. Root LICENSE hash
still fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341.

## Review request

Checkpoint only, not a completed submission. Source commit:
`f093d42b711200fe34f1ebd3d15f17c0765f3c8b`, exact49 paths. The task stays
`work/developer/1`. Manager granted the shared-index checkpoint window and will
route independent candidate/failure assessment before hosted execution.

Current source/artifacts/results/limits:
[RESULTS.md](../../../../probes/TASK-044-contract-docs-integration/RESULTS.md).
Proposed existing hosted execution:
[HOSTED-PLAN.md](../../../../probes/TASK-044-contract-docs-integration/HOSTED-PLAN.md).
R7 wheel SHA256 `be236afb09ce2f91551db072716758ab7544f43cc257335392b7229d19e6da48`;
111 installed source files match the recorded435-file product snapshot.

Current regression:5174portable passed/18native deselected/61warnings,90.95% total
coverage; Ruff/formatter/source whitespace pass. All5 private installed macOS ARM
configuration/invocation/idempotence/user preservation checks pass,0native calls.
Original Linux R7 selections pass Codex1, Pi1, OpenCode4, Claude Channels/import2,
and the shared five-switch cycle1. Ordinary Claude original case exits nonzero
at controller971; a single diagnostic case passes fresh/resume native0 with clean
original finalization, so the original cause remains unconfirmed. Antigravity
completed-turn case passes; delivery's current watcher reply lacks leading
characters in the actual output-only renderer. It remains incomplete after
diagnostic owned-process termination; timer had not started. No stale frame,
transport acceptance or interrupted exit substitutes for required proof.

Concrete source corrections and native-contract provenance are in RESULTS.md.
Pi native SystemMessage context now has explicit existing loss accounting with
prefix/cursor validation; no common SYSTEM schema or runtime config transfer.
Pi restored physical-origin and stable-live checks exclude only observational
client_version while retaining exact captured opaque context and actual owner.
Claude resumed supervisor preserves validated exact origin rather than refreshing
its diagnostic release. The final source includes only specific observed native
mock reminder/registry updates, not catch-all acceptance. Earlier failures,
diagnostic setup failures and interrupted runs are retained separately.

Unresolved original native gates prevent completion/queue submission. No further
repeats-to-green, push, hosted dispatch, release/tag/publication or owner bootstrap
has been performed. Root LICENSE remains byte-identical at recorded hash.

## Review

## Decisions

Initial estimate13: integrated latest-client contracts and native mock behavior
are the uncertainty; documentation should remain short and engineering-focused.

Manager integration note: TASK-043 is closed for its provisioning deliverable,
not native acceptance. Its technical report records the official Antigravity
metadata403; resolve actual latest acquisition in this integration context or
report the concrete blocker. Never substitute the old pinned release or treat
mocked metadata success as a native pass. TASK-042 remains a required dependency.

Manager metadata-only follow-up: the same official Antigravity latest endpoint
succeeds using existing authenticated gh; the original public response is in
probes/TASK-044-contract-docs-integration/antigravity-latest-release.json. Required
Linux/macOS artifacts publish SHA256 digests. No archive or native client was
downloaded/executed. This is an observation, not a release pin. If the hosted
installer encounters anonymous API rate limits, investigate normal existing
GitHub job authentication in the provisioning boundary; no old-release fallback
or new authentication service, and no real tokens passed to native test clients.

Manager/1 activation: dependencies041/042/043 independently accepted and closed. Start documentation cleanup and existing isolated latest integration preparation. Coordinate the exact source and hosted execution plan with manager before push/dispatch; no native owner-host execution, paid inference, publication, session replacement or trigger installation. Report concrete latest-contract drift; no older-client fallback or additional framework.

Manager/1 requests independent in-work candidate/failure assessment by reviewer/1: exact source f093d42b711200fe34f1ebd3d15f17c0765f3c8b and checkpoint f5edd63e0bf0950ae44c2935528a92ac03425417. This is not a complete submission, acceptance or task transition. Check approved CHANGE-012 scope, current docs, actual client metadata/identity separation, narrow fixture changes and unchanged protections. Independently inspect original ordinary-Claude exit and Antigravity current-render evidence, identify concrete defects/next minimal diagnosis and assess HOSTED-PLAN.md. Preserve all failures/limits; no green-seeking reruns, source edits, owner-native execution, push or dispatch. Record assessment under existing task probes and notify manager. Task remains work/developer/1.

### Independent in-work assessment, reviewer/1

Assessed candidate `f093d42b711200fe34f1ebd3d15f17c0765f3c8b` /
checkpoint `f5edd63e0bf0950ae44c2935528a92ac03425417`; no final acceptance or
lifecycle transition. All49 candidate hashes and435 product-manifest hashes match.
A1 (P1): Codex live-path repair rebuilds ReadHistoryRequest without cursor/dry_run.
Independent ordinary-data regression confirms direct storage rejects a changed
sealed prefix while the live-path route accepts it after dropping the cursor.
Preserve request fields/budget and verify affected prefix/delta cases before any
hosted candidate acceptance. No codec/Core weakening.
Original Claude exit971 lacks numeric pane/native exit and finalizer phase in
retained original evidence; later instrumented success does not diagnose it.
Original Agy watcher transport succeeded but exact current reply prefix is absent;
timer not started and interrupted exit is not normal cleanup. Passing agy-render
diagnostic uses R3 image, not R7. Native output versus renderer/DSR ordering remains
unproved. Assessment proposes only narrow closed-fact exit and bounded raw-output/
current-render diagnosis, not repeats-to-green or weaker oracles.
[Full assessment, source scope, hosted-plan disposition and reproducer](../../../../probes/TASK-044-contract-docs-integration/reviewer-assessment/ASSESSMENT.md).
Task stays work/developer/1. No shared product/source edits, native execution,
installation, Git staging/commit, push or hosted dispatch by reviewer.

Manager/1 coordination decision: read correction-A1/CAPTURE-PLAN.md and one-line A1 request-preservation diff. Proceed with its exact-source Codex/cycle verification and one scoped original-selection Claude/Agy diagnostic capture plus data-only renderer replay, after recording script/source/wheel hashes. This remains TASK-044 investigation, not native acceptance or requirement change. Existing waits/assertions/budgets/owner controls remain; capture outcomes and missing evidence truthfully, stop after concrete finding or explicit limitation. No new product logging API/framework, owner-native execution, push/hosted dispatch or publication.

Developer/1 A1 verification and scoped diagnosis: preserve original Codex request
cursor/dry_run when replacing session/path/remaining budget. Unchanged reviewer
reproducer fails before and passes after;194 focused and5176 portable tests pass,
18native deselected,61warnings,90.95% coverage. Corrected installed source-matched
wheel aa71ea035be1bbb0175deebbff1c36642852ea747aa50ba2d04a5b2d9696e239
passes original Codex1 and shared cycle1. The single coordinated Claude capture
has ordinary/Channels2P and imported1F at inherited exit-zero assertion; imported
numeric pane/native/finalizer capture is missing, ordinary clean0 does not
diagnose R7. Single Agy capture checkpointP/delivery incomplete watcher; verified
owned interruption only, timer not started. Complete bounded raw stream replay
matches original failed current frame exactly; DSR-race cause is not proved.
No repeats or guessed source changes; manager notified, native work stopped.
Detailed evidence/limits and immutable provenance:
[correction-A1/RESULTS.md](../../../../probes/TASK-044-contract-docs-integration/correction-A1/RESULTS.md).
Task remains work/incomplete, no hosted/push/publication; root LICENSE unchanged.

A1 exact source checkpoint: `91474956e5d0251140aa53219c52715d885be015` (two product paths).

Manager/1 requests follow-up independent assessment, task still work: source91474956e5d0251140aa53219c52715d885be015 / checkpoint8df695f0d97834d5ebe83d3d6a3be43769afa3cf, correction-A1/RESULTS.md. Verify A1 with unchanged original control and request-field/prefix preservation. Inspect captured Claude exit evidence and actual Agy ordered terminal stream/replay for the smallest demonstrated next correction or precise missing capture boundary. No additional native runs, speculative frameworks, source/oracle/status changes or acceptance of incomplete gates. Preserve historical evidence and distinguish original candidate gates from instrumented diagnosis. Notify manager with concrete findings.
