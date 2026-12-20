---
id: CHANGE-016
title: Ensure selected harness configuration during run
status: superseded
base_revision: efdf4c158e5e9ecd24a52f6dc2a957d27b72cc98
---

# Purpose

Remove the mandatory separate config/run sequence. The owner confirmed that
config remains available for setup-only/dry-run use while run ensures the selected
harness is configured. Explicit --harness wins; otherwise select the current
harness from the selected registration; neither means a clear error.

## Confirmed discovery and scope

TASK-056 records the owner's request and confirmation2026-12-17. Actors are
terminal users/agent callers. Success is first launch, repeat or explicit switch
without a preparatory config command. Keep current registration path completion,
environment-configured names, native trust, selective merge, history, ownership,
error and read-only preview contracts. No new flag, service, dependency,
configuration store, model/session selection, native auto-trust or version binding.
Owner confirmed this discovery; concrete replacement approval remains pending.
Manager is the single interviewer; no unanswered material behavior choice remains.

## Coordinated changes

This change is explicitly coordinated after CHANGE-014 and CHANGE-015. FEATURE-001
uses approved014 bytes, FEATURE-002 approved015 bytes, FEATURE-006 current bytes.
Complete replacements preserve both predecessor changes. Do not edit predecessor
replacements or apply016 over stale current files. Before application reconcile
all required task closures, exact predecessor base/content and independent
coverage. This planning work does not alter the frozen TASK057 runtime/native
qualification or authorize implementation in its task.

| Artifact | Operation | Current base SHA256 | Coordinated content source | Source SHA256 |
|---|---|---|---|---|
| specs/current/git-harness/FEATURE-001.md | modify | 7d5f01726fa69fa91ba19c42d1fc2a940c140825e4bf1cfb595da5251811392f | specs/archive/CHANGE-014-default-history-quiet-warnings/git-harness/FEATURE-001.md | f93c5fead92e85918280d681caa0483b0cafa1198ac864ec15dafd87772171ec |
| specs/current/git-harness/FEATURE-002.md | modify | 0c218c25642e34d71d1e27dfcc991e337f4c71eb82ec593a23488326a53957da | specs/archive/CHANGE-015-portable-history/git-harness/FEATURE-002.md | 8d342fd42827633404352cf10813cabf33f70525709e84e5dcecd1d1694be009 |
| specs/current/git-harness/FEATURE-006.md | modify | 8937098b751e637501839bd7f1d65a133d3f6722471fdebf73508bcc1bb4055b | specs/current/git-harness/FEATURE-006.md | 8937098b751e637501839bd7f1d65a133d3f6722471fdebf73508bcc1bb4055b |
| specs/current/git-harness/scenarios/FEATURE-006-run-auto-configuration.feature | add | absent | absent | absent |

## Design

Reuse config's existing adapter configuration plan/validation/apply logic from
run; no duplicate CLI dispatch/merge layer or harness conditionals. Configure only
the resolved selected harness at the existing native launch directory. Share the
existing adapter-owned integration resources and file atomicity. Failed required
setup prevents native launch; do not invent a multi-file rollback framework.

## Verification

Ordinary public-command tests cover explicit fresh/saved/switch/no-selection,
missing or invalid required settings, unchanged repeat/no writes, preservation of
unrelated hooks, explicit targets/custom environment names/nested layout, preview
no mutation and unchanged standalone config. Reuse all five adapter configure
controls and meaningful installed-entry tests; add no extra native route matrix.
Existing actual launch/history acceptance supplies integrated behavior where
changed; use approved isolated mocks, no owner profiles or paid inference.

## Independent review request

Reviewer/1: inspect complete replacements/scenario against TASK056 confirmed
scope and coordinated014/015, exact target cwd/selection, single-harness setup,
selective/idempotent merge, missing/invalid configuration errors and non-mutating
print. Check no trust/dependency/flag/registry/rollback scope expansion. Record
exact hashes and verdict/findings here. No product edits/native execution. Final
owner approval of this concrete draft precedes implementation assignment.

## Decisions

Owner: "Keep `config`; make `run` configure automatically (recommended)".
This is discovery confirmation, not an invented removal of config. Keep approved
portable-history implementation separate; do not stall its existing diagnostic.
No current specification or product source changed by this draft.


## Independent requirements review — 2026-12-17

Reviewer: reviewer/1, native thread01a220e2-cf30-7a21-bd3d-cc2b16bdf087. **PASS exact four-file requirements/scenario draft; no blocking findings.** CHANGE.md before this annotation SHAd37f95954734120323ff1ab41a239b56e58e1aeb49594849c9ca0a07518b2452. This is independent planning review, not final owner approval, implementation assignment, predecessor application or TASK-057 scope expansion.

