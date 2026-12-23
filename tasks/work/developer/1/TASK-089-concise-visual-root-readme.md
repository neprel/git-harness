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
Claimed by developer/1 for owner-authorized postrelease editorial work; dependency081closed and manager-resolved2point prerequisite verified. Existingroot is about100lines and still has obsolete1.0.6warning. Previousdiagram found atd17546fb (How it connects); currentbehavior includes generalMCP and savedautomation. Manager scoped this to one README, no product change/newdiscoveryquestion. Worker claims canonical work/developer/1 path and commits before implementation/handoff per taskrules.
Mind(manager): recalled NORM001 minimum complexity, existing root history and accepted docs/CLI/currentrelease; capture none (direct owner editorial correction).

## Estimation
Initial/current manager2, resolved by manager within editorial planning authority. This is a nonrelease documentation task, so the release-scope developer/reviewer estimation prerequisite does not apply; no reviewer agreement is fabricated. One-page restructuring plus current Mermaid/use-case/example consistency is broader than TASK088(1,two literal fragments), materially narrower than TASK083(3,thirteen guides). No runtime/protocol/Native uncertainty. Preserve2 unless materialscope changes, not elapsedtime. Independent technical review remains required.

## Review request
Normal initialreview/.unassigned, intendedreviewer/1; corrections directly originalreviewer. Compare exact root-onlydiff and actual old/current behavior; assess first-look readability and Mermaid meaning, reuse adequate linkedguide/CLI truths. Use existing renderer if available, but do not install dependencies/framework or invent a releaseverification gate.

## Review
Pending.

## Decisions
Owner directsource (2026-12-23): rootREADME cases are good, but it lost Mermaid and has too much text; make short/concrete/visual/readable with bullets/items, understandable at first look. This authorizes the editorial correction without a new spec-change packet, release, questionnaire or generic approval. Manager owns Git-only integration after independentacceptance; preserve owner/framework/LICENSE/index/sourcehistory and current1.0.7tag/distributions. No publication or Native work follows from this assignment.
