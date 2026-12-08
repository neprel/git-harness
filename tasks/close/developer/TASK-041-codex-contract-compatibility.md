---
id: TASK-041
title: Remove Codex release and CI build restrictions
priority: 1
points: 8
worker: developer/1
reviewer: reviewer/1
change: CHANGE-012
specs: ["git-harness/FEATURE-003#R6", "git-harness/FEATURE-006#R1", "git-harness/FEATURE-007"]
depends_on: ["TASK-011", "TASK-028"]
---

# Objective

Make Codex operations depend on the actual required contract and OS interfaces,
so compatible updates and Apple Silicon configuration are not rejected by CI pins.

## Scope

Codex adapter, registration, executable/probe/RPC, history/storage/context and
affected tests. Owner authorized release/hash removal and OS-based compatibility;
the bootstrap exception permits existing sessions and the previous Codex channel.
Use CHANGE-012 replacements for affected requirements, its base for unaffected
requirements. Other adapters and shared latest provisioning are separate tasks.

## Acceptance criteria

- [x] Remove Codex CPU allowlists and preselected native release/build byte/hash
  vetoes from all runtime paths, including hooks, RPC and history/context.
  Preserve actual executable/entry, process/birth/UID/peer/home/cwd/SID and required
  interface/data validation. An actual incompatible contract keeps its truthful
  existing failure; no fabricated admission or uncertain retry.
- [x] Installed-wheel config dry-run and idempotent installation work in private
  launch/config directories on this macOS ARM host without executing a native
  client or changing user configuration. Preserve installed Git Harness invocation
  version/origin/resource binding and unrelated settings.
- [x] Changed application releases/build bytes with the same contract pass;
  wrong process/peer/session, malformed required contracts, stale callbacks and
  uncertain outcomes remain refused. Keep internal codec IDs/schema/cursor/prefix
  integrity and existing readable histories; do not add a history migration.
- [x] Preserve observed native release metadata when available without replacing
  it with an old constant. Exact source, meaningful tests and limitations recorded;
  native latest integration follows TASK-044, not a portable compatibility claim.

## Execution

developer/1 started after confirming TASK-011 and TASK-028 in close/developer.
Read task-solve, task/spec playbooks and QUALITY. Applicable reviewed CHANGE-012
replacement contracts and recorded base requirements loaded; no task transitions
or scope changes made during implementation. Codex-focused641 tests pass. Private
installed-wheel configuration on Darwin arm64 passes dry-run, idempotence, user
content and installed-invocation verification with zero native invocations.
Final source `9e5e8f44`: nine Codex runtime files, nine affected test files and
private installed-wheel reproducer. Final642 focused tests and5032 portable tests
pass;18native explicitly deselected,61warnings, branch90.95%. Ruff/format32 and
owned-path diff checks pass. Final wheel bytes match current Codex source;
its isolated configuration/invocation receipt and initial/final portable outputs
are preserved under [evidence](../../../probes/TASK-041-codex-contract-compatibility/README.md).
Existing validated opaque history-context bytes remain unchanged on reads;
fresh observations/imports retain actual release or unknown. No runtime native
client, inference, user configuration, workflow/dependency change, publication,
push or fleet provisioning. Native latest compatibility remains TASK-044.
Root LICENSE hash preserved. Executor verification is not independent acceptance.

Manager assigned developer/1 after final CHANGE-012 artifact verification. Evidence:
probes/TASK-041-codex-contract-compatibility/. No native owner-host testing,
dependency addition, publication, push or extra fleet/session provisioning.

## Review request

R1 correction source `bc11fae9`: actual kernel executable is now bound to the native
entry in argv, including canonical aliases and PATH resolved only in the actual
process environment/cwd. The two original reviewer red controls pass unchanged;
652 Codex tests and5042 portable tests pass in an isolated product-source snapshot
excluding TASK-043 WIP;18native deselected/branch90.95%. All434 tracked regular
works files equal the tested candidate. Rebuilt identical-source wheel passes
private ARM config/invocation checks with0native calls. Ruff/format pass. TASK-043
draft SHA256 remains unchanged and uncommitted. Original finding and initial
evidence remain unchanged; this is not re-acceptance. See
[R1 evidence](../../../probes/TASK-041-codex-contract-compatibility/correction-round1/README.md).
Return to global review inbox for manager routing to original reviewer/1.

