# TASK-052 / CHANGE-013 requirement review PASS

Reviewer/1,2026-12-15. **PASS, no material findings** at the exact five-file draft recorded in [verification](requirements-verification.json). Base7f34bbe3a577287cc72425e1553ad3b749108b4a. Scope is independent requirement/design-readiness review only: no draft/current-contract edits, implementation acceptance, source grant, Native/CI/release or task transition.

## Owner-decision traceability

| Confirmed decision | Draft coverage and verdict |
|---|---|
| All five harnesses; one simple hook launch | F006R1 explicitly names Codex/Claude Code/OpenCode/Pi/Antigravity and applies the direct invocation rule also to native plugin/extension callback calls. Existing plugin lifecycle/transport logic remains; no new public command/service/transport. PASS. |
| No own/native version/hash/package-fingerprint gate, including hidden entry gates | F006R1 bans inline programs/install metadata/content fingerprints and the same admission checks behind entry points; F003R6 removes the conflicting installed-resource blanket exception for hook calls. Existing native release/hash-pin prohibition stays unchanged. CHANGE Design explicitly includes rendered plugin comparisons. PASS. |
| Stable backward-compatible supported hook contracts | F006R1 preserves entry points and required I/O, previously supported native event/payload forms alongside compatible new forms. F003R6 still supplies optional-field warning/essential-data error semantics; F011R5 verifies generated commands and installed entry points across package content/version updates. No unbounded historic-binary matrix. PASS. |
| Owner deletes old integrations/reconfigures; no inline migration | F006R1, CHANGE and TASK052 consistently specify the one-time manual reset and exclude automatic migration/old-inline wrappers. Future new-format upgrades must work without regeneration; missing/moved executable still needs its actual configuration. Selective merge/idempotence/unrelated user content stay protected. PASS. |
| KISS/SOLID and preserved identity/stdio/history | Existing invocation mechanics/adapter callbacks are reused; no dispatcher/registry/dependency/process/framework added. Runtime/session/target/receipt/native trust, delivery/history and command error contracts remain. Unrelated private owned-launch helper validation is excluded only outside hook admission, never as an exemption for a check reached from a hook. PASS. |

## Consistency, feasibility and examples

Independently verified base SHA values/current==base for all three affected current contracts and absence of the new scenario at base. Complete replacements change only F003R6 installed-resource paragraph, F006R1 invocation/compatibility/reset requirements and F011R5 tests. F003 identity/stdout/stderr/backend diagnostic exception and compatibility essentials remain byte-identical before the edited paragraph; F006R2-R6 and F011R6 onward remain unchanged. No current normative contradiction found in other hook/native integration references. Only this active change lists these affected paths.

All five existing builders currently use the installed GUARD and adapter callbacks. Removing the guard from generated invocations/entry checks and generated plugin binding comparisons has existing code boundaries; the requirement does not demand a new framework. Any tiny module-entry glue and exact shared-file impact belong in the subsequent bounded implementation proposal, coordinated with TASK051. Runtime process identity/history integrity/internal codec versions remain distinct from forbidden package-release fingerprints. Normal quoting, stdin/stdout/error behavior and native consent remain mandatory.

Gherkin was statically inspected: all-five upgrade outline, previously supported payload with optional additions, and essential-data failure without unrelated-session mutation are consistent/observable. No new state/architecture warrants a required PlantUML diagram; no diagram/tool substitution or test execution was needed. Source inspection supports feasibility, not implementation correctness or actual backward-compatibility proof before work.

The direct owner decisions recorded in CHANGE.md are the confirmed discovery handoff. No unresolved material product choice or unsupported scope expansion was found; no duplicate owner confirmation is requested. Manager retains approval-revision recording and implementation sequencing. TASK052 stays work/developer/.unassigned; all AC boxes remain unchanged because the bounded source grant/implementation/final review have not occurred.

Exact hashes for CHANGE.md, complete F003/F006/F011 and scenario, canonical draft digest, base checks and exact diffs are in [verification](requirements-verification.json). This PASS applies only to those bytes; changed intent/content needs affected re-review. Native outbound unavailable; task Review plus final use the existing developer relay.
