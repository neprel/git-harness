# TASK-026 final acceptance map — accepted by reviewer/1

Final submission: Linux ARM64 / Antigravity CLI1.5.20 advertises the seven
existing interfaces only on its verified platform. Final wheelaf866a918/sdistcabd2ffd contain111 exact current Python/TypeScript
sources; manifest76d3af83. [Package](final-package.json),
[29 installed-distribution checks](final-distribution.log),
[3179 portable tests /89.83% /107.67s](final-portable.log); Ruff and format290 pass.

Functional checkpoint sourcec04054fd/98db4547 and diagnostic-only registration
0ee2e9be/f24f8a23 are unchanged. The final source change promotes capability
metadata and docs; no further Native/model replay is needed for that change.
Actual7a0dde05 minimal case is independently accepted84ec0827: BOTH registered
regular+nested AUTO2->4 before manual sync, repeat no-op, disabled preservation
and actual NativeEOF0; four fixed Main/two titles/full493106audit, export/remove/
absence23.448747s. The actual case used wheela16c6192/manifest696ddaca, not the
final metadata-only package. [Current record](checkpoint-uniform-handoff.md).

Prior registered Native4/Core2/pending341/neweridle350 failure remains preserved
with cause unproved; the accepted bounded positive does not show a budget fix or
unconditional durability. Initial unpaired registration is a separate documented
window. Whole-task independent acceptance is pending.

| Approved requirement | Current evidence and boundary |
| --- | --- |
| FEATURE-012 R1 existing TUI/current identity | Direct ordinary-terminal and owning tmux Native registration/current-ID accepted components; no replacement agent. Exact configured .sessions/chosen.json and captured native cwd/HOME/process/birth are retained. |
| R1 restart/clear/fork/switch | Fresh adopted clear01666442, fork withdrawal6617dc25, exact original-ID same-process resumea24c5bf9. Old Core generation remains refused even when original Native ID returns. [Switch results](switch-native-results.md), [clear](clear-native-results.md). |
| R1 rewind | Selected controlled prompt and actual UI effects accepteddd347d11. Initial sampled idle then later public UNKNOWN retained; latest post-check identity was not captured. No stable final-ID, persisted history cut or new inference-context claim. [Qualified results](rewind-native-results.md). |
| R1 compaction | Compatible-summary receiving context accepted4bf552f5. Actual automatic-compaction identity was not triggered/observed. [Bounded pinned-source finding](identity-transition-source.md) proves metadata leads only; no guessed command, threshold, environment or mock protocol. This remains an explicit verification limitation. |
| R2 local configuration | Selective status/settings and local hook namespace merge preserves user config. Configure each actual launch cwd; parent settings inheritance is not hook inheritance. Installed nested checkpoint/disabled/no-op/actual EOF verified repeatedly; latest registered regular+nested minimal actual case passes; independent bounded positive accepted84ec0827. Prior registered failure cause remains unproved. |
| R2 original authority/cleanup | Optional run actual-exit finalizer4e344b77 and worker original-owner finalizer0cbdb953. Owner-approved70be/d8e2 direct no-worker mode uses enabled-history completed fullyIdle checkpoint, no separate exit-time guarantee. Sourcec040/98db retains FIRST registration and pairs each verified Stop through the existing newer-idle callback, rejects unpaired/stale owners, and does not enable history or stop workers. Initial Stop may precede FIRST receipt; its context can remain Native-only until manual sync or a later paired turn, even after clean exit (allowed ruling9b9d58f4). No inference-free fresh-ID startup or unconditional durability claim. |
| R3 native idle/busy/partial/approval/from | Accepted admission/wake/busy/context components and qualified modal safetyf133f349, public self-sender envelope8c687a58. Admission != inference; uncertain outcomes never resend/fallback. [Approval](approval-native-results.md), [from](from-native-results.md). |
| R3 shared tmux fallback | Minimal owning attestation521f213a accepteda59f1016 and actual positive/draft/modal integration95e8c958. Exact120x40 blue Gemini3.1Low composer only; unknown layout refuses. Attached-client exit is not relabeled Native exit. [Results](fallback-native-results.md). |
| R3 public watcher/timer | Actual created-file event and8s timer JSON/Unicode/context/replies/sameSID/Stop/exactUUIDcleanup accepted29127931, direct NativeEOF0. [Results](trigger-native-results.md). Accepted trigger source/evidence is retained separately; unchanged triggers are excluded from the minimal changed-checkpoint proof. |
| R4 native history/Core continuation | Accepted selective SQLite/native-cache writer, same-candidate reuse/recovery and exact prefix/receiving new-turn components. Saved-origin exact-ID public resumea1160784/ba46dac5. Completed tools73328414/f6087804, images35c0100b/833fe1f2, compatible summary30ead112/4bf552f5. No generic route or live-history overwrite claim. |
| R4 losses | Pinned default model serializer omits assistant image context; bytes retained and explicit omission counted. Supported user/tool images reach actual model exactly. Unsupported fields retain losses. Strict cold WAL preview Unsupported4 is permitted; optional parser withdrawn1027a83b/edaddf6d, no temporary disk-copy exception. |
| R5 current reusable suite/package | tests/native/antigravity uses the current installed wheel, private Linux ARM, two ordinary TUIs/four fixed Main turns, at most two exact title requests, existing full network audit. Record-only observer; original generated Stop remains unwrapped; status stderr FD capture exports only fixed diagnostics. Regular and nested actual FIRST-owner receipt precedes each tested checkpoint turn. Latest changed-boundary positive accepted84ec0827; earlier failures remain. Final portable3179PASS107.67s/89.83%,312owningPASS3.85s, exact111finalwheel/sdist and29final installed-distribution checks pass. Final source promotion changes only metadata/docs, without replaying accepted native/model cases. |

