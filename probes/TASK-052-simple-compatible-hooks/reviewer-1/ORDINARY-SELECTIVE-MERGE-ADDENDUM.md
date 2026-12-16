# TASK-052 ordinary review addendum: R2 selective merge

Reviewer/1,2026-12-15. Same unchanged freeze3bb33d0e3bb6c5dc5980b4db9cff3bf8b94f25f2b93884e60c28f9fcfa5bc40c/base27436c12. Manager requested supplementary concrete inspection of executable recognition. **CHANGES REQUESTED: R1 remains, additional R2 below.** Prior seven-file reviewer packet is preserved byte-for-byte; its earlier no-other-finding statement predates this addendum. This does not change approved requirements or introduce a runtime version/hash guard.

## R2 — module arguments alone falsely identify unrelated commands as owned

**P2**, Codex configuration.py31, Claude configuration.py31/73–80, Antigravity configuration.py21–42. After optional exec is removed, hook matchers compare only argv[1:] or argv[1:5]. Claude MCP matcher accepts any command string with the module-shaped args. They do not distinguish the configured Python callback executable from `/bin/echo`, which only prints those arguments and does not run Git Harness.

Actual five-adapter configuration code was exercised in fresh private Workspace directories, preserving synthetic user inputs before configuration. No echo/Native/callback process was executed. [Exact before/after counterexamples](ordinary-selective-merge-counterexamples.json):

| Case | Actual effect |
|---|---|
| Codex SessionStart user `/bin/echo -I -B -m git_harness.harnesses.codex.registration` | User hook/group removed and replaced by generated callback. |
| Claude SessionStart equivalent echo/hook module | User hook/group removed. |
| Claude MCP stdio entry named git-harness with `/bin/echo` and channel-server module args | Unrelated existing server overwritten by the generated Python server. |
| Antigravity Stop echo with registration module and --completed-turn | User Stop entry removed. |
| Antigravity status echo with registration module and --delegate fixture-original | Original full echo command wrongly unwrapped; new callback delegates only fixture-original, losing the user's command. |

This violates unchanged F006R6/F006R1 selective merge and preservation of unrelated user hooks/settings/commands. It is a configuration ownership-recognition defect, not a new security or package-admission requirement. The normal configured executable/module/argument form must be distinguished from arbitrary executables that happen to carry the same textual arguments.

Correct the affected owning-adapter matchers within the existing scope, preserve unrelated echo/custom entries (or refuse a conflicting reserved server without writes), and keep legitimate direct-command reconfiguration/idempotence/relocation semantics. Add bounded negatives in existing configuration homes. Do not restore package version/digest/resource pins, inline markers-as-comments, old-inline migration, executable registries or a new framework. The precise small parser choice belongs to implementation; no new owner decision is requested. No Native/build/CI is required solely to demonstrate these configuration negatives.

## Prior scope remains

R1 malformed Codex event containers still return1/TypeError instead of the fixed refusal; [initial ordinary assessment](ORDINARY-READINESS.md). All previously verified49-path/16-runtime scope,10 actual direct emissions,949 ordinary test receipts, private helper/authority proofs, intentional inline observer retirement and honest Codex/Pi exit-proof limits remain recorded. Neither finding requires restoring inline observer counters or inventing new diagnostic machinery. Released packages remain historical for this changed runtime.

WORK/local readiness only; no formal task transition or source/current-contract/index/Native/build/CI/publication/owner action. Final relay must report BOTH R1 and R2.
