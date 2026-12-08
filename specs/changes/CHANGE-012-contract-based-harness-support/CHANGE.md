---
id: CHANGE-012
title: Use actual harness contracts instead of release and CI artifact allowlists
status: approved
base_revision: 533d86938ac2e8a2869eb1b3ab9dddb941b108f6
approved_revision: 6180aaa78cae2ad2b0135ff204ce4529492b7a07
---

# Purpose

Owner-observed bootstrap failure: installed Git Harness refuses Codex configuration
on an Apple Silicon Mac because adapter capabilities are tied to a CI CPU tuple.
Read-only audit also found fixed release, binary hash/size and distribution-module
allowlists that reject otherwise compatible harness updates.

## Scope

Owner decisions on 2026-12-08 authorize removing harness release pins and binary
hash allowlists for Codex, Claude Code, OpenCode, Pi and Antigravity; tests always
use latest published releases; README/user documentation omit concrete harness
release numbers. Use Linux/macOS interfaces rather than CI CPU selection.

No new backend, provider, public option, dependency, generic compatibility
framework, history migration or unrelated security scope. No source/config changes
or owner-host native executions are authorized by this draft review step.

## Changes

Complete replacement contracts are in `git-harness/` beside this file.

| Artifact | Operation |
|---|---|
| `specs/current/git-harness/SPEC.md` | modify |
| `specs/current/git-harness/FEATURE-003.md` | modify |
| `specs/current/git-harness/FEATURE-006.md` | modify |
| `specs/current/git-harness/FEATURE-007.md` | modify |
| `specs/current/git-harness/FEATURE-008.md` | modify |
| `specs/current/git-harness/FEATURE-009.md` | modify |
| `specs/current/git-harness/FEATURE-010.md` | modify |
| `specs/current/git-harness/FEATURE-011.md` | modify |
| `specs/current/git-harness/FEATURE-012.md` | modify |

Current affected files are tracked at the recorded base. There is no other active
change affecting them. README, works/docs, runtime adapters and existing CI test
provisioning are implementation coverage, not extra contract artifacts to apply.

## Design

- Remove runtime application-release and native build allowlists, not real OS,
  executable/entry/process/peer/session, contract or history protections.
- Retain internal schema/codec/protocol versions, source-prefix integrity and
  existing Git Harness managed-resource identity. Actual native release metadata
  is observational and must not be fabricated from an old constant.
- Resolve latest official harness releases in the existing provisioning flow;
  retain normal package integrity and record actual artifacts in reports. Keep
  unrelated uv/dependency/action pins. Do not add another workflow or updater.
- Keep public docs focused on functions/contracts; preserve historical evidence.
- Current Codex macOS helpers passed existing ordinary-process kernel tests on
  arm64 without ABI changes. Native compatibility still needs isolated latest
  contract verification; do not represent these portable results as native proof.

## Verification

Independent review must check all five adapter paths, hooks/extensions, launch,
probe/send/history/context and test provisioning for hidden release/build gates.
Changed releases/build bytes with the same actual required contract must work;
wrong process/peer/session, malformed required contracts, stale callbacks and
uncertain admission must keep their existing outcomes. Verify config dry-run and
idempotent installation without changing owner configuration. Reuse meaningful
existing tests; add targeted regressions for removed artificial restrictions.
Native checks use latest clients only in isolated Linux Docker/hosted macOS with
private configuration and local fixed mocks, without paid inference. Record actual
versions in technical reports. Preserve internal format/prefix/cursor checks and
all archived/upstream evidence. No publication without owner authorization.

## Decisions

- Implementation clarification, manager/1: replacing an old global native build
  hash with a newly mandatory per-session binary-byte fingerprint is not an
  approved requirement. Preserve executable/entry and original process/session
  invariants without that replacement byte-stability veto. Existing readable
  receipts must not become invalid merely because an unrequested observation
  field was added; do not fabricate missing owner authority or add migration.
- Owner explicitly ordered release-pin/native-hash removal for all five harnesses;
  no further approval is needed for that same scope.
- Owner explicitly requires latest releases in testing and no concrete harness
  releases in README/user documentation.
- Owner permits the previous Codex message channel until bootstrap is fixed.
- After stricter adoption/readiness rules were introduced, the owner explicitly
  clarified: "мы чиним git harness поэтому сейчас работаем без него". Existing
  manager/developer/reviewer sessions may perform this repair without Git Harness;
  normal managed-fleet startup and triggers remain outside this exception.
- Independent artifact verification is complete for the nine replacement files
  at the approved revision. The owner-authorized scope is approved for
  implementation; material deviations require owner disposition.
- New task transitions remain gated by manager adoption in rules/MIGRATION.md.

## Bootstrap adoption state

Manager inspected the 40 legacy terminal task records and their original
independent approvals. Old final manager closure is recorded at ceb23719.
Their IDs, assignments and narrative/review history are preserved in close/;
worker metadata derives only from explicit developer/executor identities. No
historical points or new review evidence were invented and no filenames renamed.
All 40 IDs are unique; preserved dependencies resolve without cycles. Eleven
maintained navigation links in six Markdown files resolve to the moved records.
Only navigation targets changed in those evidence documents; raw/upstream
evidence and archived changes remain unchanged.

The normal managed fleet is not declared ready: installed Codex configuration
still fails on darwin/arm64 and current sessions are unregistered. The explicit
owner exception above permits only the authorized repair before that readiness.
No native session, trigger, user configuration or history was started or changed.

## Independent artifact verification

Reviewer/1, thread `01a220e2-cf30-7a21-bd3d-cc2b16bdf087`, verified the nine
replacement artifacts against base `ceb237196d422593a2846a3b5e9a043ef63eb1c1`.
No blocking artifact findings. The confirmed all-five correction is coherent;
actual ownership, delivery, internal format and history protections remain.
Two nonblocking wording recommendations clarify fixed native build allowlists
versus observed identity/integrity, and preserve Git Harness's own installed
invocation version/origin/resource binding explicitly. This is draft artifact
verification, not implementation acceptance, application or owner approval.
Exact content hashes, scope checks and remaining implementation/native-evidence
obligations are in the [independent review](../../../probes/FEATURE-007-bootstrap-review/CHANGE-012-artifact-review.md)
and its [manifest](../../../probes/FEATURE-007-bootstrap-review/CHANGE-012-artifact-review.json).

### Final targeted verification

Reviewer/1 verified both wording recommendations resolved and the updated base
`533d86938ac2e8a2869eb1b3ab9dddb941b108f6`. The other seven replacements are
unchanged; the affected-base delta is only the maintained TASK-028 navigation
link in SPEC.md, with no contract conflict. No blocking artifact findings remain.
Ready for manager implementation assignment within the owner-approved scope;
this does not accept implementation or declare managed-fleet readiness.
See [final verification](../../../probes/FEATURE-007-bootstrap-review/CHANGE-012-final-artifact-review.md)
and [exact hashes](../../../probes/FEATURE-007-bootstrap-review/CHANGE-012-final-artifact-review.json).
