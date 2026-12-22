---
id: TASK-082
title: Generated ignore paths and default local-history exclusion
priority: 1
estimate_status: agreed
points: 3
worker: developer/1
reviewer: reviewer/2
change: CHANGE-019
specs: ["git-harness/FEATURE-006#R1", "git-harness/FEATURE-005#R2"]
depends_on: ["TASK-077"]
---
# Objective
Generate correct local-artifact ignore rules, including history by default, without hiding public configuration or changing stored history.

## Scope
Implement approved CHANGE019 replacements and producer-path findings. Retain actual configuration temporary-prefix, direct/nested worker/runtime coverage; add literal configured history rules with collision-safe omission/narrowing. Preserve descriptor/saved triggers and unrelated user rules, scope writes to existing generated launch-directory managed block. Document custom paths/external config limits and explicit Git inclusion for history transfer. No history deletion/untracking, arbitrary recursive profile edits, dependencies or Native matrix.

## Acceptance criteria
- [x] Real Git check-ignore checks default/direct/nested/custom layouts and history-name/file collisions: actual history and temporary artifacts ignored while descriptor/saved configuration remains visible under generated rules.
- [x] Reconfiguration updates only the managed block, is idempotent, respects dry-run/symlinks/escaping/user rules and supported external-directory limits; no unsupported blanket ignore or negation overriding user rules.
- [x] Actual temporary producers retain needed coverage; docs explain history default and deliberate Git inclusion without automatic Git actions/deletion.
- [x] Proportional config/Git/atomic-write/docs checks pass and independent reviewer accepts exact task-owned source. Integrated CI/build/release remains081.

## Progress
Ready for independent review on c4673735aa3369f8bebb97e49f94583051ff1946, local ref verification/task-082-artifact-ignores (6 task-owned paths atop acceptedb38e5a36, live parity). Generator adds anchored direct/nested history directory rules, omitting the broad root rule when configured DIR is history (case-insensitive collision handling). Existing literal escaping, runtime/worker/configuration-temporary rules and managed-block write scope remain. No history/store/lifecycle implementation changes or owner-profile edits.
Real Git verifies history default exclusion, visible descriptors/saved trigger configuration, custom names and history/filename collisions, actual staged helper paths, idempotence/dry-run/symlink preservation/user rules, obsolete managed-block replacement, no data mutation/untracking, explicit portable-file inclusion without private runtime, and external config/referent limits. Existing history-visible test oracles now follow approved019; no portability redesign. Docs updated in README/configuration/history/CLI.
Checks:328 affected configuration/adapter/CLI/run-setup/interface unit+integration tests PASS on Darwin (18.63s); final named-saved-timer preservation control1 PASS after strengthening its data. Network-none isolated Linux ARM64 configuration+realGit/atomic-write90 PASS (10.50s), container removed. Ruff360 files/format, requirements map and diff whitespace checks PASS. No Native matrix or fresh package/full release claim; integrated gates remain081. No dependency/version/workflow changes, source push or new PR.
Mind(developer): recalled NORM001 and approved019 producer/path findings; focused rg/semtools found no ignore-specific role/project lesson, reused saved-config identity and configuration authority context. Capture evaluated none: current producer/collision facts already retained in approved019 and durable Git controls, no additional general mechanism introduced.

## Review request
Initial review of exactc4673735 against approved019 FEATURE006R1/FEATURE005R2 and four ACs. Source delta is4 generator lines plus affected realGit tests and human docs. Please verify default/direct/nested/custom/history-name collisions preserve public configuration, no generated negations override user rules, actual temporary producers remain covered, and explicit inclusion never adds private runtime or changes tracked history automatically. Initial normal inbox; R2 intended, corrections return directly to original reviewer. Agreed3-point estimate below is unchanged.

