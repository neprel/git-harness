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
- [x] Opening gives immediate concrete purpose, supported fiveharnesses and a compact GitHub-compatible Mermaid overview near the top; no unsupported capability/safety/completion claims.
- [x] RootREADME is noticeably shorter and easier to scan than current version, using bullets/items, clear concise headings and a few readable examples. Preserve useful cases but remove dense duplication; no arbitrary word quota or comprehensive CLI reference.
- [x] Installation/start path and release statements match published1.0.7/current CLI. Existing guides carry advanced setup/history/trust/mode details with valid links; concise overview retains essential distinctions without long paragraphs.
- [x] Proportionate link/anchor/example/Mermaid consistency checks pass and independent reviewer accepts exact docs revision. No Native/fullmatrix/package release is required for this editorial task.

## Progress
COMPLETED: exact reviewed root-onlyREADME e2a6686855cf60c0b06642887298abde195bb338 is now publicmain. Compact Mermaid is restored near the top, published quickstart and scannable bullets/cases retained; text695→325words/95→74lines, detailed operational explanations linked. Obsolete1.0.6featurewarning removed.16local links/anchors,4shellblocks,5actualCLIparse forms/current1.0.7 consistency/diffchecks PASS; existingmmdc renderedSVGusinginstalledChrome/disposableprofile/noinstallation. Independent reviewer/1 all4ACs PASS/zero findings. No furtherimplementation/review required.

OnlyrootREADME changed from priorpublic918; product/workflow/version/tag/distributions unchanged, no newrelease/build/Native/branch/PR. Qualifiedv1.0.7 remains exacta5. Git-onlynormalfastforwardpush againserverwarned7expectedchecks; preservewarning/no releasegatewaiver or claimordinaryautoCI completed. No CI/Native/matrixrerun was imposed for this editorial task. Localmain merge preserves reviewedsource/taskhistory; sharedindex/ownerframework/LICENSE/evidence untouched.
Mind: reused NORM001/root-history/currentacceptedCLI/docs and scopedrender evidence; capture none (direct presentation correction, no newgeneralmechanism).

## Estimation
Initial/current manager2, resolved by manager within editorial planning authority. This is a nonrelease documentation task, so the release-scope developer/reviewer estimation prerequisite does not apply; no reviewer agreement is fabricated. One-page restructuring plus current Mermaid/use-case/example consistency is broader than TASK088(1,two literal fragments), materially narrower than TASK083(3,thirteen guides). No runtime/protocol/Native uncertainty. Preserve2 unless materialscope changes, not elapsedtime. Independent technical review remains required.

## Review request
Initial submission through review/.unassigned, intended reviewer/1. Review exact `918abd3d..e2a66868` root-only diff for first-look readability, diagram meaning and truthful published quickstart. Reuse the adequate linked-guide/CLI and rendered Mermaid checks above; no Native or release replay. All other docs/product files are unchanged. Corrections go directly to original reviewer.

## Review
ACCEPT, reviewer/1, exact `e2a6686855cf60c0b06642887298abde195bb338` atop public918abd3d. All four ACs PASS, zero BLOCKER/DEBT/SUGGESTION. Entire rootREADME and one-file source diff independently reviewed; live bytes equal exact revision, root-only scope/diffcheck PASS. Owner-authorized root exception and nonrelease2 manager-resolved estimate preserved; no fabricated reviewer estimation agreement.

Opening now states a concrete purpose and all five clients, then a compact four-part Mermaid distinguishing caller/automation/CLI-MCP/history/session routing. Diagram claims match existing public behavior without promising inference/completion/universal support. Short headings and readable bullets preserve useful cases; normal published installation, same-project target defaults, saved reminder and exit-before-switch examples are accurate for1.0.7. Obsolete unpublished-feature warning removed. Admission/uncertainty, saved stop/removal, explicit Git history inclusion/losses/private accounts and configured support boundaries remain concise or linked. Deep details stay in existing guides; the editorial reduction is clear without using a word quota as a gate.

All16 local targets/anchors independently checked. Reused adequate submitted four shell syntax blocks/five actual parser forms and actualexistingmmdcSVG rendering with disposable installedChrome; no repeated render/browser/profile mutation/Native/test/build/package/release verification justified. Current published1.0.7 availability/source context already independently verified during release; rootdocs change leaves product/workflows/version/tag/distributions untouched. Otherfiles unchanged. No publication/safety safeguard weakened or new product criterion introduced.

Manager owns closure and authorized Git-only integration. Verdict/move committed before handoff with shared index/owner edits preserved; reviewer task work stops.
Mind: reused NORM-001/QUALITY/task-verify and accepted CLI/history/MCP/scope context; capture none (routine concise visual documentation, no new reusable finding).

## Decisions
Owner directsource (2026-12-23): rootREADME cases are good, but it lost Mermaid and has too much text; make short/concrete/visual/readable with bullets/items, understandable at first look. This authorizes the editorial correction without a new spec-change packet, release, questionnaire or generic approval. Manager owns Git-only integration after independentacceptance; preserve owner/framework/LICENSE/index/sourcehistory and current1.0.7tag/distributions. No publication or Native work follows from this assignment.

Manager initialreviewrouting: exacte2a66868 ONLYrootREADME versuspublic918; assign reviewer/1 independent first-look readability/Mermaid/concise cases and truth review. Adequate16links/4shell/5CLIforms andactualexistingrendererSVG evidence maybereused; no repeatedrender/Native/fullCI/package/newrelease gate. Scopeownerroot-only and nonrelease2managerresolved preserved. Normaldirectcorrectionloop afterinitialreview, Git-only managerintegrationafterACCEPT.

## Closure
Manager CLOSED after independent reviewer/1 ACCEPT exacte2a66868, all4ACs checked/zero findings; initial/currentmanagerresolved2 retained, nonreleaseeditorialscope unchanged. Userrequestfor short/concrete/visual/first-look readability satisfied through actualMermaid/roughly53percentwordreduction/bullets/quickstart/linkedguides, not newproductclaims. Actualpublicmain integrationverifiednormalnonforce/noadminflag/root-onlyscope; localmain sourceconsolidation retains bothparents/source/taskancestry. No newrelease needed orcreated, existing1.0.7unchanged. No debt/future finding or remainingeligiblework generated by089.
