---
id: CHANGE-017
title: Simplify the complete local multi-harness release
status: approved
base_revision: d878d73e3ba81fba1e460197a84485fad8de2651
---

# Purpose

Make Git Harness a reliable small helper for local trusted-environment multiagent
and multiharness work: message, watcher, timer, cleanup and portable conversation
history. Keep the existing ten commands, five adapters and Linux/macOS support.
Preserve normal native TUI behavior. Remove implementation complexity that does
not serve these outcomes. This is the full proposed next patch-release scope,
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

Complete proposed replacement files are in git-harness/. Current specifications
and runtime code are not changed by this draft. FEATURE-004 and public defaults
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
No reviewed TASK-056 acceptance scenario is dropped by superseding016. CHANGE-016 remains unapproved and
preserved, not silently applied/cancelled. These overlapping drafts are explicitly
coordinated: do not independently implement/apply 016. On final approval of 017,
record the owner's chosen combined scope and archive016 as superseded without
applying its older overlapping replacements. Until then its approvals/history and
TASK-056 remain untouched except coordination annotations.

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

## Task definitions and sequencing

These are proposed task definitions/ID reservations for owner review, not active
implementation assignments. Existing task files retain their original estimates,
assignments and review history. New canonical tasks are created through task-plan
only after final specification approval under rules/specs/LIFECYCLE.md. No worker
may implement a reserved task from this draft alone. Tasks referenced as closed
satisfy dependencies only through their actual canonical close path.

Initial full scope 59points includes the original 19 exactly once. TASK-060 is now
closed after independent corrected-packet acceptance:3 points delivered,56 remain
in the proposed full scope. The 45–75 initial uncertainty range is not added task
points and does not rewrite estimates. No reliable calendar ETA follows from the
historical 2.48 summed-task-elapsed-hours/point proxy.

| Task | Points | Definition / scope | Depends on | Worker / independent reviewer |
|---|---:|---|---|---|
| TASK-056 existing | 3 | Coordinate selected-harness auto-config contracts into approved017; preserve016 review/scenarios and formal close/manager outcome before065 activation | none | manager/1; reviewer/1 |
| TASK-060 closed | 3 | Relocated-interpreter selective config; retain accepted7eeca59e scope | none | developer/1; reviewer/2 |
| TASK-061 existing queued | 5 | Remove redundant whole-binary observation while preserving simple actual process/session identity; reconcile its old proof checks to017 | approved017 | developer/1; reviewer/2 |
| TASK-062 existing queued | 2 | Apply shared Python diagnostic boundary to Antigravity owned helper | approved017 | developer/1; reviewer/2 |
| TASK-063 existing queued | 3 | Validate remaining audit claims and select concrete public-behavior regressions; no speculative fixes | approved017 | developer/1; reviewer/2 |
| TASK-064 existing | 3 | Confirm this full scope/handoff, complete replacement draft, independent review and owner decision | none | manager/1; reviewer/2 |
| TASK-065 reserved | 3 | Automatic selected-harness configuration before run/print | TASK-056, TASK-060, TASK-066 | developer/1; reviewer/2 |
| TASK-066 reserved | 8 | Consolidate local session/state/launch handling; replace activation enrollment and busy polling | TASK-061 | developer/1; reviewer/2 |
| TASK-067 reserved | 8 | Separate history continuity from liveness; lazy sync and inactive grown-import recovery | TASK-066 | developer/1; reviewer/2 |
| TASK-068 reserved | 8 | Ordinary Codex/TUI native delivery and current registration across adapters | TASK-066, TASK-069 | developer/1; reviewer/2 |
| TASK-069 reserved | 3 | Thin lifecycle integrations and inert ordinary Claude MCP | TASK-062, TASK-067 | developer/1; reviewer/2 |
| TASK-070 reserved | 5 | Consolidate native runner, preserve functional regressions, perform integrated mock-backed qualification | TASK-063, TASK-065, TASK-067, TASK-068, TASK-069 | developer/1; reviewer/2 |
| TASK-071 reserved | 5 | Docs, integrated requirements, clean packages, exact-commit CI and release preparation | TASK-061, TASK-062, TASK-063, TASK-065, TASK-066, TASK-067, TASK-068, TASK-069, TASK-070 | developer/1; reviewer/2 |

Approval of 017 is a common eligibility gate, not a fake depends_on task ID.
After approval, existing queued tasks are reconciled in place, not deleted or
silently superseded. Manager allocates no new conflicting task IDs elsewhere.
Draft dependencies above form one DAG; no implementation starts merely because
its technical predecessor is closed before 017approval.

