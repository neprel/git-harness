---
id: TASK-094
title: Simplify generated ignores and stop AGENTS communication injection
priority: 1
points: 3
estimate_status: agreed
worker: developer/1
reviewer: reviewer/1
change: CHANGE-021
specs: ["git-harness/FEATURE-006"]
depends_on: ["TASK-090"]
---
# Objective
Simplify generated ignores and stop AGENTS communication injection under approved CHANGE-021.

## Scope
Use the approved packet at e7c64ae3554f2a2016c5cb6b8f27f34d7ac4f558, recorded owner approval and linked TASK-090 findings. Preserve all unaffected contracts and use existing mechanisms. No new framework/daemon/registry, owner-profile mutation, live owner history copies, paid inference, PR or qualification branch. Native verification uses approved isolated profiles/mocks.

## Acceptance criteria
- [x] Managed .gitignore contains only .harness/ by default, no leading slash/temp-prefix/multifile patterns; custom DIR is literal escaped directory plus slash, with all descendants ignored.
- [x] Preserve unrelated user rules and tracked files; no deletion/untracking. Document direct FILE/external destination/symlink scope and deliberate Git inclusion without adding patterns.
- [x] Stop creating/emitting the AGENTS communication block. Remove only a recognized previous block idempotently, preserving surrounding user bytes; absent file stays absent, unknown/customized/malformed content stays untouched with concise actionable reporting.
- [x] Preserve native status/Stop/hooks, MCP configuration, user trust and normal CLI/help/prime; explain Antigravity session-only --settings overlay in affected guides without new AG behavior.
- [x] Real Git check-ignore, idempotence/dry-run/custom-name/direct-layout and instruction-preservation controls pass; no Native matrix needed for these configuration edits.

## Progress
READY at `7e9eaa0d84047075468ae45ff1833acd6a554d7c` atop093 residual candidate `dbcab3c8`: nine scoped paths, all live byte parity/diff check PASS. Only product runtime change is `commands/config.py`. The managed ignore block now contains one literal escaped configured DIR rule plus slash (`.harness/` by default), with no leading slash, prefix/file/worker/history patterns or negations. Unrelated rules/tracked bytes remain, and direct FILE/external/symlink scope is documented.

AGENTS.md is never created or populated. The exact known previous communication block (LF/CRLF body and complete line boundaries) is cleanup input only. Cleanup removes only its marker-to-marker bytes, retaining surrounding bytes/newlines, aliases and mode; repeat setup is a no-op. Unknown/customized/duplicate/inline/malformed marker content, including non-UTF8 bytes, stays untouched with a concise manual-review action while native setup proceeds. Unmarked user bytes remain exact. Native adapters/hooks/MCP/trust and temporary cleanup are unchanged.

Full unmodified affected config integration/run-setup/interfaces/common configuration/all adapter configuration/cycle-controller suites: **312 PASS** (14.63s). Initial mixed-ending controls exposed two overly strict closing-line boundary refusals; the corrected exact-body matcher accepts either standard closing newline without changing surrounding bytes. Additional selected real-Git control for explicitly force-adding the ignored public descriptor alongside portable history: **1 PASS** (0.99s). Real Git checks cover default/custom/metacharacter/trailing-space names, nested descendants, direct FILE visibility, previous-rule replacement, user rules, unchanged tracked files, dry-run/idempotence and external scope. Ruff lint/format4 PASS, requirements PASS, 36 local doc-link destinations PASS, config help and unchanged prime smoke PASS. No Native, models, owner-file/profile mutations or package/full-release replay; TASK-095 retains integrated gates.

Mind: recalled TASK-090 intent, NORM-001 and TASK-082 preservation evidence; captured the approved021 superseding ignore policy and conservative legacy-cleanup boundary in [shared runtime/config lesson](../../../agents/developer/.notes/saved-config-runtime-identity.md). Separate093 correction/review history is preserved and not edited by this task.

## Estimation
Developer/1 proposes **3 points**, initial manager **3** preserved. Replace only the owned ignore block, remove only recognized generated instructions and preserve user bytes/custom layout/dry-run behavior; explain the existing Antigravity settings overlay without changing it. Real Git pattern checks and exact-block/idempotence/malformed-content negatives bound the work; no Native matrix. Comparables: completed TASK-082 (3, generated ignores/custom paths/real Git preservation) and TASK-088 (1, two prose replacements). This adds conservative legacy-block recognition to the former configuration seam and remains materially more than a wording-only correction.

