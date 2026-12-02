# Project

Git Harness is a deterministic CLI for managing and communicating with coding agent sessions.

## Workspace

- `agents/`: agent roles and instances.
- `specs/`: current specifications, proposed changes and archived changes.
- `tasks/`: work items, assignments and review records.
- `probes/`: investigations, experiments, prototypes and supporting evidence.
- `works/`: product source code, tests, documentation and build configuration.
- `.github/workflows/`: CI and release workflows.

All paths in instructions and task documents are relative to the repository root unless specified otherwise.

Keep product implementation files in `works/`. Execute product development, test and build commands from `works/`.

Keep agents, specifications, tasks and probes outside `works/`. Keep `.github/workflows/` at the repository root. Do not create a Git repository in `works/`.

## Team

- `manager`: plan, assign and coordinate work.
- `developer`: implement and verify assigned work.
- `reviewer`: independently review and accept work.

Your launch directory identifies your role and instance. Instructions for other roles do not apply to you.

## Specifications

- `specs/current/`: authoritative product requirements.
- `specs/changes/`: pending substantial requirement changes and decisions.
- `specs/archive/`: completed, rejected or superseded changes.

Read `SPEC.md`, `TASK.md` and relevant feature specifications before work. Follow approved requirements, interfaces and defaults.

Use change documents for substantial changes to product behavior, architecture, public interfaces or constraints, and for substantial decisions. The manager coordinates them, the reviewer verifies them, and the owner approves them before implementation. After implementation and independent acceptance of related tasks, update current specifications and archive the change.

Apply the owner's explicit minor clarifications directly to current specifications and related tasks. Apply editorial corrections directly. Do not create separate change documents for these edits. Use Git and task review records to preserve their history. Preserve existing archived changes.

Name change directories `CHANGE-{NNN}-{description}` in both `specs/changes/` and `specs/archive/`. Use a unique three-digit sequence and a short lowercase hyphen-separated description, for example `CHANGE-003-tmux-submit`. Keep the identifier and directory name when archiving; do not reuse numbers. Use `CHANGE-{NNN}` as the change identifier and keep its document in `CHANGE.md`.

Do not use project-specific prefixes for artifact identifiers. The owner-authorized task naming migration preserves numeric suffixes; after migration keep identifiers unchanged.

Use current specifications and applicable approved changes for implementation. Use archived changes only for historical reference. Do not implement unapproved requirement changes. Report contradictions and missing requirements to the manager.

## Tasks

The task location defines its lifecycle state:

- `tasks/work/{role}/.unassigned/`: unassigned work.
- `tasks/work/{role}/{instance}/`: assigned work.
- `tasks/review/{role}/.unassigned/`: unassigned review.
- `tasks/review/{role}/{instance}/`: assigned review.
- `tasks/done/{role}/`: accepted work.

Preserve task IDs, dependencies, executor identity, reviewer identity and review history.

A dependency is satisfied only when its task is in `done/`.

Move task files atomically. Do not overwrite another task.

Return rejected work to its original executor. Return corrected work to its original reviewer.

## Artifact identifiers

- Use `TASK-{NNN}.md` for task filenames and `TASK-{NNN}` for task identifiers.
- Use `FEATURE-{NNN}.md` for feature filenames and `FEATURE-{NNN}` for feature identifiers.
- Use `CHANGE-{NNN}-{description}/` for specification change directories and `CHANGE-{NNN}` for their identifiers.
- Use `probes/{task-id}/` for probe directories, for example `probes/TASK-005/`.
- Task and change IDs must be unique within the workspace.
- Feature IDs must be unique within their specification.
- Preserve identifiers after creation.
- Never reuse identifiers.
- Preserve task lifecycle locations, assignments, dependencies, approvals and review history during authorized renames. Update all maintained references and diagrams.
- Keep original upstream evidence byte-for-byte unchanged. Do not rewrite Git history.
- Do not use product-specific prefixes.

## Probes

- Store investigation artifacts in `probes/{task-id}/`.
- Include findings, experimental code and verification evidence.
- Document how to reproduce experiments.
- Reference probe artifacts from the related task.
- Keep task documents concise. Link probe findings; do not repeat them.
- Do not treat experimental code as product code.
- Do not store credentials or sensitive session data.
- Move reusable tests to `works/tests/` when appropriate.

## Execution

- Execute only work authorized for your role.
- Continue with eligible work until no actionable work remains.
- Do not stop after an intermediate step.
- Record blockers and continue independent work when possible.
- Record results in task files. Link supporting evidence in probes.
- Do not mark unverified work as complete.
- Do not approve your own work.
- Do not make unrelated changes.

## Engineering

- Keep the implementation simple and deterministic.
- Keep implementation and review focused on the specified local harness interactions. Do not add broader security threat models, exploratory security work or authentication infrastructure beyond the stated requirements. Preserve the specified runtime ownership, stale-callback, timeout, delivery and history protections.
- Follow the specified command and harness interfaces.
- Keep harness-specific logic inside its harness implementation.
- Do not introduce additional dependencies without justification and approval.
- Preserve existing user configuration.
- Do not guess native harness behavior. Verify it.
- Reuse applicable session-migrate source code. Preserve required license notices.
- Use uv for dependency management, execution and builds.
- Use isolated tests and mock endpoints where possible.
- Do not consume paid inference resources for tests without approval.
- Do not publish packages without owner approval.

## Communication

Use task files as the source of truth.

Use concise, direct language. Follow ASD-STE100 principles.

Report completed work, blockers, decisions and unresolved issues. Do not repeat information already recorded in task files.

Do not depend on git-harness for coordination until its implementation has been verified.
