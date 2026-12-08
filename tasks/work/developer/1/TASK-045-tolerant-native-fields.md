---
id: TASK-045
title: Tolerate evolving native fields and report operation-scoped errors
priority: 1
points: 13
worker: developer/1
reviewer: reviewer/1
change: CHANGE-012
specs: ["git-harness/FEATURE-003#R6", "git-harness/FEATURE-011#R7"]
depends_on: ["TASK-044"]
---

# Objective

Keep useful Git Harness operations working when the five native harnesses add
fields or omit nonessential fields. Make format drift visible through warnings;
missing indispensable data fails only the requested command clearly.

## Scope

Existing Codex, Claude, OpenCode, Pi and Antigravity native ingestion paths,
applicable hooks/extensions, existing command diagnostics and concise current
docs. Approved amendment revision200f9b8b, owner confirmation2026-12-09; unchanged
requirements use original CHANGE-0126180aaa7 and current unaffected contracts.
Build on accepted product70b6c1df/source63f000c1 and closed TASK-044 evidence.

No broad exact-key search-and-replace, generic compatibility registry/parser,
logging service, dependency, configuration option, public protocol/transport,
history migration or release/bootstrap action. Keep adapter-specific decisions
inside their adapters; reuse existing warning/error plumbing.

## Acceptance criteria

- [ ] For each of the five adapters, inspect actual native input consumers and
  implement applicable additional-field/missing-nonessential-field tolerance.
  Unknown unused fields do not veto otherwise useful operations. Use existing
  suitable defaults/verified equivalent sources where available, or omit an
  optional observation without inventing data. Do not require whole-schema
  equality or treat every formerly listed field as indispensable.
- [ ] Emit a visible existing console/log warning identifying harness, operation
  and affected field without dumping values, conversation content or credentials.
  Keep JSON/protocol stdout usable. Missing indispensable data with no verified
  supported source produces a clear existing command error, never fabricated
  success or a warning-only skip. Native sessions and unrelated workers remain.
- [ ] Preserve actual recipient/owner/peer/process/profile identity, original
  callback authority, admission uncertainty/no-retry, required conversation/tool
  content and sealed prefix/cursor/no-op integrity. Git Harness-owned internal
  receipts/indexes/protocols retain their existing validation. Unknown event data
  that prevents required history interpretation is not permission to drop it.
- [ ] Verify meaningful optional/additional-field positives and indispensable-data
  command-error negatives at affected native boundaries for all five adapters;
  verify warning visibility and preserved guards with existing adapter/CLI tests.
  Record exact source, coverage/limits and concise user docs. Run final portable
  checks once for the final change and reuse existing CI selections on the exact
  reviewed revision; no extra native pair matrix or local owner-client runs.

## Execution

Manager assigns developer/1 after verified TASK-044 closure. Evidence belongs in
probes/TASK-045-tolerant-native-fields/ when substantial. Existing read-only scope:
[prior touchpoints](../../../../probes/TASK-044-contract-docs-integration/final-regression/PENDING-FIELD-SCOPE.md).
This is guidance, not an exhaustive schema or extra requirement. Report actual
interface changes or scope conflicts before expanding the approved work.

Use isolated tests/local mocks, uv from works/, no paid inference or owner-native
clients/configuration. Native latest checks remain Linux Docker/hosted macOS.
Manager coordinates hosted push/dispatch after independent exact-source review;
no worker publication, version selection, session replacement or trigger action.
Coordinate the shared Git index before commits; preserve owner overlays/LICENSE.

## Review request

Reviewer/1 independently checks final exact source against approved200f9b8b,
field essentialness per operation, warning/error behavior and retained identity/
conversation/prefix guards. No preference-based schema strictness or extra scope.
Submit to global review inbox; manager routes final review. No self-review.

## Review

## Decisions

Initial estimate13: five existing native boundaries and warning propagation are
the uncertainty. Prefer the smallest adapter-local changes; report material scope
or effort deviation. Owner approval is recorded in CHANGE-012; do not ask again
for the same approved warning/command-error behavior.
