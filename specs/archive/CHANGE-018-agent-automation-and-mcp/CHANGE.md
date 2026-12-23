---
id: CHANGE-018
title: Recipient-oriented watchers, saved triggers and project-local MCP
status: applied
outcome: applied
base_revision: 2fb276209aa7a27d680c18318be00b603fecbb88
---

# Purpose

Make the owner's everyday agent workflow reliable and easy to resume: meaningful
file notifications, a single reminder after inactivity, saved automation that
survives a deliberate stop, and CLI capabilities available through project-local
MCP. Preserve the existing five harnesses, safe delivery, normal TUI/history,
single-target ownership and Linux/macOS support.

Owner source: `/Users/neprel/W/Sync/Git/Notes/Work/git-harness/enhs-2026-12-22.md`,
followed by “do it” and the five explicit discovery answers in TASK-074. This is
a proposed contract/task packet; implementation of new behavior and dependency
installation require owner approval after independent review. Current specs are
unchanged until required task closure/application.

## Confirmed discovery handoff

Actors: people coordinating native agent sessions and agents calling tools.
Success: correct recipient-relative paths; one generic quiet-period reminder;
save/stop/restart/remove automation without duplicate or foreign workers; all ten
operational CLI commands accessible as MCP tools with real interactive launch in
a new terminal; clear setup/refusal explanations and human-oriented examples.

Confirmed owner choices:
1. Event paths are relative to the target agent launch directory, e.g.
   agents/assistant/1 receives ../../../watch.txt for the root file.
2. Inactivity is generic: ONE message per quiet period, rearmed by a matching
   filesystem change. The tasks-folder example has no task semantics.
3. --save (renamed from proposed --add) saves AND starts immediately with the
   existing CLI foreground/background choice; later run restores detached.
4. --remove deletes the definition AND stops its matching verified owned worker;
   ordinary stop keeps definitions for a later run.
5. MCP run may start an interactive agent in a NEW tmux window.

Existing multiple --path and --ignore already satisfy the requested list and
exclusion capabilities; verify/document them, do not invent another list API.

Technical design bounds proposed for the reviewed packet:
- Definitions remain inside agent.json as requested, independent of runtime
  identity. Names are unique per kind; --save requires --name and --remove NAME
  identifies one saved definition. Changed configuration conflicts until removed;
  unchanged save is idempotent. No --add alias or raw-command replay.
- Input matching remains command-cwd based; persisted filesystem options are
  normalized relative to target.launch_directory for later restoration.
- Existing live-owner requirement applies to saving/starting; an offline attempt
  refuses before saving. A later operational start failure retains valid saved
  configuration and reports saved-but-not-started. Safe remove can work after
  normal exit without pretending the native session is online.
- Managed run alone restores once after actual registration, outside native
  hooks. No new startup endpoint/model prerequisite, continuous restart loop or
  daemon. Partial operational failure is diagnostic and does not kill the TUI;
  malformed setup follows existing prelaunch refusal. Preserve native exit rules.
- MCP worker tools are finite background start/check/stop operations, not a
  foreground RPC session. Target-owner lifetime persists across MCP EOF; normal
  target exit/stop remains authoritative. CLI foreground operation stays intact.

These details are presented explicitly for owner approval, not silently treated
as prior answers. Scope is otherwise now/required below; no retained later work
or promised backlog is created by exclusions.

## Scope and non-goals

Now: watcher path semantics/inactivity; saved definitions/CRUD/restoration;
stdio MCP API, explicit tmux run, selected project-local configuration for all
five current clients; clear docs and integrated qualified release.

Related current-contract corrections proceed separately in TASK-075: runpy
startup warning, lost preflight reason, fresh verified tmux metadata and truthful
deferred state. Source research proves those defects/directions, not the owner's
unretained AG/Pi/Claude failure causes. `agy` is not added as a harness alias.
Unused native profiles are not fabricated or silently initialized; required
setup is explained through existing safe preflight behavior.

