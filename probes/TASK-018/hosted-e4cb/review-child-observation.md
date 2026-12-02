# TASK-018 exact-child test observation — reviewer/1

Qualified SOURCE/CONTROLS PASS exactb00aa27217a62764a3992d9c4651f449d8542428.
Only test_opencode_cold.py adds a private read-only poll of the SAME captured
ProcessIdentity, using duration(DEFAULTS.stop_timeout). KnownFalse alone succeeds;
True/None continue to the bound and still fail if unverified in final sample.
No kill/signal/RPC/retry is added. Existing readiness5s/operation0.05s/APIError/
identity construction AST is unchanged;15 other existing functions are unchanged.
This is bounded post-error evidence observation, not a runtime deadline extension
or guaranteed zero-lag contract. Production group kill/reap/uncertainty/success
cleanup remains byte-identical. No persistent hosted leak/cause is established.

Independent exact-snapshot29 tests PASS5.04s; dead/delayed/alive/unknown controls
verify exact same identity throughout, delayed startsTrue thenFalse, live/unknown
fail at existing bound. Real fake-group cleanup case passes without extra signals.
Ruff check/format299, requirement map and workflow lint pass.
[Controls](review-child-observation-controls.log), [style](review-child-observation-style.log),
[map](review-child-observation-map.log), [workflow](review-child-observation-actionlint.log).
Raw executor current JUnit/coverage independently recomputed3454PASS/0 failures/
errors/skips;4551/5348 true branches=85.09723261032161%.
[Recomputed report](review-child-observation-portable.json). Executor log retains18
Native deselected/52warnings/110.35s; not a second independent full suite.
Runtime/Native/scripts/workflows unchangede4cb; package inputs identical9f620/
prior29 clean distribution checks apply. No local Native or image replay needed.

## Completed hosted outcomes retained

CI46810074529 artifact15570257838 ZIP4ce1d0ad and manual46810946106 artifact
15570557904 ZIP088c42e1 independently match live GitHub head/run/digests and each
six archived JSON reports:11PASS/0 errors-failures-skips in EACH native gate,
including one shared cycle per run. [Facts/scope](review-native-results-and-observation-scope.json).
Main CI/PR successes remain; manual completed failure ONLY macOS3.11 portable.
Build/publish were skipped; no tested release-distribution artifact is claimed.
Old immediate-liveness failure stays failed/qualified; this source correction
does not retroactively change it or establish a scheduler/SIGKILL cause.

No source blocker to manager-coordinated ONE canonical push/normal genuine CI
at reviewed current source, preserving all standard gates. Wait for current
required green checks before one manual build-only Release; no selector/skip
framework/local Native replay/unchanged rerun/simultaneous manual/tag/upload or
account action. Reviewer Native/model/push/dispatch:0. Whole018/final current CI/
tested manual distribution remain open;016 waits. Preserve all original results,
owner files and peer changes.
