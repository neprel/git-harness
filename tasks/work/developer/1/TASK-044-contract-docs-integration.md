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

## Review request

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