Excluded: real credentials/paid inference, automatic trust/global MCP writes,
remote HTTP MCP/daemon, background history observer, task/workflow interpretation,
new native clients, arbitrary shell/exec tools, raw worker-command replay,
unsafe terminal injection, destructive history recovery, global GC changes,
native version allowlists, Windows verification or a 20-pair native matrix.

## Proposed CLI examples (not implemented in 1.0.6)

```sh
# Patterns resolve here; event paths resolve from the target agent home.
git-harness watcher --target agents/assistant/1 --path 'src/**' --path 'docs/**' \
  --ignore '**/__pycache__/**' --inactive-for 30m --message 'status?' \
  --name quiet-reminder --save --background

git-harness timer --target agents/assistant/1 --every 1h \
  --message 'Review unfinished work' --name hourly-check --save --background

git-harness stop --target agents/assistant/1  # keep saved definitions
# Later, from that agent directory:
git-harness run --harness codex              # restore after real registration
# From project root:
git-harness watcher --target agents/assistant/1 --remove quiet-reminder

# At the actual agent launch directory, selected native setup includes local MCP:
git-harness config --harness claude
```

## Changes

| Artifact | Operation |
|---|---|
| specs/current/git-harness/SPEC.md | modify |
| specs/current/git-harness/FEATURE-001.md | modify |
| specs/current/git-harness/FEATURE-002.md | modify |
| specs/current/git-harness/FEATURE-004.md | modify |
| specs/current/git-harness/FEATURE-006.md | modify |
| specs/current/git-harness/FEATURE-011.md | modify |
| specs/current/git-harness/FEATURE-013.md | add |
| specs/current/git-harness/scenarios/FEATURE-004-agent-automation.feature | add |

Complete replacement/addition files are under git-harness/. All six modified
paths exist at the base revision; the two additions are absent there. Preserve
unaffected files/R identifiers. Compare against base before application; do not
overwrite concurrent approved changes. No redundant per-file hash manifest.

## Design and dependency authorization

Reuse the existing target lock, registration/local launch receipt, installed
invocation, worker equivalent-execution lease, stop/GC, delivery and diagnostics.
Mutable definitions must not enter current-owner identity comparisons; preserve
all existing identity/endpoint/context guards. Restoration runs in Core after
fresh confirmation, not under hook deadlines/locks. Existing PID records remain
runtime-only, never executable configuration.

Use the official Python MCP SDK instead of creating another protocol framework.
**Approval of this change authorizes plain mcp>=2.4,<3 and its normal required
locked transitive dependencies, without optional extras.** Research inspected
published2.4.0 supporting modern+legacy stdio; it declares13 direct base
dependencies before transitive resolution, including protocol types, validation,
async/HTTP and authentication libraries despite stdio-only use. This cost is
explicit; it is not four existing dependencies magically providing MCP. Do not
install/add it before approval; an additional library/framework needs its own
material-scope decision. Latest dependency resolution belongs in uv.lock.

At the external MCP boundary, isolated installed CLI subprocesses may preserve
stdin/argv/cwd semantics; this is a narrow proposed exception to SPEC's internal
no-CLI-spawning rule. Existing timers/watchers still call shared delivery. New
tmux windows run the normal managed command and its existing registration,
history/finalization flow. MCP never uses its stdio as a native terminal or
assumes a backend PID proves a visible TUI.

## Verification and delivery

Use existing uv/pytest, controlled clocks, temporary homes, owned Python processes
and approved isolated native/mock-provider environments. Test meaningful races
and real I/O/lifetimes, not private filename inventories. Verify representative
MCP calls across all five current clients, with all ten operations covered by
generic/Core tests rather than a 10x5 duplication. Preserve exact result/admission
uncertainty, history suffix/no-duplicates, safe input and original-owner cleanup.

Keep the reviewed nine-job Linux/macOS ARM CI, six portable coverage cells,
>=85% branch coverage, latest official clients, offline distributions and
whole-case/overall watchdogs. Final exact-main three greens, build-only Release,
independent release acceptance and existing owner Trusted Publishing authority
remain. No new PRs, repetitive approval rounds, stage receipts or extra framework.
New feature implementation starts after independent packet review and owner
approval; TASK-075 existing-contract fixes do not wait on this change's approval.