All earlier partial/failed cases and independent qualifications remain in task/Git
history. Missing hooks/discovery or failed persistence cannot be inferred from a
synthetic callback pass. No routes/hosted CI/other platforms or whole TASK-026
acceptance follows from this map. TASK-015 waits; TASK-018 remains open.
Root owner LICENSE remains SHAfac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341.

## Independent whole-task verdict — reviewer/1, 2026-12-01

ACCEPT exact submission `87bcaeb402772fc17179f8cfea229fb5b6f08d85` against
approved CHANGE-010 and the task criteria. No blocking product findings remain.
The preceding component boundaries remain in force; their historical pending
statements describe their original review stage. This verdict accepts TASK-026,
without accepting TASK-015 routes or TASK-018 hosted/release work.

Independent exact snapshot: 378 tracked works files plus four tracked root
workflow files; 359 frozen inputs and 111 packaged sources match submission.
From isolated works: `uv run --locked pytest` passes 3179, deselects 13 native,
89.83% coverage, 51 existing warnings, 100.33s. Initial snapshot omitted root
workflows and caused one CI-matrix setup failure; correcting the snapshot yields
the full pass, with no product change. The retained initial log records that
reviewer setup error. Ruff check and format pass for 290 files. Independent
installed-distribution verification passes 29 checks. `uv build` produces wheel
and sdist byte-identical to the submitted artifacts. Supported/unsupported
capability metadata branches match the seven existing interfaces; those branch
checks are portable checks, not native runtime evidence. Reviewer Native runs: 0.

Reproduction: export exact revision including root workflows into an isolated
checkout; run the above pytest, `uv run --locked ruff check .`,
`uv run --locked ruff format --check .`, `uv build`, and
`uv run --locked python scripts/verify_distribution.py` from its works directory.
See [portable log](review-final-portable.log),
[initial snapshot log](review-final-snapshot-setup.log),
[distribution log](review-final-distribution.log), [build log](review-final-build.log),
and `whole_task_final_review` in
[review record](review-uniform-checkpoint-handoff.json) for source/artifact hashes.

Accepted scope is Linux ARM64 / pinned CLI1.5.20. The initial unpaired Stop can
remain Native-only until manual sync or a later paired turn, including clean exit.
Prior registered checkpoint failure remains unexplained; bounded later success
is not a cause closure, budget fix or unconditional durability guarantee. Optional
activation ownership stays false; legacy identity changes withdraw old authority.
Actual selected rewind and compatible-summary continuation are verified; automatic
native compaction identity remains unknown under manager scope ruling a0c23e27.
Exact-prefix/source/owner refusal rules remain enforced. Assistant-image omission
is explicit; cold-WAL refusal, terminal layout, modal/admission and history limits
remain as stated above. No route, release, publication or hosted CI acceptance.
Root LICENSE and peer changes are untouched; all previous findings are retained.