| Artifact relative to this change | SHA256 |
|---|---|
| git-harness/FEATURE-001.md | f28e21d012ed44e009f61bdd64ded17310890c51cbe26efe3b52390737966aea |
| git-harness/FEATURE-002.md | 48427ad7e4c69a855016df64eedb8fd0cf8feddf79fb5a106c19e6f2ff3c775c |
| git-harness/FEATURE-006.md | 6fbe17f08e5da620a087bdd8c3aba7784c930b3e6c376976f2245507ad9b4188 |
| git-harness/scenarios/FEATURE-006-run-auto-configuration.feature | 1fc76d452ee5a6baa173cc01ff304a7d92194e8e681d1d58e860e3c3e9ec2125 |

Compared complete replacements/scenario with TASK-056's owner-confirmed handoff. FEATURE-001 CLI/default selection, FEATURE-002 R4 and FEATURE-006 R1/R6 consistently specify explicit --harness first, otherwise selected registration's saved harness, otherwise clear error before setup/launch. Explicit selection does not override malformed registration or live/unknown owner rules. Standalone config remains available with repeatable/default-all harness selection, --config-dir and --dry-run. Normal run configures ONLY the resolved selected harness using the existing workflow, without guessing from installed clients or creating selection-only registration state.

The setup root is the effective resolved native launch directory for both managed instructions/ignore and adapter integration, equivalent to standalone config there. Caller cwd, explicit file/aliases, configured names and existing captured-origin/successor launch rules stay distinct. No recursive ancestor/sibling agent setup is introduced. Implementation must resolve that actual launch context before applying edits rather than blindly using args.launch_directory or an integration directory from another profile; the required tests explicitly cover these cases. This is an existing contract reconciliation, not a new filename/profile decision for the owner.

Unrelated user hooks/matchers/order/settings and TypeScript ownership retain existing selective/atomic-file rules. Correct repeated setup performs no writes. Invalid native data is not overwritten; required setup error prevents Native launch. run --print plans both setup and history/launch without creating config, registration, runtime/history/log state, granting trust or starting a Native client. No auto-trust, public flag/environment option, dependency, registry/service, model/session selection, hook package pin, rollback framework or new native matrix. Native I/O, quiet warnings, exact ownership/history and portable continuation remain authoritative.

Seven declarative scenarios cover fresh explicit setup, saved/no-op reuse, missing selection, explicit switch, invalid native configuration, strict preview and external explicit target. Verification adds custom names/nested layouts, selective merge, setup failure, installed entry/resources and existing all-five adapter configuration boundaries. These provide observable success/refusal/no-write outcomes without inventing a new framework or weakening normal launch acceptance.

Feasibility inspection: ConfigCommand already separates selected adapter plans, common managed FileEdits, configuration validation/temporary handling, native apply and unchanged/no-op checks through ConfigureRequest. Run/prepare already resolves selected harness and guards exact target/history/owner before launch. Share/factor that existing workflow rather than dispatching config as a second CLI or adding harness branches. Ordering must ensure prerequisites before affected Native preparation/launch and preserve existing guards and strict preview; no technical infeasibility or unresolved product decision was found. Executable behavior is subsequent approved work, not claimed by this review.

All three current base hashes match Git efdf and disk; coordinated sources match exact approved014 FEATURE001, approved015 FEATURE002 and current FEATURE006. Added scenario absent at base/current. Diffs preserve predecessor default history/quiet warnings and portable/local metadata authority. Before application predecessor closures/content/base reconciliation still apply. No diagram is required for this bounded selection/setup flow; Gherkin covers behavior.

Reviewer changed only this review annotation, planning-task Review and evidence. Four draft contents, coordinated predecessor/current contracts, frozen TASK-057 all440/runtime and LICENSE remain unchanged. No tests, source edits, Native/build/network/CI operation. Final owner approval of this concrete draft is still pending and belongs to manager sequencing before any implementation assignment; no approval is supplied on the owner's behalf.


### Predecessor lifecycle path reconciliation — 2026-12-18

CHANGE-014 and CHANGE-015 are now applied and archived after required task closure. Updated only their source-location references from changes/ to archive/; recorded historical bases and proposed replacement bytes remain unchanged. CHANGE-016 remains unapproved and is excluded from the current release implementation.


### Coordinated full-release planning — 2026-12-18

Owner requested complete simplification release specifications/tasks. Draft CHANGE-017 includes this change's reviewed selected-only auto-config intent and exact FEATURE-001 replacement, with coordinated FEATURE-002/006 lifecycle replacements. CHANGE-016 remains unapproved and preserved; do not independently apply/implement overlapping drafts. If owner approves the combined CHANGE-017 scope, record and archive CHANGE-016 as superseded without application; until then no lifecycle outcome changes. Existing review history and replacement bytes remain unchanged.


### Terminal outcome: superseded without application — 2026-12-18

Owner approved exact CHANGE-017 R1 packet85c52ffabbfef69ee6296a075fbbc877a5698f00af13d787cbec9f4659b7dfde. Combined017 retains this change's auto-config intent, exact FEATURE-001 proposed replacement and all seven acceptance cases. Archive CHANGE-016 without applying its older overlapping replacements; full draft/review/history is preserved. TASK-056 records the coordinated planning deliverable under017 and retains its original identity, points and reviewer. Current specifications are unchanged; only approved017 implementation/application may replace the overlapping paths.
