---
id: TASK-012
title: Implement Claude adapter
role: developer
review_role: reviewer
developer: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-008", "git-harness/FEATURE-003", "git-harness/FEATURE-005", "git-harness/FEATURE-006"]
depends_on: ["TASK-001", "TASK-004", "TASK-009", "TASK-010"]
---

# Implement Claude adapter

## Objective

Product root: `works/`. Run product commands there. Store investigations in `probes/TASK-012/`.

Implement Claude discovery, hooks, verified transport or safe fallback, run and history conversion.

## Acceptance criteria

- [ ] Test startup/resume/clear/exit.
- [ ] No sender inference or guessed socket protocol.
- [ ] Native history import/resume verified.
- [ ] Unsupported transport documented.

- [ ] Implement all common Harness methods in works/src/git_harness/harnesses/claude/adapter.py; construct hook entries in Python and selectively merge the user's settings.json. Keep native history conversion in that package. Do not ship a JSON template.

- [ ] Add unit and synthetic integration tests for all requirements implemented by this task. Use the isolated test foundation in TASK-017. Do not require real harnesses or inference for these tests.

- [ ] Add the pinned native acceptance tests for this harness using the loopback mock provider. Verify lifecycle, native delivery and history resume. Record any unsupported interface; do not substitute a synthetic pass for native evidence.

## Execution

Assigned by manager/1 as next independent implementation after TASK-011 completes its approved bounded directory-mode fault experiment and commits an immutable clean checkpoint. TASK-001/TASK-004/TASK-009/TASK-010 are accepted; TASK-011 is not a dependency and stays incomplete. Keep one implementation active. Start with approved FEATURE-008 and TASK-001 source/protocol evidence; verify pinned Claude hooks, discovery, source identities and native resume rather than guessing. Keep native code/config/history inside Claude package and preserve MIT provenance; selectively merge Python-generated settings fragments and installed invocation guard, no JSON template or shared native-name branches. Do not invent an undocumented socket, invoke headless Claude to deliver messages, bypass Channels authentication/trust, or advertise unsupported transport. Safe tmux requires independently verified prompt/ownership safety. Use deterministic fixtures and actual pinned-client loopback providers in private homes with mandatory positive syscall audit, external denial and complete cleanup; no user sessions/credentials or paid inference. Record exact source/client/image/platform/unsupported evidence in probes/TASK-012/ and submit original reviewer/1 only when criteria are verified. TASK-021 independently assesses the Codex lease candidate without approving common changes. TASK-006 owner policy/TASK-018 remain open; preserve LICENSE and all TASK-011 evidence.

## Review

Record independent findings and acceptance or rejection.
