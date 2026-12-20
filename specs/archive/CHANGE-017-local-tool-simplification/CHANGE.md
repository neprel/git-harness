---
id: CHANGE-017
title: Simplify the complete local multi-harness release
status: applied
base_revision: d878d73e3ba81fba1e460197a84485fad8de2651
---

# Purpose

Make Git Harness a reliable small helper for local trusted-environment multiagent
and multiharness work: message, watcher, timer, cleanup and portable conversation
history. Keep the existing ten commands, five adapters and Linux/macOS support.
Preserve normal native TUI behavior. Remove implementation complexity that does
not serve these outcomes. This is the approved next patch-release scope,
not permission to redesign the public CLI or add features.

## Confirmed discovery and scope

Owner direction relayed and observed in reviewer/2's tmux pane: agreement to
simplification, followed by "it is going to be executed locally in trusted
environment". Owner then directly asked manager to define specifications/tasks
for the proposed full 59-point release. This confirms specification planning for
that functional boundary, not approval of these replacement bytes or source work.
TASK-064 contains the discovery handoff, examples and prior estimate; manager is
the sole owner interviewer. Reviewer/2 independently verifies this draft.

Engineers/agents need actual existing TUI messaging, interval/cron reminders,
file/log notifications, worker cleanup, and portable Git-based conversation
continuation. Now: correct startup/registration/switching, simplify process/local
state and thin hooks, consolidate affected test machinery, automatic selected
harness configuration, docs/CI/release qualification. Later/excluded: new clients,
commands, paid inference, hostile-local-user defense, live multi-machine sync,
automatic Git operations, new background daemon, token/LOC quotas and package
history migration tooling. Existing licenses/upstream notices remain.

Success examples: ordinary Claude starts without a broken idle MCP server;
registered harness follows actual startup; zero-turn exit can relaunch; an
inactive imported transcript with appended turns can checkpoint and switch;
Codex's observed selected main TUI remains usable despite auxiliary title threads;
portable history continues in another checkout/home/harness with the user's model;
a delayed old callback cannot stop a successor's timer; tmux paste has separately
verified Enter and uncertain delivery is not retried.

## Changes

Complete approved replacement files are in git-harness/. Apply them after the
required task closures and verification; canonical tasks track implementation. FEATURE-004 and public defaults
not explicitly listed remain authoritative at this base. Preserve all existing
R identifiers; R5 of FEATURE-003 changes from enrollment machinery to simple
local session identity. New behavioral examples do not require a new test runner
or a Cucumber dependency.

| Artifact | Operation |
|---|---|
| `specs/current/git-harness/FEATURE-001.md` | modify |
| `specs/current/git-harness/FEATURE-002.md` | modify |
| `specs/current/git-harness/FEATURE-003.md` | modify |
| `specs/current/git-harness/FEATURE-005.md` | modify |
| `specs/current/git-harness/FEATURE-006.md` | modify |
| `specs/current/git-harness/FEATURE-007.md` | modify |
| `specs/current/git-harness/FEATURE-008.md` | modify |
| `specs/current/git-harness/FEATURE-009.md` | modify |
| `specs/current/git-harness/FEATURE-010.md` | modify |
| `specs/current/git-harness/FEATURE-011.md` | modify |
| `specs/current/git-harness/FEATURE-012.md` | modify |
| `specs/current/git-harness/SPEC.md` | modify |
| `specs/current/git-harness/scenarios/FEATURE-002-local-fleet-simplification.feature` | add |

The immutable base revision above plus `base-artifacts.json` records every
current input hash/new-file absence. No applicable norms existed at planning
inspection. If norms or affected current files change before approval/application,
reconcile them; do not overwrite changed contracts. Original archived changes,
upstream evidence, research failures and Git history remain intact.

### Coordination with CHANGE-016

CHANGE-016's reviewed auto-config intent is included: explicit harness, otherwise
saved harness, otherwise error; configure only that adapter; keep config as
setup-only/dry-run; preserve trust/unrelated configuration; preview is read-only.
FEATURE-001 uses its exact proposed replacement; FEATURE-002/006 integrate the
same behavior with the simplified lifecycle. All seven reviewed auto-config
scenarios are retained: first launch, missing selection and read-only preview in
the simplification scenario file, plus the four explicitly folded saved-harness
no-op, explicit switch setup, invalid-config/no-launch and external-target cases.
No reviewed TASK-056 acceptance scenario is dropped by superseding016. CHANGE-016 was superseded without application when the owner approved017;
its reviewed content and history remain in specs/archive/CHANGE-016-run-auto-configuration.
Do not apply its overlapping replacements separately.

