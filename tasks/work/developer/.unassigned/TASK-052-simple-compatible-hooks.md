---
id: TASK-052
title: Simplify hook invocations for all harnesses and preserve compatible contracts
priority: 1
points: 5
worker: developer/1
reviewer: reviewer/1
change: CHANGE-013
specs: ["git-harness/FEATURE-006#R1", "git-harness/FEATURE-006#R3", "git-harness/FEATURE-006#R6", "git-harness/FEATURE-003#R6", "git-harness/FEATURE-011#R5", "git-harness/FEATURE-011#R7"]
depends_on: ["TASK-050"]
---

# Objective

Implement the explicit owner decisions in CHANGE-013 for all five harnesses:
simple direct callback commands, no package version/hash admission, and backward
compatible supported hook contracts across package/native contract evolution.

## Scope

Follow the proposed complete contracts in CHANGE-013. Current stage is requirement
review/source-impact analysis ONLY; no implementation until manager records
independent requirement verification and grants the bounded source list.
Reuse current CLI/module entry points, common invocation mechanics and adapter
packages. Remove hidden package-bound checks on generated callback paths; keep
unrelated private owned-launch helper validation and actual lifecycle identity.
Native plugin/extension behavior remains in its existing resources. Owner will
manually delete old integrations and run config; do not implement migration or
rewrite owner files. No startup timeout change, new transport/public framework/
process/dependency, release/version change or speculative compatibility registry.
Coordinate with TASK-051 before modifying shared Codex registration/launch/error
files. Preserve its evidence and the released TASK-050 source/evidence.

## Acceptance criteria
- [ ] Independently verified owner-approved CHANGE-013 and manager bounded implementation grant are recorded before code edits.
- [ ] All five generated hook/callback command paths use a simple direct installed invocation, without inline programs or package version/hash/path binding checks; package upgrades at the same entry-point location do not invalidate them.
- [ ] Previously supported and newer compatible hook payloads work under the same essential-data/lifecycle contract; optional field changes warn and continue, essential missing data gives a clear operation error.
- [ ] Selective config merge, stable command recognition, installed entry points, native trust and original ownership/delivery/history/stdout/lifecycle behavior pass meaningful existing-home controls and required isolated latest-client mock acceptance.
- [ ] Documentation explains the new behavior and owner-managed reset; no old-inline migration, new framework or unrelated behavior change is introduced. Independent final acceptance covers exact source and evidence.

## Execution

## Review request

## Review

Reviewer/1 REQUIREMENT REVIEW PASS (2026-12-15), independent CHANGE-013 draft-only review against direct owner decisions/base7f34bbe3a577287cc72425e1553ad3b749108b4a. No material findings or unresolved product decision. All5 direct callbacks/no inline or hidden package-fingerprint admission/stable supported contracts/manual reset-no oldinline migration/KISS-SOLID align; actual runtime/session/target/receipt/native trust/stdio/history/internal-format protections remain. Current3contracts equal base, scenario absent at base, Gherkin/feasibility inspected; no source/current/draft edits/tests/Native/CI/pub or task transition. [Requirements verdict](../../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/REQUIREMENTS-REVIEW.md), [exact hashes/base/diffs](../../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/requirements-verification.json). Canonical five-file draft SHA256 `dea34accb9b161bedf7c659af5d79afa3edbad3d60fcb5fb8ccc3d796e18ae59`. Exact reviewed file SHA256:

- CHANGE.md: `8a43984a6962574bd9ab83569b9e2038ed8d185c71b3a59cafcd2ae2b1866a1b`.
- git-harness/FEATURE-003.md: `2d3019315e94f63e3a5d8c419bb9d6d64d16c6bdd53ce424ca475ea3ddaad9a9`.
- git-harness/FEATURE-006.md: `8937098b751e637501839bd7f1d65a133d3f6722471fdebf73508bcc1bb4055b`.
- git-harness/FEATURE-011.md: `4164c2e1ecf4521dbd3e2440033577c7227c327b5510d0a983f55afc87dc3ff7`.
- git-harness/scenarios/FEATURE-006-compatible-hooks.feature: `99a798066d53a15b035938afe03e96cd144ebf37e51dfa333fc49e952c23b04e`.

PASS applies only to these bytes. Manager records accepted/approved revision and bounded implementation source grant; no repeated owner confirmation or implementation authorization is supplied by reviewer. TASK052 stays in its current queue, points5/AC boxes unchanged; AC1 also needs the future manager grant. Private helper scope exclusion never exempts a hidden check reached from the hook path. Existing developer relay carries actionable final.

## Decisions

Manager allocated TASK-052 for the owner's explicit all-harness decisions; five
points initially. TASK-051 remains separate bounded startup diagnosis. The owner
will manually remove old hooks before using the new release. No code/migration
for old inline-script compatibility is required. Keep KISS/SOLID by reusing the
existing interfaces; no method/process/principle duplication in role files.


### Manager requirement review request

Reviewer/1 independently verify CHANGE-013 complete three-file replacements and
Gherkin examples against the owner's explicit decisions/clarifications. Check all
five command/plugin callback paths, removal of hidden package-bound hook gates,
stable supported contracts, manual reset/no migration and preserved functional
lifecycle behavior. Current approval is owner-direct decisions; report any draft
material expansion or ambiguity before implementation, not speculative extras.
Review only; do not edit proposed/current contracts or product source. Persist
concise findings/verdict in this task Review with exact draft hashes. No Native,
CI or release. Manager will record accepted revision and bounded source grant.
