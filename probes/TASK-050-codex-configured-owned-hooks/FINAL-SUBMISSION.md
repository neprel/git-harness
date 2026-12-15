# TASK-050 final worker submission

Developer/1, 2026-12-15. Implementation and authorized validation are complete. Submit for independent formal task review; prior local-readiness and hosted verdicts are evidence, not formal task acceptance. No publication or owner-session recovery was performed.

## Exact submitted revision

- Hosted HEAD: `f65bb2851c394e9003033ec151877d1083e9955b`.
- Final source commit: `0af6e5bec19b8211da6950b903caf9f8778270cd`.
- Canonical 440-file manifest: `b571d312cd40cdbd804e790b303a333054c2e841d5ccddb35c9683893fc84a78`, in [portable-true-source.json](portable-true-source.json).
- Runtime 112 files remain source-qualified at `5291b9bbdee0f0cfb4348e9ebd2a708ccfc0be04`. The final source commit changes only the preserved-user fixture command `/bin/true` to POSIX `true`, plus list formatting. No package rebuild is required for that test-only change.
- Root LICENSE remains SHA256 `fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341`. Owner overlays and historical evidence are preserved.

## Acceptance and requirement reconciliation

| Task criterion / approved requirement | Implemented behavior and evidence |
|---|---|
| AC1: bounded diagnosis | [Controlled facts](controlled-facts.json), [proposal](PROPOSAL.md) and [initial results](RESULTS.md) distinguish healthy registration from the configured-owned hook mismatch and reproduce the Python helper warning escape. Synthetic app-server/remote contexts previously refused with 5 while the embedded classifier accepted. No owner hook payload or inner exception was captured. |
| AC2; FEATURE-007 R1, FEATURE-006 R3 | Configured callbacks acknowledge only the structurally verified existing owned context, return 0 without registration/sync/stop mutations, and leave authority with Core's original receipt. Direct embedded guards, malformed/unknown refusal, runtime identity, stale callbacks and cleanup remain protected. Registration/configuration/owned-launch controls and actual composition evidence are linked in [RESULTS.md](RESULTS.md). |
| AC2; FEATURE-006 R1/R6 | Installed guard/version/origin/resource binding, selective merge, user command/group/order preservation, idempotence and native trust remain. Both event fixtures derive their preserved-user command from the same authored input. [Portable correction and AST proof](PORTABLE-TRUE-RESULTS.md) establish that only its no-op literal changes; no product rewriting of arbitrary user hooks was introduced. |
| AC2/AC3; FEATURE-003 R6 and owner-approved backend exception; FEATURE-011 R7 | Core and Codex helper reuse the existing target-derived Python diagnostic boundary. Only the owned app-server backend stderr is additionally routed to the same already-open file under the explicit owner approval. Backend stdin/stdout, TUI terminal I/O, parent fd2, argv, ownership, lifecycle and return behavior remain. Ordinary real-child/PTY and open/deferred-error controls are in [initial results](RESULTS.md) and [backend results](BACKEND-SINK-RESULTS.md). Native FD writes are private unsanitized output and do not acquire Python deferred-loss detection. |
| AC3; FEATURE-007 R2 and FEATURE-011 R7 | Latest provisioned clients, private homes, offline local mocks and original config/main/marker/history/exit/ownership/lifecycle assertions pass in three full hosted attempts. [Final stability assessment](hosted-review-49544602137-attempt3/ASSESSMENT.md) and [three-attempt summary](hosted-review-49544602137-attempt3/stability-summary.json) retain exact source, version, artifact and isolation provenance. |
| AC4: independent evidence and owner guidance | Same reviewer independently checked original implementation, subsequent authorized corrections, packages and all three hosted attempts; each scope remains recorded in task Review. [Final assessment](hosted-review-49544602137-attempt3/ASSESSMENT.md) has no concrete findings. Formal task acceptance is still requested. Existing [configuration guidance](../../works/docs/configuration.md) and [CLI diagnostic guidance](../../works/docs/cli.md) explain refresh/trust and diagnostic limits; the concrete recovery sequence is restated below. |