## Design

### Keep observable correctness; remove adversarial attestation

Use existing Python/psutil/native API observations for target, harness, SID,
process/create_time/boot and current label. Keep per-target locks, atomic writes,
actual writer detection, prefix/projection/cursor integrity, native consent and
safe delivery. Consolidate redundant ownership/enrollment proofs. No mandatory
single filename, native binary hashing, hidden GUARD program, repeated fstat
attacker checks, raw libproc structures or two-phase challenge enrollment. The
accepted rare clock-rollback/PID-reuse limitation remains. Local writable metadata
is not treated as an adversarial authentication boundary.

Process liveness, UI root selection, delivery admission and history continuity are
different observations. Do not use an extended imported file as a liveness guard
or use UI revocation as writer inactivity. Do not replace real activity errors
with automatic destructive recovery. An uncertain import still cannot be retried
blindly; retain enough existing recovery information to identify its candidate.

### Ordinary native TUI; lazy history

For this release, owner-approved Option 1 retains the proven scoped
app-server/remote-TUI launcher for Git Harness run, including custom-target,
actual launched-session and captured-original history/worker finalization.
Ordinary user-launched Codex retains cwd-resolved configured DIR/FILE registration
and live native queue messaging with explicit direct post-exit/writer limits.
Verify direct-TUI native behavior on Linux and macOS; that proof is not a default
switch or ordinary Git Harness run qualification. No separate backend is needed
merely for native messaging. Auxiliary title sessions do not invalidate the
positively associated selected conversation. Loaded/idle/direct-input metadata
is not an attached-TUI or writer-inactivity guarantee. Preserve truthful
uncertainty, direct manual sync/stop limits, verified tmux fallback only after
definite non-delivery, and no replacement session.

Claude .mcp.json stays selectively configured. Without Channels selection the
stdio helper is a valid inert MCP peer, with no ingress/notification/ownership
side effects. Explicit selection retains native consent and existing uncertain
notification semantics. Inert initialize omits experimental claude/channel;
known leading native options must not silently erase a real opt-in. Hooks perform registration/owned-worker stop, not bulk
history operations. Managed wrapper finalizes history after native exit, then
stops its captured workers. Direct-native users rely on explicit sync/next managed
run or an existing non-disruptive enabled completed-turn checkpoint; document this
change to End-hook checkpoint expectations. A normal zero-turn absence is empty
history; lost known nonempty conversation remains an error.

Use ordinary process waiting after discovery/receipt. No lifetime speed polling.
Read-only operations stay read-only. All owning helpers share target-local Python
diagnostics without redirecting the native terminal. Config reports only concise
required setup actions on normal stdout; ordinary warnings remain quiet and
content-free repeated field warnings are deduplicated per command/helper.

### Functional tests with the existing stack

Retain pytest/uv, current local mock API approaches, PTY/tmux and platform
confinement. Consolidate common native setup/terminal/provider/cleanup into a
shared runner with adapter scenario helpers, not a new framework or required LOC
budget. Container network-none plus verified loopback is Linux isolation; hosted
macOS retains its effective inherited network confinement. Do not replace the
macOS boundary with an unsupported Docker assumption. Custom syscall parsers are
not a requirement when direct owned process/network/container evidence proves the
same outcomes. Preserve original evidence and no-real-credentials/no-paid-inference.

Keep 85% branch threshold,20 synthetic codec routes, per-adapter native import/
export/current-TUI proof and one five-switch native cycle. Do not add 20 native
pairs or arbitrary short fixture/phase deadlines. Test actual imported context,
new suffix, first/later prompt and pending-response progress rather than only
exit status or full old payload equality. Native test code changes must retain
actual terminal behavior and concrete regression oracles.

## Verification

Independent requirement review covers all listed replacements, unchanged defaults,
public error semantics, current user regressions, simpler-state crash/concurrency
cases, supported native-mode feasibility, native isolation and TASK-056 overlap.
The 16 Gherkin examples are acceptance specifications; use existing pytest/native
tooling for execution. No new dependency or native experiment is authorized by
planning. Any technical gap prevents claiming its behavior ready; record exact
limits instead of weakening a guard or adding a fallback feature silently.

Required release coverage:

| Outcome | Contract | Task coverage |
|---|---|---|
| Selected-only auto-config, config required setup stdout/quiet behavior, saved selection, preview and relocation | FEATURE-001 R2/R6; FEATURE-002 R4; FEATURE-006 R1/R4/R6 | TASK-056/060/065 |
| Current harness, simple PID/boot identity, concurrency, stale callbacks and cleanup | FEATURE-002 R2-R5; FEATURE-003 R5; FEATURE-004 R3/R4 | TASK-061/066/069 |
| Appended import, zero-turn, provenance/prefix/no-duplicates and portable Git handoff | FEATURE-005 R1-R7; adapter history clauses | TASK-067/070 |
| Existing native TUI message/queue/fallback and truthful uncertainty | FEATURE-003 R2-R4; FEATURE-007/008/009/010/012 | TASK-068/070 |
| Thin hooks, idle Claude MCP, target-local diagnostics and per-command/helper field-warning deduplication | FEATURE-003 R6; FEATURE-006 R3; FEATURE-008 R1/R2 | TASK-062/069/070 |
| Functional tests, latest clients, both OS cohorts, installed resources and exact-SHA CI | FEATURE-011 R1-R9 | TASK-063/070/071 |

## Implementation records

All required work completed and independently accepted; canonical tasks are in tasks/close/. Release integration TASK-071 accepted exactbf266fdb; owner-directed CI simplification TASK-073 closed completed. Three exact-main nine-job greens and build-only Release passed; publication follows standing owner tag authority. Original task state/history remains preserved.

Original approved task definitions and subsequent planning history remain in Git
`214a4020` and the preserved approved-r1-85c52ffa snapshot. IDs, original estimates,
required outcomes and approval records are unchanged.

## Decisions and approval

Status: approved. Original R1 approval and preserved artifact identities are
recorded below; the later owner-approved Codex Option 1 disposition applies to
this working replacement. Implementation is active through the assigned tasks.
Current-spec application and publication still require their existing closure
and verification conditions.

Approved material changes: trusted-local identity in place of adversarial proof
machinery; retained scoped Codex run plus ordinary native queue with documented
direct lifecycle limits (Option 1); idle MCP without Channels; bulk history moved out of
native End hooks into explicit/switch/managed-exit sync; functional shared native
runner replacing redundant syscall evidence. Preserve ordinary mistakes/concurrency,
history integrity, native permissions and no uncertain resend.

Approval is recorded below. Before application, close the required tasks, verify
integrated coverage and reconcile affected paths/norms under rules/specs/LIFECYCLE.md.
The owner-approved combined scope superseded016 without application.

## Sources

- Owner messages and discovery/estimate in TASK-064.
- TASK-058 frozen research and TASK-059 bounded assessment: actual failures,
  preserved unknowns and scope limits, not an owner-fix certificate.