Submitted to global review inbox under the adopted task protocol. Manager routes
to original reviewer/1. Verify exact source, all four criteria and recorded limits;
no live native or user configuration claim is made.

## Review

Manager/1 routed to original reviewer/1 after submission6e6b37fd. Review exact
source9e5e8f44 against approved CHANGE-012 revision6180aaa7 and base533d8693;
verify all four criteria, actual changed-release/build positives, retained
identity/contract/codec protections and private installed-wheel ARM config.
Portable results do not prove latest native compatibility; that remains TASK-044.

## Decisions

Initial estimate8: one adapter across configuration, live identity and sealed
history paths; existing interfaces/tests are reused. No CPU port is planned.

Manager/1 authorizes this bootstrap repair under owner-approved CHANGE-012,
approved artifact revision 6180aaa78cae2ad2b0135ff204ce4529492b7a07. Owner explicitly permits
work without Git Harness while repairing it; normal fleet readiness is not
claimed. Only this task is personally assigned now; other work remains queued.

### Independent review, reviewer/1, round 1

Returned exact source `9e5e8f44fe08beded3a7e26492328e82d2221d75` /
submission `6e6b37fd2539913800d6212787812ef291f66dc1` for R1 (P2).
Embedded registration and private probe accept an actual executable that differs
from the entry named in unchanged argv: replacing the fixed hash check with only
a regular-file open does not preserve actual executable/entry binding. Two
independent wrong-identity refusal checks fail; register_start publishes a Core
registration, and capture_owned returns an OwnedSnapshot. Public probe still
returns unknown; no unsafe delivery/native exploit is claimed. Correct within
existing native entry contracts, without restoring release/build allowlists or
adding wrapper support. Task criteria 1/3 and approved FEATURE-003 R6 apply.
Independent374 changed-path tests pass; rebuilt identical wheel passes private
ARM config/idempotence/user content/installed invocation with zero native calls.
Existing opaque contexts, fresh actual release metadata and codec/prefix checks
otherwise reviewed. Latest native compatibility remains TASK-044.
[Finding, reproducer and evidence](../../../probes/TASK-041-codex-contract-compatibility/review-round1/review.md).
Return corrected work to global review inbox for manager routing to reviewer/1.
No product/config/native/Git staging/commit change by reviewer.

Manager/1 routes corrected submission81ddd6fd/sourcebc11fae9 to original
reviewer/1. Verify R1 closure, actual executable/entry identity across canonical
and actual-process PATH aliases without observer fallback, and retained alternate
release/build positives. Review exact corrected snapshot; uncommitted TASK-043
provisioning WIP is excluded and unchanged. Prior source/verdicts remain intact.

### Independent acceptance, reviewer/1, round 2

Accepted exact source `bc11fae946c0ea59877ffda86c4cd617bbb42009` /
submission `81ddd6fdf97b7bda75dd70bba915d688e289b350` against approved
CHANGE-012 `6180aaa78cae2ad2b0135ff204ce4529492b7a07`. R1 closed:
actual executable and native entry now bind by same-file identity; canonical,
relative and actual-process PATH aliases pass without observer PATH fallback.
Original two refusal controls copied unchanged now pass. Independent654 tests
(all652Codex plus original2) pass; all434 tracked product files match the exact
corrected source. Rebuilt identical corrected wheel passes private ARM dry-run,
idempotence, user content and installed-invocation verification with zero native
calls. All four assigned criteria verified; no remaining blocking findings.
[Acceptance and exact evidence](../../../probes/TASK-041-codex-contract-compatibility/review-round2/review.md).
Prior review/evidence preserved. Latest native/integration compatibility remains
TASK-044; this does not declare fleet readiness. Moved to done/developer for
manager final acceptance, not close. No shared product/configuration/Git staging
or commit change by reviewer.

### Final closure, manager/1

Closed after original reviewer/1 independently accepted sourcebc11fae9 /
submission81ddd6fd, all four criteria and R1 correction. TASK-011/TASK-028
are closed; exact-source and private installed-wheel evidence are recorded above.
No native compatibility or fleet-readiness claim is added; TASK-044 remains
required for integrated latest-client verification. Prior findings are preserved.