Applicable current contracts are [FEATURE-007 R1/R2](../../specs/current/git-harness/FEATURE-007.md), [FEATURE-006 R1/R3/R6](../../specs/current/git-harness/FEATURE-006.md), [FEATURE-003 R6](../../specs/current/git-harness/FEATURE-003.md) and [FEATURE-011 R7](../../specs/current/git-harness/FEATURE-011.md). The task's recorded owner approval changes only the backend stderr exception. Archived contracts and earlier rejected proposals remain unchanged. Dependencies TASK-048 and TASK-049 are in `tasks/close/developer/`.

## Validation and packages

Existing focused controls include 202 initial implementation passes; 340 backend diagnostic passes; 257 final reader passes and 257 portable-literal passes. These are separately source-qualified results, not a newly aggregated test execution. Ruff, formatting and whitespace checks passed for their reviewed changes. Ordinary source-bound shell controls independently verify both events using `true` with zero status and no output. No broad duplicate tests were added for the one-literal correction.

The one authorized local backend Native composition passed at its original `3b7a3d89` manifest with the original partial four-row public trace. The corrected reader's 16-row retained-log replay is separate evidence, not another Native execution; [reader results](BACKEND-READER-RESULTS.md) preserve that distinction and its existing 8 MiB exported-file budget.

CI `49544602137` attempts 1, 2 and 3 each have all 13 jobs PASS: 39 successful job executions, 36 separately retained original ZIPs and 66 complete reports. Mac Codex passed in 82.51 s, 79.16 s and 89.73 s respectively. All other adapter compositions, both shared cycles, six portable selections, native-version checks and lint passed. Each attempt has its own immutable source/report/artifact packet. No further repeat is required or authorized.

Fresh unreleased 1.0.3 distributions are unchanged:

| Artifact | Bytes | SHA256 |
|---|---:|---|
| wheel | 326436 | `ca2ff479714f453b8c97a075626ca73c134a46f10fc02b9ca060e1826868342a` |
| sdist | 337392 | `f271ac5cb470f758dcf3fc5d2abfd606ad27ecdabf9d9f5c732fa803da64e108` |

[Package results](BACKEND-PACKAGE-RESULTS.md) retain the existing 29 distribution checks, both archive/clean-install 112-runtime-file comparisons, resources/notices and preserved older 1.0.3/1.0.2 pairs. Nothing was published, tagged or installed into the owner's tool environment.

## Material limits and recovery guidance

The latest corrected fixture passes three complete Intel hosted attempts. Ordinary Darwin ARM evidence proves that the former `/bin/true` fixture path was absent there, but no retained authenticated receipt identifies the exact failed handler in every historical Intel run. Older first-new-a and resume-a failures, unbound text code 127, twelve CLOSE rows and their exact revisions remain unchanged. `completed` means the native wait completed, not exit 0. Passing reports have empty failure facts; absence of trace is not additional success evidence or complete handler coverage.

Raw backend stderr is private unsanitized Native data. Direct native FD writes retain native error/timing behavior; Python deferred-write-loss guarantees do not apply. Public failure projection remains finite and carries no command payload, private paths or invocation identity. Existing incomplete-progress evidence remains checkpoint-only. Actual saved-source observations confirm saved-SID resume and do not claim the absent-source branch was exercised.

Attempt 3 macOS Pi 1.10.0 has a different lock SHA from attempt 2 while its reported executable SHA is unchanged. Exact receipts retain that provenance difference; neither complete environment identity nor its cause is claimed. Existing native trust/bubblewrap notices remain in passing cycle diagnostics; the logs are not described as error-free.

After any separately authorized release or installation, the owner intentionally upgrades, reruns `git-harness config --harness codex` from the actual launch directory to refresh installed version/origin/resource binding, grants the normal Native hook review/trust for the exact definitions, and launches normally. The existing diagnostic location is derived from the chosen registration file. Do not clear or rewrite live registration, proofs, locks, history or the active TUI to repair this in-use session. Direct native shutdown still lacks an original Core receipt and retains its documented explicit trigger-stop requirement. The owner session was not restarted or changed by this task; current validation grants no publication or live recovery authority.

Submit the sole task record to `tasks/review/.unassigned/` with all relative links rebased and verified. Same reviewer must make the formal acceptance decision; manager alone may close the task.