- TASK-060 corrected independent acceptance7eeca59e: selective config baseline.
- CHANGE-016 and TASK-056: reviewed auto-config history, superseded by approved017 without applying016.
- [Codex developer command reference](https://learn.chatgpt.com/docs/developer-commands#codex-queue), inspected 2026-12-18: official queue targets an existing session; no claim TASK-059 proved its ordinary-TUI applicability.
- [Claude Channels reference](https://code.claude.com/docs/en/channels-reference), inspected 2026-12-18: stdio channel/opt-in surface; inert nonchannel mode is this proposed product behavior, not a claim official docs implement it.


### Draft review return and correction R1 — 2026-12-18

Reviewer/2 returned initial packet6ce1bafc with F1–F4. Original fifteen draft
files/manifest are preserved under probes/TASK-064-simplification-discovery/
returned-draft-6ce1bafc; reviewer evidence is in reviewer-2/change-017-review.json.
F1 adds conditional both-OS ordinary Codex feasibility and an explicit preserve-
proven-managed-route/owner-decision contingency; user-launched native-unavailable
TUI retains only existing safe tmux fallback or truthful unsupported. F2 assigns
config setup output to065 and per-scope field-warning deduplication to069. F3
folds four missing auto-config scenarios into the single scenario file, retaining
all seven016 acceptance cases without another duplicate feature artifact. F4
specifies new label/original-worker retirement on same-process changed native
conversation/root SID, with the OpenCode descendant exception. N1 inert MCP
capabilities/known leading-flag recognition and N3 formal TASK-056 closure are
included. These are proposed corrections, not reviewer acceptance or owner approval.
Task points and proposed DAG remain59total/56remaining; no implementation begins.


### Owner approval and activation — 2026-12-18

Owner: "i approve", in direct reply to the independently PASSed specification
and task plan. Approved exact pre-annotation R1 packet
85c52ffabbfef69ee6296a075fbbc877a5698f00af13d787cbec9f4659b7dfde at
base d878d73e3ba81fba1e460197a84485fad8de2651. Original approved15 artifacts
are preserved in probes/TASK-064-simplification-discovery/approved-r1-85c52ffa;
owner-approval.json records the decision and independent verdict. This approval
authorizes the defined implementation/task activation, not premature current-spec
application or publication. The original accepted payload remains preserved. Later owner clarifications and
editorial planning cleanup are recorded in Git; replacement requirements change
only through the recorded approvals. Preserve existing evidence and complete
integrated closure/application before archiving017.

CHANGE-016 is superseded without application by this combined approval; retain
its full reviewed content/history in specs/archive/CHANGE-016-run-auto-configuration.
TASK-056/064 require formal independent task review/closure before their dependent
work can count them closed. TASK-065–071 are now allocated from their reserved
definitions as canonical queued tasks; existing061–063 are reconciled in place.


### Verified audit correction allocation — 2026-12-18

Accepted TASK-063 identified the background-argument defect assigned to TASK-072
(2points, dependency063 and prerequisite070). Captured Codex Environment and
OpenCode error-pipe corrections were incorporated in TASK-066's approved boundary
without changing its8point estimate. This existing-contract correction increased
the original59point plan to61; original estimates/approval remain preserved.
Canonical tasks hold completion state and detailed evidence.

### Explicit owner clarification: preserve manual SID-only init — 2026-12-18

Owner answered "preserving existing behavior" to the bounded manual-init choice.
Clarify FEATURE-002 R3 in current and this approved replacement directly: ordinary
manual explicit-SID init may save addressing metadata and return success without
a discovered native PID; check remains available:null/status:unknown/exit5 while
unresolved. No fabricated live receipt, callback authority, unrelated inherited
endpoints or bypass of existing live/uncertain replacement guards. Native hooks
and managed startup still require actual native process/session identity.
This preserves public compatibility, not a new registration mode or CLI option.

The original approved85c52ffa snapshot and base hashes remain preserved. Current
FEATURE-002 receives only this explicit minor clarification, recorded under
base-artifacts.json coordinated_current_clarifications for final application
comparison; no rest of017 is applied early. Before/after artifact hashes and the
old current/draft/base metadata are in probes/TASK-064-simplification-discovery/
manual-init-clarification. Existing scenario file now has17 scenarios including
manual descriptor-only/unknown behavior. TASK-066 is unblocked; TASK-070 verifies
this public compatibility along with live hook/run and replacement negatives.
No extra change document, task, points or general owner-approval gate is added.




### Owner release-mode disposition: Codex Option 1 — 2026-12-19

Owner explicitly approved "option 1": retain the existing scoped app-server/remote
launcher for Git Harness run, with canonical custom-target/session binding and
captured-original exit history/worker cleanup. Keep ordinary user-launched Codex
cwd DIR/FILE registration and live native queue messaging with explicit direct
post-exit/writer/manual-sync/stop limits. A private backend is not a prerequisite
for messaging. Do not replace the scoped launcher in this release or introduce
new attachment/receipt machinery to imitate missing native lifecycle interfaces.

R9 Linux direct-TUI registration/delivery/history/resume/normal exits passed
independent review; hosted verification remains separate and pending. This owner
decision addresses the independently verified target-environment, child/SID and
writer-completion interface gaps, not the superseded fixture unload prerequisite.
Preserve original approval snapshots, source receipts, returned drafts and reviews.
No new change ID, task, points or early application to current specifications.
Evidence: probes/TASK-068-ordinary-tui-integration/reviewer-2/
ordinary-pinned-source-checks-review.json and manager-r9-route.json. Remaining
TASK-068/070/071 qualification and release checks are still required.

### Applied and archived — 2026-12-20

All required TASK061–073 closures verified (TASK064 manager discovery included); final TASK071 R2 ACCEPT bf266fdb/version1.0.6. Affected current paths compared to approved base: no conflict beyond the recorded owner manual-SID clarification. Applied only the listed13 replacement/addition artifacts, retaining FEATURE004/unlisted files.

Owner follow-up CI amendment, implemented and independently accepted under TASK073: replace Intel macOS CI with standard macos-15 ARM64; explicit generous overall job/whole-case watchdogs and diagnostic stacks; preserve all6portable coverage cells/bothOSnative behavior; consolidate versions/lint/distribution work into9jobs and offline clean-install verification after online locked provisioning. This supersedes the older Intel/default360-minute clauses in FEATURE011 R8 only; no native phase quota or product behavior change. Original approval85c52ffa and snapshots remain immutable. Required-check migration verified nine reviewed names/app15368; server push warning preserved in TASK071, no technical release check waived. All3finalmain9greens and build-only Release50674099286 passed. Outcome: applied; archive sameCHANGE017 identity.
