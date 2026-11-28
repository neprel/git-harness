# Git Harness manager handoff

Status: RESUMED after the physical folder move. Owner said “start from handoff” from the renamed checkout on 2026-11-27. TASK-019 is independently accepted. TASK-003 is independently accepted; TASK-004 is independently accepted and TASK-005 is assigned to developer/1. TASK-020 artifact naming migration is independently accepted at f2c8aa8; original task numbers now use TASK prefixes and corresponding probes/TASK-NNN paths. TASK-005 is independently accepted at 37701d8, including reproduced macOS and Docker Linux evidence. TASK-008 is independently accepted at 1bfd16a; TASK-006 is an incomplete preserved draft (af366d2/evidence72adc56, restored product999d462), awaiting own-log policy and remaining refinements; TASK-009 is independently accepted at 2beae6d (final de3c022); TASK-010 is independently accepted at f47fc50 (ea062d8). TASK-007 is independently accepted at5ff9e3a (final04a3b94). TASK-011 Codex remains incomplete; inode lease candidate falsified6d93c27 and independent negative assessment accepted93831fb; no common contract authorized. TASK-012 Claude is preserved incomplete at clean8395c5c (private product3be4786), no public capabilities. TASK-013 OpenCode remains incomplete at clean peer-probe checkpoint b433be6, independently verified as qualified evidence at faf28c3 without adapter/common authority acceptance. TASK-014 Pi is current implementation; Pi ARM selector c06b332 approved and reviewer native resource boundary cleared. See tasks/COORDINATION.md for the current queue. Use repository-relative paths.

Locked uv sync and entry point relocation checks passed. See tasks/COORDINATION.md for current communication and delivery state. Earlier stop instructions below are historical and superseded by owner continuation.

## Current approved implementation boundary

TASK-023 accepted0f93f87 (productd87f564),1408 independent macOS/Linux tests;
all three findings closed. Owner subsequently clarified manual stop as system GC
for old watcher/timers. TASK-024 is sole active implementation, concise CHANGE-005
records the requested behavior. Compatible syntax assumption stop --gc preserves
targeted stop; owner preference question is optional, syntax may still be steered.
Reuse psutil/existing worker records/proof; no daemon/registry/auth framework.
Missing registration can be cleaned with valid worker proof; entirely missing
worker evidence is unknown/skipped. Reviewer checks contract/implementation.
TASK-013 unverified bridge drafts are preserved outside product in
probes/TASK-013/registration-draft at099412f; no native launch/capability claim.
CHANGE-004 remains approved/in progress until related native tasks are accepted.
Owner explicitly requires simple specified local behavior; no expanded threat
models/security campaigns. Preserve all earlier failures/review history.
TASK-006 still awaits the owner's own-log overlap policy; do not infer an answer.

## Identity and communication

Role: manager/1. Relative launch directory: agents/manager/1/.

- Manager thread: 01a21d03-2e07-7d80-91ac-a4ee0cfc3481. Prior manager: 01a21c90-df87-74d2-9c7a-987776f2c652.
- Developer thread: 01a21d03-3f19-7911-80e5-44e8b2cc77cd. Previous developer: 01a21c90-ef19-7612-a747-b9520f062deb.
- Reviewer thread: 01a220e2-cf30-7a21-bd3d-cc2b16bdf087 (owner-restarted existing pane). Replaced reviewer: 01a21d03-4eaa-7d81-8922-13e0a74fe2ec; historical reviewer: 01a21c91-08df-7840-9f1c-123aca6c8794.

Rediscover native Codex threads after the folder move or restart. Verify launch roles before messages. IDs may change if the owner restarts agents. Use native codex_tui communication. Do not create agents/threads, inject tmux input or use the product CLI for coordination.

## Repository and naming

