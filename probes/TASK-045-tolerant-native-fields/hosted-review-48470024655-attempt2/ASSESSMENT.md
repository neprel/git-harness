# TASK-045 hosted repeat review — CI48470024655 attempt2 / reviewer/1

Verdict: **NOT READY; the requested stable full series is not established**. Attempt2 final API is completed/failure, **12 successful jobs / 1 failed job**, not cancellation. [Attempt2](https://github.com/neprel/git-harness/actions/runs/48470024655/attempts/2) uses exactly the first-green head `8bb2ec05210575b833af8f452c697d4c81fadb47`, reviewed source `13bad04435eb6bf258d7b283f71f8ca8c279d044`, 440-file manifest `279f0b685f2aecf608673a2c3de9d57e3dddc2afb949a90dd85e7bd9f92aaef5`. Sole standard watcher24338 closed exit1; no active watcher remains.

## Actual Mac Claude failures

Original macos-native-acceptance-claude.json records **3 tests / 2 failures / 1 pass**, exit1. Both ordinary and imported cases export ValueError, controller.py:464. Unlike older unexplained PID-conversion failures, this run preserves the actual query and immediate caller:

| Fact | Both failed cases |
|---|---|
| Exact failing operation | screen(): self.pane = int(fields[0]) |
| pane_pid | empty string |
| pane_dead / pane_dead_status / signal | '1' / '0' / empty |
| Query caller | controller.py:1051, existing exit loop after native_command('/exit') |
| Geometry / server PID | 120x40 / numeric; server IDs27546 ordinary,35939 imported |

The parser persists the nine-field query then raises on int('') **before** normal_exit_ready at1052. That unchanged predicate already accepts explicit dead1/status0/no-signal, as independently checked with both original rows in postexit-control-result.json. This proves a concrete fixture post-exit observation failure; it does not prove all later cleanup/history assertions passed or the exact cause of the absent PID. Full exported failure frames remain empty; the retained caller comes from the actual pre-conversion pane-query diagnostic, not an invented stack.

Cached pane_dead=False, owner-alive and metadata-missing facts are earlier observations and do not override the actual query or establish causality. This is neither the previous first/second-safe message deferred3 nor evidence of post-paste retry. Official public pytest outer failures are test_owned_core_ordinary:18 and test_imported_core_context:33. Channels passes, including its tested normal-End/timer behavior. A narrow post-exit-only test observation proposal has [no contract blocker](POSTEXIT-DISPOSITION.md), pending manager authorization and exact implementation review; active PID/ownership/input guards must remain strict.

## Preparation, client provenance and passing scopes

Mac preparation **passed** and the Native test step actually ran and failed. Long Homebrew source compilation, including cmake's recorded24-minute build, explains part of the wait in the official log; duration was never treated as cancellation/test failure. Homebrew emits unsupported-Intel and overwritten-link warnings; neither is established as the cause of these tests. This is not the prior483770 setup-uv infrastructure failure.

All 16 comparable actual client pin/Node records match attempt1: Codex0.175.0, Claude2.1.337, OpenCode2.5.1, Pi1.9.0, Antigravity1.5.27, Node22.19.0. However the Mac Homebrew logs install **tmux3.7c in attempt1 versus3.8 in attempt2**, with changed dependency installations. environment-comparison.json retains exact original log lines/hashes. This is installation provenance; the run does not export a separately hashed executing tmux binary or prove this version difference caused the empty PID. No downgrade/pinning/workflow change is inferred.

All six portable cohorts pass: Linux5461 each, Mac5473 each for Python3.11/3.12/3.13, zero reported failures/errors/skips, branch coverage85.78724903134906%–85.84008453680873%. Linux all five adapters and shared cycle pass, including Claude3/3. Mac other four adapters and shared cycle pass. The Mac Claude Channels case passes; ordinary/imported do not.

## Complete independent evidence

Retained **12 attempt2 original ZIP bundles / 22 original report JSON files**, aggregate **2 failures / 0 errors / 0 skips**. Artifacts are selected by exact attempt2 suffix; attempt1 files are never mixed in. Both actual cycle diagnostic texts were individually decoded, hash-checked and inspected: each24276 bytes, SHA256 `20ea1b2b2cff1079de6efcfae037e092e9cce567b6534dd41f83de980e95bc25`, captured/unredacted,336 lines/44 distinct expected native-field, projection and privacy warning lines, no unexpected error/traceback/escape. These are attempt2 payloads.

Final attempt-specific API/jobs/annotations/log archive, artifact IDs and original ZIP hashes, actual decoded cycle logs, original reports and mac-first-failure.json, final-evidence.json, source verification, environment comparison, read-only controls and closed watcher records are retained. Final independent Git+disk440 comparison, empty index, root LICENSE and Release unchanged verified. **All209 previously recorded attempt1 file hashes remain unchanged**. First-green attempt1 remains a complete success with its own scope, not a stable repeated series.

No reviewer rerun/dispatch/cancel/Native/source/index/push/publication or lifecycle move. TASK-045 stays work pending the concrete fixture correction proposal, exact independent review and required hosted stability/formal submission. Original prior failures, partial cohorts, historical unknown predicates and bounded approvals remain intact.
