# TASK-052 R1/R2 correction readiness

Developer/1. Approved CHANGE-013/base `27436c12bf8f553770f0f3ed2b4f319d150f643a`. Corrected canonical440 source `fc3dfab8290b4960e3894bb2644e3d4b0e1509d4bd23a78cdc31c3f94a5fa495`: nine correction paths against rejected `3bb33d0e3bb6c5dc5980b4db9cff3bf8b94f25f2b93884e60c28f9fcfa5bc40c`, still49 changed paths against base, including16 runtime and9 Native fixture sources. [Source](r1r2-source.json), [patch](r1r2-source.patch), [scope proof](r1r2-scope-proof.json). This is a request for independent local readiness recheck, not acceptance or task transition.

## Findings corrected

R1: Codex validates the essential event value as a string before set membership. Lists, objects and other malformed types now yield the existing fixed refusal marker and exit5 without traceback, stdout output or state mutation. Six malformed values run through the actual config-emitted module in existing tests; normal supported events and optional-field behavior remain covered. [Exact original reviewer replay](r1r2-counterexample-replay.json) independently repeats its four values against the emitted entry: all refuse5 with no traceback or writes.

R2: Codex, Claude and Antigravity configuration ownership recognition now checks candidate executable identity against the actual ConfigureRequest interpreter through a small shared samefile predicate. Real absolute symlink aliases match; foreign, missing or unverified candidates do not. Commands are checked as strings before shlex parsing. No candidate is executed, and no basename guess, version, package-origin, digest, registry or compatibility wrapper is introduced. Claude foreign reserved MCP refuses before writes; unrelated hooks, Stop entries and the complete delegated status command are preserved.

All five original reviewer before-config payloads are replayed using actual adapters in private workspaces and pass preservation/refusal. Existing tests additionally cover those five shapes with /bin/echo and a custom executable named python, plus real interpreter aliases and idempotent reconfiguration. Candidate execution is trapped. Fictional nonexistent interpreter positives were replaced with real aliases, including the private MCP capture control, so it still tests a legitimate configuration-change preflight rather than a foreign installation.

The executable filter applies only where configuration supplies its selected interpreter. The Antigravity runtime structural parser without configuration context does not call it; runtime.py bytes are unchanged from the rejected freeze. All9 Native fixture source files and all10 actual generated callback argument arrays are unchanged from that freeze. Original private-launch GUARD/argv and Codex lifecycle/authority proofs remain applicable. There is no new runtime current-interpreter/package admission gate. [Proof](r1r2-scope-proof.json).

## Verification and retained evidence

Final focused existing-home run: **968 PASS**, zero failures/errors/skips, pytest19.96s and XML19.488s. [JUnit](r1r2-verified.xml), [log](r1r2-verified.log), [checks](r1r2-checks.json). Ruff check/format pass for47 changed Python files and git diff --check passes. [Style](r1r2-style.json). The five real copied-install package-upgrade controls remain in this passing run; Codex/Pi refusal controls still do not claim positive Native identity proof.

Earlier correction controls remain: R1 126P, R2 focused278P, capture40P. The earlier r1r2-final run was967P/1F because the old fictional interpreter fixture is correctly foreign under R2; its original failed XML/log are preserved. The final passing run follows the real-alias fixture correction. The replay script's initial Antigravity probe field lookup failed before results were emitted; its corrected lookup uses the original statusLine.command. No product change was made for that probe lookup.

The rejected20-file evidence packet and reviewer counterexamples remain unchanged and hash-verified. This new correction packet retains the failed run and exact reviewer inputs separately. Root LICENSE remains `fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341`; Git index remains empty.

## Limits and requested review

Request the SAME reviewer to close R1/R2 and recheck the nine changed paths against the manager's bounded correction grants, with the prior whole-scope assessment retained where unaffected. TASK-052 remains WORK. No Native execution, full portable qualification, distribution build/check, CI, source commit/index/push/publication or owner-state action occurred. Individual Native callback exits remain unknown; completed is not exit0. Existing distributions are historical and unqualified for this changed source. Later Native/package/hosted gates need a separate grant. TASK-051 diagnosis/error/timeout work remains separate and unchanged.