Repository: https://github.com/neprel/git-harness. ID: 1472945224. Origin: git@github.com:neprel/git-harness.git. Branch: work/git-harness-implementation. Draft PR: https://github.com/neprel/git-harness/pull/2. Superseded PR #1 and its branch remain historical records; PR #1 is closed. No history rewrite, merge, release tag or publication.

The owner approved the complete Git Harness rename. Product/distribution/executable: Git Harness / git-harness. Package: git_harness. Native Git command: git harness. Default registration directory: .harness. Registration file: agent.json. Public variables: GIT_HARNESS_DIR, GIT_HARNESS_FILE, GIT_HARNESS_HISTORY_MAX_SIZE. No compatibility aliases or Git wrappers.

Repository rename and access proof: probes/TASK-019/repository-rename.json. Maintained-name audit: probes/TASK-019/workspace-name-audit.json. Original probes, upstream evidence, archived proposals and task execution/review records retain historical names and paths as required.

## Workspace and task state

Read AGENTS.md, the manager role/instance instructions, specs/current/git-harness/SPEC.md and TASK.md before resuming. Product files live in works/. Run uv commands there. Root workflows live in .github/workflows/. Investigations live in probes/{task-id}/. There is only one Git repository.

- TASK-001, TASK-002, TASK-017 and TASK-019 are independently accepted in tasks/done/developer/.
- TASK-019 product commit: 2e4d2c8; final audit correction: 3741287; independent acceptance: 21594a2. Evidence: probes/TASK-019/review.md. Completed specification change: specs/archive/CHANGE-002-git-harness/CHANGE.md.
- TASK-003: assigned to developer/1, paused before implementation. Its metadata dependencies remain TASK-002 and TASK-017, both accepted. The owner pause is a scheduling instruction, not a dependency change.
- TASK-018: assigned and open. Interim infrastructure review passed; full native adapter acceptance remains missing and intentionally fails closed. Task evidence links the exact snapshots and runs.
- Other implementation tasks remain unassigned. Follow their dependency metadata after owner continuation.

After the folder move, run uv sync --locked --dev from the new works/ and verify entry points resolve the new folder. Do not reuse previous absolute virtualenv paths.

After continuation, TASK-003 is next. Keep TASK-018 open while implementing the shared services/adapters and all 12 migration routes. Do not approve work on behalf of reviewer/1 or implement product code as manager.

## Verification and limits

Local rename verification: 308 portable tests, no skips, 99.72% combined product coverage, all 34 measured branches. Ruff/actionlint passed. Wheel/sdist builds and 23 clean-install checks passed, including module/standalone entry points, local-wheel uvx, private uv tool install and native Git discovery outside repositories. Evidence: probes/TASK-019/product-rename.md and distribution-verification.json.

Final manual Release 45998800861 and PR Release 45998807187 passed at final correction 3741287; publication skipped. Hosted evidence is recorded at 5ed47e3 in probes/TASK-019/hosted-verification.json. CI 45998807121 passes all infrastructure jobs and fails only the four missing native acceptance gates. Four Linux pinned-client foundation/version gates pass with confinement and auditing. Full lifecycle/delivery/history/resume routes are not implemented; a version-only pass is not native compatibility proof.

Built-in operations remain unsupported scaffolds. Native capabilities are unclaimed and TypeScript integration files are placeholders. The product is not release-ready. All required tests use isolated fixtures or deterministic loopback providers. No paid inference. Preserve session-migrate MIT provenance. Use only the four approved runtime dependencies and uv.

## Owner controls and preserved state

Preserve the pre-existing root LICENSE modification. Do not stage, revert or discard it. Package license copy is tracked under works/.

Pending release setup: protected default branch/required CI; pypi environment with owner approval and version-tag restrictions; PyPI Trusted Publisher for neprel/git-harness, release.yml, pypi, distribution git-harness. PyPI endpoint returned 404 on 2026-11-27; recheck before release. No account settings were changed by the agents. No tags or publication without explicit owner approval.

All agents must stop with handoffs after rename acceptance. Do not wake them for further implementation until owner continuation.