### TASK-065 acceptance

Use the same selective configuration operation for config/run; choose explicit
harness then saved harness, otherwise error. Configure only the selected adapter
at actual launch cwd/canonical target, preserving other settings/consent. Read-only
print shows required setup without writes/native initialization. Standalone
config must print concise required native-trust and non-inherited nested setup
actions on stdout unless --quiet, keep stderr empty on success and keep ordinary
nonfatal warnings suppressed. Test normal/quiet/dry-run setup output separately
from run's interactive diagnostics. Test fresh/repeat/saved no-op/explicit switch/
invalid settings/no launch/external target and installed entry points, covering
all seven TASK-056 reviewed scenarios. No new flags or default changes.

### TASK-066 acceptance

Document minimal ignored local serialization and recovery before changing code;
retain usable existing native history bindings and public descriptor fields.
Replace activation-specific interfaces and redundant proof ledgers with direct
native session/root query and PID/create_time/boot checks. Remove hidden helper
attestation and polling after registration. Verify concurrent init/run/stop,
crash between local/descriptor writes, copied/stale PID state, delayed callbacks,
OpenCode root/descendant switching and explicit manual GC. Do not lose history or
repair genuinely ambiguous active writers by deletion. Native-dependent claims
wait for actual mock-backed verification; portable tests cover deterministic races.

### TASK-067 acceptance

Checkpoint inactive appended imports once, preserve validated imported prefix/
projection/cursor/losses and detect real divergence. Preserve identified uncertain
import recovery without a second blind import. Zero-turn normal managed exit
succeeds; known lost/corrupt history errors remain. Explicit sync, pre-switch and
managed post-exit share one operation. Cross-computer Git handoff needs no copied
native/profile/local metadata, preserves receiving model and produces exactly one
new canonical suffix. No automatic Git or native transcript mutation.

### TASK-068 acceptance

Retain the existing scoped app-server/remote-TUI route for Git Harness run in
this release, as explicitly approved by the owner (Option 1). Preserve canonical
custom-target binding, actual child/session association and captured-original
history/worker finalization. Ordinary user-launched Codex uses cwd-resolved
configured DIR/FILE registration and live native queue delivery, with direct
post-exit/writer/manual-sync/stop limits stated explicitly. A separate private
backend is not required for messaging.

Verify ordinary direct-TUI registration, queue admission/consumption,
first/later progress, history, normal exits and same-session zero-turn resume on
both Linux Docker and hosted macOS with isolated mocks. Do not claim these
results qualify ordinary Git Harness run or change the default. Retained shared
threads need not unload after TUI exit; actual child exit and truthful native
state remain distinct from writer inactivity. Preserve safe verified tmux only
after definite native non-delivery; otherwise unsupported/unknown, with no new
public selector, replacement conversation, attachment registry or process census.

Prove actual selected main association despite auxiliary title sessions. First/
later physical prompts show native progress with the mocked response held pending;
no timing threshold. Native queue addresses the current TUI and actual receiving
turn, not an offline resumed/new session. Retain current native delivery for
Claude/Pi/OpenCode/Antigravity, their truthful admission/uncertainty semantics and
verified fallback. Check registration harness after actual startup/switch and
normal relaunch. Report any mode gap for owner decision before a support reduction.

### TASK-069 acceptance

Direct module callbacks remain short and preserve native consent/stdout. Startup
registers actual identity without model prompts; native End does no bulk sync.
Foreground exit sync/cleanup retains the original label; stale callback cannot
stop a successor. Ordinary Claude MCP without Channels completes valid stdio
handshake/standard-discovery/EOF with no experimental claude/channel capability,
no ingress or notifications, while explicit Channels retains actual native
behavior and no automatic opt-in. Test unambiguous known leading native options
(e.g. model selection) and option-value/prompt ambiguity; do not silently downgrade
a real selected channel because of the old prefix-only parser. Document actual
verified ordering limits without a new general native CLI parser.

Implement content-free native-field warning deduplication scoped to each command
or long-lived helper (harness/operation/field), with no persisted registry and no
normal-output warning lines. Verify repeated fields log once in the same scope,
separate scopes remain observable, read-only commands create no log, and essential
missing data still yields its command error. Native UI and signals stay intact;
no new daemon, background history timer or registration receipt machinery.

### TASK-070 acceptance