## Proposed task plan

Historical reviewed plan reserved IDs076–081; owner approval now allocates their canonical tasks. Use initial normal review then direct
original-reviewer correction loops. All implementation uses developer/1 with
reviewer/2; manager owns remote integration/release. Existing TASK074 discovery
is5points and TASK075 corrections5points.

| ID | Deliverable and acceptance outcome | Points | Dependencies |
|---|---|---:|---|
| TASK-076 | Recipient-relative event paths and one-shot inactivity mode; matching/ignore/move/rescan/rearm/uncertain-delivery controls | 5 | TASK-075 |
| TASK-077 | Named saved trigger schema/--save/--remove and identity-safe concurrent CRUD; no duplicate/foreign worker or owner invalidation | 8 | TASK-076 |
| TASK-078 | Once-per-managed-run restoration after fresh registration; detached workers, partial failure/fast exit/no backlog/no hook blocking | 5 | TASK-077 |
| TASK-079 | SDK stdio facade for all ten operational commands, result/cancellation fidelity, background tools and explicit new-tmux run | 8 | TASK-078 |
| TASK-080 | Selected project-local configuration for five clients; preserve Channels/unrelated entries/trust; actual nested discovery and tool roundtrip | 5 | TASK-079 |
| TASK-081 | Human docs/manual examples, fresh packages and integrated native/portable/exact-main CI/release readiness | 5 | TASK-075..080 |

The two8-point items are coherent boundaries: configuration edits and ownership
comparisons must change together; complete MCP operation/lifecycle behavior is
one independently verifiable interface. Do not split them into artificial
approval steps. Intervention/effort rules still apply on concrete drift/failures.
Proposed total:36 new implementation points plus existing10 discovery/correction
points =46. Original estimates remain until independently reviewed/approved.

## Sources and decisions

- Owner enhancement note and explicit choices are persisted in TASK-074.
- probes/TASK-074-manual-feedback-discovery/FINDINGS.md: released/installed parity,
  classified existing defects and unknown owner causes.
- probes/TASK-074-manual-feedback-discovery/reviewer-1-mcp.md: official five-client
  local config, protocol/SDK evidence and I/O/lifecycle boundaries.
- probes/TASK-074-manual-feedback-discovery/reviewer-2-trigger-restoration.md:
  common run confirmation point, mutable-config/identity issue and lifecycle cases.
- NORM-001 and current task/spec/knowledge playbooks constrain engineering.

Historical preapproval status: draft, independently reviewed before the owner approval below. Preserve all material prior evidence and unrelated owner work; current-spec application still waits for required task closure.

## Owner approval and activation — 2026-12-22

Owner replied “approve” to the independently PASSed exact packet ddf6436f4e5755f1ea7c51f94f5cb44974529618, including the official MCP SDK dependency and36-point implementation plan. This authorizes the proposed public behavior, plain mcp>=2.4,<3 plus required locked transitive dependencies without extras, and canonical TASK076–081 activation. Feature/scenario bytes remain that approved packet; this paragraph/status and task allocation are administrative annotations. Original packet and independent TASK074 review remain preserved in Git/task history. No intermediate grants, new PRs, native owner-profile tests or paid inference. Current specifications apply only after all related required tasks successfully close under the normal lifecycle. Standing owner implementation/verification/release direction covers publication after all mandatory gates and final independent acceptance.

# Application outcome
Manager applied exact owner-approved replacement artifacts after all related successful task closures, integrated same-source qualification and independent081 publication-readiness ACCEPT. Recorded approved revision: ddf6436f4e5755f1ea7c51f94f5cb44974529618. Applied coordinated order018 then019 then020; current011 ends at approvedseven-job matrix, current006 retains both018automation and019ignore contract. Baselines/new-file absence/conflicting overlaps verified before writes; no unaffected current contracts/norms changed. Exact tested public release sourcea5e3190d and artifacts remain unchanged; this local governance application does not claim publication. Approval/task/evidence history preserved under same stable changeID.