Original developer proposal belongs to one TASK-091–095 batch; reviewer agreement is recorded below. This is not product acceptance or implementation activation. Mind: reused NORM-001, approved packet/research and completed comparison outcomes; capture none, planning application only.

Reviewer/1 agrees, 2026-12-23: **3 points**. 3 matches the existing configuration seam plus conservative legacy-block/user-byte preservation, comparable to082 and broader than088 prose-only work; no Native matrix is added. Proposal4b81a4e2 and approved021 scope reviewed in one response; initial manager points retained. No counter, added obligation or implementation approval. Manager verifies the full committed batch before continuation.

## Review request
Initial normal inbox for reviewer1: compare `7e9eaa0d84047075468ae45ff1833acd6a554d7c` against `dbcab3c8f3919fa633c74c469c154683228ce6d5`. Nine paths only: command, three owning integration test modules and five affected guides/README. Review exact legacy byte ownership/nonblocking preservation, one literal directory rule, dry-run/idempotence/tracked-file/external scope and truthful Antigravity session-only overlay explanation. Reuse adequate312+1 checks; no Native matrix or redundant full-package/release gate requested here. TASK-095 consumes this source and holds actual integration/release qualification.

## Review
Reviewer/1 **ACCEPT — configuration component**, 2026-12-24; exact7e9eaa0d84047075468ae45ff1833acd6a554d7c atopaccepted093dbcab. All nine changed paths/live parity inspected against approved021 FEATURE-006 and all five criteria; no blocker/nonblocking finding.

Ignore generation is one unanchored literal escaped DIR plus slash, default .harness/, without temp/file/negation patterns. Real Git controls cover metacharacters/trailing spaces, nested descendants, direct FILE visibility, user rules/old-block replacement, tracked files and deliberate force-add. CR/LF directory names receive precise before-write refusal because one literal Git pattern cannot represent them; no wildcard substitution or unrelated naming-rule change. Temp producers/cleanup and external/symlink limitations remain accurately documented.

Instruction cleanup treats only the exact old LF/CRLF body at complete boundaries as owned, removes its marker-to-marker bytes and preserves surrounding bytes/mode/referent semantics through existing FileEdit validation. Absent AGENTS stays absent; unknown/customized/duplicate/inline/malformed/nonUTF8 content remains unchanged with nonblocking manual-review action. Dry-run/idempotence and concurrent user-edit refusal remain effective. No native adapter/hooks/MCP/trust or prime behavior changed. Antigravity guide correctly explains the researched session-only overlay without new behavior.

Reused adequate312 affected passes plus explicit real-Git force-add1P, Ruff4/requirements/36 links/help/prime controls; owning assertions verify observable preservation rather than implementation shape alone. No duplicate Native/package/test replay or matrix gate. TASK095 integrated/release obligations remain unchanged; this acceptance grants no unexecuted qualification credit. Mind: applied approved superseding ignore policy and conservative user-byte ownership lesson, already captured in shared notes; no duplicate proof. Ready manager closure; review stopped.


## Decisions
Owner approved CHANGE-021 on 2026-12-23; no product changes preceded approval. Research TASK-090 is separate from the implementation estimate. Existing seven-job policy/three-final-source-green/build-only/privacy/review gates remain.

A directory name containing CR/LF cannot be expressed literally in a single .gitignore pattern. Configuration gives a scoped named error before adapter calls/writes rather than substituting a wildcard or extra pattern; general environment/path validation is unchanged. Existing FILE names with line breaks need no new ignore pattern. Explicit configured-name controls and guides bound this refusal.

## Closure
Manager closed successfully on 2026-12-24 after reviewer/1 independent ACCEPT204b7a0d of exact source7e9eaa0d. All five component criteria pass; no findings/debt. One escaped directory ignore and conservative owned AGENTS-block removal accepted; original callbacks/MCP/trust/user content preserved. Integrated Native/coverage/fresh packages/privacy/final release remains TASK-095, not claimed by component acceptance.