Use shared runner lifecycle/provider/terminal/cleanup code with focused adapter
helpers, existing dependencies and real interactive terminal semantics. Replace
old private-proof assertions with public behavior regressions; no coverage gaming.
Verify effective Linux/macOS network isolation without owner state/paid inference.
Keep 20 synthetic routes, per-adapter native common-history continuation/current
TUI delivery and one all-five native cycle. Preserve exact text, prefix/order/
provenance/loss/cursor/no-duplicate, true native exits and worker cleanup, including
empty exit, stale callback, busy/approval and uncertain delivery. Retain 85% branch
coverage and source/mode/OS scoped evidence. Do not require custom syscall parsers
or arbitrary fixture deadlines where direct process/container observations suffice.

### TASK-071 acceptance

Root README remains short/engineer-oriented: capabilities with CLI examples,
get-started, official native transports/fallback limits, agent identification and
agent/spec/task development approach. CLI reference accurately covers arguments,
results, named errors, local state, lazy direct-native vs managed history and Git
portability. No concrete native release numbers in current user docs. Verify
wheel/sdist entry points/resources/licenses in clean installs. Only CI/Release
workflows, same portable criteria and native five-adapter/cycle on Linux/macOS,
latest native clients/local mocks, exact-SHA successful gates and existing Trusted
Publishing. Preserve owner publication authorization boundary; this planning
request alone does not authorize a tag/publish or local user reconfiguration.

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

After independent requirement/feasibility review, manager presents the concrete
scope and any remaining material questions to owner. Record approved artifact
hashes/revision before creating/activating new implementation tasks. Before
application, close all required implementation tasks, verify integrated coverage,
compare each affected file to base, reconcile norms and then apply/archive017.
Record016's superseded outcome only when the owner approves combined scope.

## Sources

- Owner messages and discovery/estimate in TASK-064.
- TASK-058 frozen research and TASK-059 bounded assessment: actual failures,
  preserved unknowns and scope limits, not an owner-fix certificate.
- TASK-060 corrected independent acceptance7eeca59e: selective config baseline.
- CHANGE-016 and TASK-056: reviewed auto-config requirements, still unapproved.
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
application or publication. Only status/approval/task-activation records are
added after the accepted payload; replacement requirement/scenario bytes remain
exact. Reverify changes through normal task review, preserve all existing evidence
and perform integrated closure/application before archiving017.

CHANGE-016 is superseded without application by this combined approval; retain
its full reviewed content/history in specs/archive/CHANGE-016-run-auto-configuration.
TASK-056/064 require formal independent task review/closure before their dependent
work can count them closed. TASK-065–071 are now allocated from their reserved
definitions as canonical queued tasks; existing061–063 are reconciled in place.


### Planning closure progress — 2026-12-18

After independent formal task acceptance, TASK-064 and TASK-056 are closed in close/manager. Together with configuration-only TASK-060,9 of the approved59points are closed;50implementation/verification points remain. Task estimates, approved replacement bytes and dependencies are unchanged. TASK-061 is the first assigned implementation; TASK-065 cannot start until its remaining TASK-066 dependency is closed.


### Verified audit correction allocation — 2026-12-18

TASK-063 closed after independent ACCEPT of d98cbd2e with no source edits. Confirmed background argv defect A receives canonical TASK-072,2points, depends_on063; TASK-070 depends on072. Captured Codex Environment and closed OpenCode error-pipe defects B/C are explicit acceptance additions to066's already approved helper/state boundary, retaining its8point estimate. Original estimates and59point approval record remain intact: this discovered existing-contract correction adds2points, making14scope tasks/61total,19closed/42remaining. No replacement requirement/scenario bytes changed. This is implementation planning for verified public-contract defects, not new product scope or owner-failure attribution. Coordinate shared processes.py edits before active-task reassignment; no artificial066 dependency is introduced for072.


2026-12-18 TASK-072 independently accepted and manager closed (2points). Full release61points now21closed/40remaining;066 resumes from the agreed read-only checkpoint with submitted072source protected by its accepted revision. Original59point estimate and approved requirement payload remain preserved.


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


2026-12-18 TASK-066 independently accepted442d6057 and manager closed (8points), including explicit owner manual-init compatibility. Release61total/29closed/32remaining.067 is now sole personal implementation assignment;065 also has its technical prerequisites closed and remains queued. No current-spec application or native qualification is inferred from core acceptance.


2026-12-18 TASK-067 independently accepted e75c7bda and manager closed (8points). Release61total/37closed/24remaining.065 proceeds from read-only preparation to implementation;069 is eligible after062/067 closure. Portable/Core/codec/synthetic-Git qualification is not native acceptance;068/070 remain required.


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