## Review
ACCEPTED by `reviewer/2` on exact revision `c4673735aa3369f8bebb97e49f94583051ff1946` (`verification/task-082-artifact-ignores`, 6 paths atop accepted `b38e5a36`, live byte parity verified, `git diff --check` clean, agreed 3-point estimate preserved) against approved `CHANGE-019` (`e4c59c55`, `FEATURE-006#R1`, `FEATURE-005#R2`).

- **Independent verification**: Audited all 6 changed paths. `commands/config.py:63-66` adds anchored `/history/` and `/<escaped DIR>/history/` while omitting `/history/` on case-insensitive `GIT_HARNESS_DIR=history` collision, preserving literal escaping, actual configuration temporary-prefix rules, direct/nested worker and runtime coverage, public descriptors/saved triggers, and zero generated negations. Docs (`README.md`, `docs/{cli,configuration,history}.md`) accurately document default history exclusion, explicit `git add -f` inclusion of portable files (excluding `.index.json.runtime/`), no automatic Git actions/untracking/deletion, and external `--config-dir`/symlink referent limits.
- **Independent checks**: Ran `393` affected tests on Darwin ARM64 (`integration/test_config_command`, `unit/test_configuration`, `unit/test_cli`, `unit/test_ci_release` — all PASS in `18.14s`, 0 skips, using real `/usr/bin/git check-ignore --no-index` and `git add -f`/`ls-files`), Ruff lint + format on changed Python files, and `scripts/report_ci.py --requirements` (PASS). Reused developer's isolated network-none Linux ARM64 `90`-pass result proportionally without redundant container replay or Native matrix.
- **Findings**: Zero `BLOCKER`, zero `DEBT`, zero `SUGGESTION`. Integrated CI/build/release remains `TASK-081`.
- **Mind(reviewer/2)**: Reused `NORM-001` and `CHANGE-019` producer-path context; no new shared note needed.

## Decisions
Owner explicitly approved019 and3-point task on2026-12-22. Routine implementation/investigation/isolated tests/local task-owned commits authorized; no intermediate grants, new PRs/push/publication or owner-profile mutation. Manager owns remote integration/release and applies018 before019. Do not interrupt077;082 is a mandatory081 dependency.

Owner clarification: preserve existing working portable-history/Git handoff; this task changes default ignore and documentation only. Explicit user inclusion still works and existing tracked files stay tracked; do not reimplement portability.

## Estimation
Developer/1 proposes **3 points**; initial planning **3 points** preserved. Named reviewer: reviewer/2. This is a current remaining-release prerequisite, not product acceptance or retrospective agreement.
Narrow existing generated-block correction: literal configured paths, temp-producer coverage and history collisions need actual git check-ignore controls, idempotence/dry-run/symlink checks and user-facing explicit-inclusion docs. Existing history portability and tracked files remain unchanged. Comparables: TASK-065 (3, bounded selective/idempotent configuration preserving user files) and TASK-076 (5, wider path semantics plus a runtime state machine). No new lifecycle, Native matrix or portability mechanism is included.
Mind(developer estimation): recalled NORM001, saved-config-runtime-identity, worker-termination-cleanup and native-oracle-contract using focused rg/semtools retrieval; capture none (sizing approved scope, no new reusable technical finding).
Reviewer/2 agrees **3 points** (initial 3 preserved). Bounded `CHANGE-019` managed `.gitignore` update (anchored history rules, `DIR=history`/filename collision guards, retained temp-prefix rules, explicit-inclusion docs) verified via real `git check-ignore --no-index` tests without Native matrix or portability redesign directly matches comparable `TASK-065` (3). Mind(reviewer/2): reused NORM-001; capture none.

Manager closure (2026-12-22): accepted exactc4673735 after independent393PASS/realGit review; all component AC satisfied, agreed3 preserved, zero findings/debt. No owner configuration/history rewritten. Integrated publication and approved019-after018 specification application remain081. Mind(manager): reused existing producer/path findings; no new learning to capture.
