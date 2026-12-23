---
id: TASK-089
title: Make the root README concise visual and immediately scannable
priority: 2
points: 2
estimate_status: resolved
worker: developer/1
reviewer: reviewer/1
specs: ["git-harness/FEATURE-011#R2", "git-harness/FEATURE-001"]
depends_on: ["TASK-081"]
---
# Objective
Make the root README understandable at first glance: short concrete value, a Mermaid overview, clear bullets/items and minimal actionable examples.

## Scope
Owner explicitly requests rootREADME revision: cases are useful, but the diagram was lost and text became dense. Edit ONLY rootREADME.md, an explicit owner-authorized root documentation exception to normal works/ placement. Restore/adapt the former Mermaid overview (README atd17546fb) to current actual CLI/MCP, automation/native-session and portable-history behavior; do not preserve outdated old implementation claims. Prefer short bullets/items and a few useful use cases over wide dense command tables or long caveat paragraphs. Lead with a clear visual and practical published-install/start path; deep identity/adapter/mode/policy details belong in existing linked guides. Retain necessary truth through short notes/links, not repeated technical exposition. Remove obsolete rootwarning that assumes savedautomation/MCP are not yet published (1.0.7 is published).

This is presentation of alreadyapproved implemented behavior, not newrequirements/product/spec change. Keep rootoverview accurate; current native trust, history losses and real supported-mode limitations must not be contradicted. ProductREADME/otherguides remain unchanged unless a concrete dependency/conflict is reported first. No workflow/runtime/version/dependency/build/Native/package/tag/PyPI/newrelease/PR/branch change.

## Acceptance criteria
- [ ] Opening gives immediate concrete purpose, supported fiveharnesses and a compact GitHub-compatible Mermaid overview near the top; no unsupported capability/safety/completion claims.
- [ ] RootREADME is noticeably shorter and easier to scan than current version, using bullets/items, clear concise headings and a few readable examples. Preserve useful cases but remove dense duplication; no arbitrary word quota or comprehensive CLI reference.
- [ ] Installation/start path and release statements match published1.0.7/current CLI. Existing guides carry advanced setup/history/trust/mode details with valid links; concise overview retains essential distinctions without long paragraphs.
- [ ] Proportionate link/anchor/example/Mermaid consistency checks pass and independent reviewer accepts exact docs revision. No Native/fullmatrix/package release is required for this editorial task.

## Progress
Ready for independent review. Exact source `e2a6686855cf60c0b06642887298abde195bb338`, parent published main `918abd3dcfc597c07e67368d5523ea3eca34f3e9`; only root [README.md](../../../../README.md) changed. The overview restores a compact Mermaid near the opening, names all five clients, uses published installation and three short examples, links advanced behavior, and removes the obsolete 1.0.6 warning. Lines 95→74 and words 695→325 describe the reduction, not an acceptance quota.

Checks PASS: all 16 local links/anchors; four shell blocks through `bash -n`; five CLI forms through the actual `build_parser().parse_args()` without execution; PyPI 1.0.7 page/release files/Python ≥3.11; source-only diff and whitespace. Existing `mmdc` rendered the Mermaid to SVG using installed Chrome with a disposable private browser profile. Its default bundled browser was absent (ENVIRONMENT); no download/dependency/profile change was needed. Temporary renderer output/profile removed. Trust, admission/completion, saved-definition removal, history losses/Git inclusion and supported-mode limits remain concise or linked. No product, workflow, package, Native, tag or release operations.

Mind: recalled NORM-001 and accepted CLI/history/native-scope documentation; capture none, routine editorial application of existing knowledge. Worker verification complete; independent acceptance remains pending.

## Estimation
Initial/current manager2, resolved by manager within editorial planning authority. This is a nonrelease documentation task, so the release-scope developer/reviewer estimation prerequisite does not apply; no reviewer agreement is fabricated. One-page restructuring plus current Mermaid/use-case/example consistency is broader than TASK088(1,two literal fragments), materially narrower than TASK083(3,thirteen guides). No runtime/protocol/Native uncertainty. Preserve2 unless materialscope changes, not elapsedtime. Independent technical review remains required.

## Review request
Initial submission through review/.unassigned, intended reviewer/1. Review exact `918abd3d..e2a66868` root-only diff for first-look readability, diagram meaning and truthful published quickstart. Reuse the adequate linked-guide/CLI and rendered Mermaid checks above; no Native or release replay. All other docs/product files are unchanged. Corrections go directly to original reviewer.

## Review
Pending.

## Decisions
Owner directsource (2026-12-23): rootREADME cases are good, but it lost Mermaid and has too much text; make short/concrete/visual/readable with bullets/items, understandable at first look. This authorizes the editorial correction without a new spec-change packet, release, questionnaire or generic approval. Manager owns Git-only integration after independentacceptance; preserve owner/framework/LICENSE/index/sourcehistory and current1.0.7tag/distributions. No publication or Native work follows from this assignment.

Manager initialreviewrouting: exacte2a66868 ONLYrootREADME versuspublic918; assign reviewer/1 independent first-look readability/Mermaid/concise cases and truth review. Adequate16links/4shell/5CLIforms andactualexistingrendererSVG evidence maybereused; no repeatedrender/Native/fullCI/package/newrelease gate. Scopeownerroot-only and nonrelease2managerresolved preserved. Normaldirectcorrectionloop afterinitialreview, Git-only managerintegrationafterACCEPT.
