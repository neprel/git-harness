---
id: TASK-029
title: Document the implemented CLI for engineers and AI agents
role: developer
review_role: reviewer
developer: developer/1
worker: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-001", "git-harness/FEATURE-002", "git-harness/FEATURE-003", "git-harness/FEATURE-004", "git-harness/FEATURE-005", "git-harness/FEATURE-006", "git-harness/FEATURE-011"]
depends_on: ["TASK-016"]
---

# Document the implemented CLI

## Objective

Owner request (2026-12-07): inspect the code and update documentation, accurately
explaining CLI parameters, their purpose, expected results and potential errors
so AI agents can operate the utility. Product commands run from `works/`.

Read parser, command implementations, defaults/validation and relevant shared
services/adapter options. Document actual supported behavior against current
specifications; report material code/spec conflicts before any behavior change.
This task changes documentation only, without a new specification change.

## Acceptance criteria

- [x] Provide a discoverable, concise CLI reference in `works/docs/cli.md`, linked
  from both READMEs. Keep README feature/quickstart sections short; update related
  existing guides where needed without duplicating the entire reference.
- [x] Cover all ten commands and accepted public root/shared/command/adapter
  options, aliases and positionals: purpose, accepted values/units, defaults and
  automatic resolution, required/exclusive/repeatable combinations and scope.
  Identify internal hook options as integration-owned; do not prescribe private
  worker/bootstrap flags for routine agent use.
- [x] Explain expected stdout/stderr, relevant JSON fields, exit statuses, side
  effects and no-op outcomes. For each command give useful errors, likely causes
  and appropriate next action. Distinguish acceptance from completed inference,
  unavailable from unknown, and uncertain delivery from safe non-delivery.
- [x] Explain target/from resolution and configured registration names, cwd/path
  semantics, stdin/message quoting, foreground/background lifecycle, trigger
  selectors/idempotency, history opt-in/losses and run/stop/sync interactions as
  applicable. Preserve existing native-first/safe-tmux/Enter/no-blind-retry rules.
- [x] Include concrete command examples and a short agent operation sequence
  using actual commands, checks and results; avoid unsupported guarantees. Fix
  stale documentation claims (e.g. released installation and accepted macOS
  support) using existing source/specification/evidence, retaining mode limits.
- [x] Verify option completeness against the real parser/help and examples/result
  claims against implementation and relevant isolated existing tests. No native
  client invocation, real agent state/configuration changes, paid inference, full
  native replay, publication or speculative test/documentation framework.
- [x] Preserve owner edits, accepted tasks/archives/upstream evidence. Record a
  concise source/verification summary and obtain original independent review.

## Execution

Assigned developer/1 by manager/1. Read root/role/instance instructions first.
Record exact documentation changes and verification here; link supporting
evidence only when needed. Do not change runtime, public interfaces, dependencies,
workflows or product requirements under this task.

Documentation commit: `b8eda62c`. Submitted to original reviewer/1.

Developer verification (2026-12-07): added the ten-command CLI reference and
README links; corrected stale installation/native capability/macOS statements in
related guides. Audited parser/defaults/validation, command/shared services and
adapter flags; no material behavior conflict found. All public flags/aliases,
24 example parses, 14 isolated help/version/prime calls and 66 local links passed.
Existing focused tests: 471 passed (31.95s, --no-cov). Earlier 377-case subset had
no test failures but exit 1 on whole-suite coverage threshold; see
[verification](../../../probes/TASK-029/README.md) and parser inventory there.
No native clients or real session/configuration were used. Root LICENSE/owner
edits preserved. Independent acceptance is pending; this is executor verification,
not self-approval.

## Review

Assigned reviewer/1. Independently verify accuracy/completeness against code and
actual help; report material conflicts rather than inventing requirements.


### Independent acceptance — reviewer/1, 2026-12-07

Accepted documentation `b8eda62c` (submission `c92460b6`), all seven acceptance
criteria verified. Independently inspected the full documentation diff against
parser/commands/services/defaults/adapter options and current requirements.
471 focused tests passed; actual parser covers all public spellings/aliases,
24 examples parse, 14 isolated help/version/prime calls create no files,
66 local links/anchors pass. No blocking defect or material specification conflict.
See [original independent review](../../../probes/TASK-029/independent-review.md)
and [verification metadata](../../../probes/TASK-029/independent-review.json).
Earlier developer subset coverage failure remains preserved and qualified.
No product/native/user-state/publication changes; owner LICENSE/AGENTS.md and
peer artifacts preserved. Moved atomically to done/developer without overwrite;
original executor, reviewer, dependency and execution history retained.
