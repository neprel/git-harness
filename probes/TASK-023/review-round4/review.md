# TASK-023 independent acceptance, round 4

Reviewer/1, thread `01a220e2-cf30-7a21-bd3d-cc2b16bdf087`, 2026-11-28.
Exact product `d87f5644b6f6529267c44810bf2019c545954fe7`, evidence `c17a74f`, submission `626b2ee`.
**Accepted: optional common foundation. R1, R2 and R3 resolved.**
Native adapters/support, TASK-018 and native integration proof are not accepted.

## Correction and regressions

Inspected the complete two-line shared guard change and three regression cases.
`require_current` now refuses missing enrollment for an activation-capable
adapter. Existing worker/delivery consumers therefore refuse equal missing
bindings; no new protocol or consumer-specific mechanism is introduced.

The unchanged [R3 reproduction](../review-round3/reproduce-action-downgrade.py)
now exits with typed worker refusal before publication or sending:
[result](original-action-repro.log). Its finally block terminates/reaps its
disposable child. Submitted tests separately verify delivery uncertain/no send,
no initialization, unchanged descriptor/proof and no verification after missing
binding, for legacy-shaped/file/map loss. Full tests retain ordinary legacy
adapter behavior and explicit user stop under native uncertainty.

Unchanged R2 reproduction refuses missing current entry and preserves descriptor:
[result](original-entry-repro.log). R1 real private FIFO reproduction completes
without external kills: [result](original-fifo-repro.log). Original failed
findings/evidence remain preserved, not rewritten or relabeled.

## Requirements verification

The initial implementation assessments and later exact correction reviews combine
with this final inspection; all task acceptance criteria are met in the neutral
foundation scope:

| Requirement | Verified behavior |
|---|---|
| Optional typed boundary | Exact key/owner/transaction/responder; unknown default; manual/unproved enrollment refused; native mechanics remain adapter-owned. |
| Core enrollment and durability | Final labels under lock; durable bounded intent; exact descriptor/entry CAS; staged proof and descriptor commit; challenged replies; same-binding repeated init. |
| Recovery and retirement | Exact successor recognizes lost reply; unknown retains intent; exact retired/dead abort; pending proof restaging distinct from current-entry reconstruction. |
| Replacement | Same-process exact old-revoked/new-current; competing/unknown/distinct-live and old-trigger barriers retained. R2 closes missing-entry legacy downgrade. |
| Cleanup and stop | Immutable captured callback/worker owner and fresh proof; stale callbacks cannot select newer owner. Explicit user verified-worker stop remains usable under uncertainty. |
| Read-only check | Two coherent attempts/one budget; no mutation lock or repair; correct unknown/exit5 and no-valid-snapshot behavior; real metadata FIFO regression retained. |
| Worker and delivery guards | Current-binding observation under lock; later exact expected binding. R3 refuses missing required binding; existing uncertain/no-retry behavior retained. |
| Writer/history/launch exclusions | Former enrollment identities retained as separate writer exclusions; revocation does not prove logical writer inactivity or grant materialization authority. |
| Regression coverage | Stateful neutral transition, callback, challenge/replay, CAS/crash, retirement, unknown, snapshot and metadata-loss cases exercised. |
| Portable/distribution verification | Independent exact-revision macOS/Linux full suites, lint/format/workflow/build/install and artifact source comparisons pass. |

No common client names/native protocol additions, new dependency/pin, built-in
capability or current-spec changes occur in the corrections. Built-in Codex,
Claude, OpenCode and Pi activation flags remain false. Prior native failures and
qualified component evidence remain unchanged; no native origin, responder,
admission or platform support is inferred from neutral tests.

## Independent final verification

Exported exact product with git archive into
`/tmp/git-harness-review-TASK-023-r4`; all product commands run in works/ with uv.

- macOS CPython3.13.0: **1408 passed**, one deliberate native deselection,
  8 warnings; actual branch **85.84686775%**.
  [Full log](full-portable.log), [coverage](coverage.json).
- Actual Docker LinuxARM CPython3.12.12: **1408 passed**, actual branch
  **86.04021655%**, Ruff passes. [Report](linux/report.json),
  [commands](linux/commands.json), [full log](linux/full.log). Exact image,
  archive and driver identities match submitted evidence. Network none, no
  mounts, cap-drop ALL, no-new-privileges and finite resources; container removed.
- Ruff check/format and workflow lint pass; build passes; **29 installed
  distribution checks pass**. [Commands/results](checks.json),
  [distribution](distribution.log), [build](build.log).
- All eleven foundation wheel modules and twelve sdist source/document paths
  match exact exported source bytes; both artifact hashes also match developer
  evidence. [Artifact verification](artifact-verification.json),
  [source/runtime summary](verification.json).

No product edits, native execution, inference, release or publication performed.
Owner LICENSE and peer changes preserved. Move TASK-023 to done/developer and
notify manager; current-spec synchronization/archive and any native integration
scope remain manager responsibilities under the approved workflow.
