# TASK-016 split SIGTERM trace source review — reviewer/1

Qualified SOURCE/CONTROLS PASS exacta78654152b124cd5e71df55f4343375151f971f4.
[Independent contract assessment](review-split-kill-contract.md) permits recognizing
an actual split syscall without changing the required hook/worker lifecycle.
The correction affects only the test trace parser and existing Python controls.

Complete-call predicate/generator and first-match semantics are exactly preserved.
Split fallback requires exact hook PID, exact worker SIGTERM entry and the next
same-sender non-signal row to be a kill resume with explicit zero result. Another
sender, target, signal, syscall or result cannot supply the match. Matching resume
must follow entry and precede hook exit. The returned ENTRY stamp preserves the
original signal-before-worker-exit order; a valid resume after worker exit passes.
No zero outcome is inferred from controller success, row counts or process death.

[Independent AST/scope proof](review-split-kill-scope.json) reconstructs the entire
old module after removing only kill_term_zero and restoring the one signal_worker
assignment. The complete generator is independently compared after argument-name
substitution. Worker-received SIGTERM from the hook, actual zero exit, parent/hook
independent zero, exact-child wait, child/hook/worker/wait/parent ordering, submitted
time and hook<3s guards are all unchanged. Runtime111, packaged inputs, workflows,
required11 native nodes, audit/report bounds and historical fixture bytes remain
unchanged. No new flag, framework, dependency or public interface.

[Independent214 affected Python controls](review-split-kill-controls.log) PASS10.60s;
[Ruff check/format](review-split-kill-style.log) PASS2 files. Exacta786 archive ran
with locked uv from its isolated works directory. Existing cases now cover complete,
split-before-worker-exit and split-after-worker-exit positives; missing/foreign PID,
wrong target/signal/resume kind, nonzero result, intervening syscall/kill and invalid
entry/resume/hook-exit timing refuse. Existing worker exit, wait, history, renderer,
configuration, isolation and CI/release controls also pass. No full-suite/native/
model/client execution, image or distribution build was performed by reviewer.

[Independent manual57 artifact verification](review-split-kill-artifact.json)
binds live15585189683/head57/run46841798561/ZIP6d95dcea... to all6 saved reports:
10PASS/1ClaudeChannelsFAIL/0error-skip. Reached source path has controller0 and
prior strict functional checks before the literal-kill next() StopIteration.
Saved scalar categories are consistent with a split kill, but matching actual
rows/order are NOT exported. No actual lifecycle/native pass or retrospective
cause/fix is inferred. Failed57 run/buildSKIP/no-distribution status remains.

No source blocker to manager's already specified new-head CI then one build-only
manual sequence after green. This source verdict is not whole TASK-016 acceptance;
final exact-main gates/new tested artifact/owner handoff remain required. No extra
local Native/image/full-suite prerequisite or owner approval gate is introduced.
After the permitted task/probe review record restore all commits/push/branch/manual
freeze. Manager owns further Git/workflow actions; owner files/peer changes remain
preserved. No tag, upload, account action or product edit.
