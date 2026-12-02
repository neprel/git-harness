# TASK-028 partial review: origin wiring and timer cleanup

reviewer/1 accepts scoped source06d1f729 against bd23c4e7. This closes the
confirmed origin-shadow defect missed by the earlier partial source review.
The earlier source-ready verdict remains superseded for that concrete defect;
all hosted failures and qualified actual passes remain unchanged. TASK028WORK,
TASK016held. No Native client, dispatch or retry performed/authorized here.

Independent immutable archives under
/var/folders/_c/9qkspkfn7pl3m133nn9666g40000gn/T/task028-review-shadow-timer-tlntx5re:
fixed=06d1f729, old=bd23c4e7. The old archive received ONLY the new checkpoint
unit-test file, leaving old product bytes unchanged. From old/works/,
`uv run --locked pytest -o addopts= -q tests/unit/test_antigravity_checkpoint.py
-k real_status_entry` FAILS1/53deselected1.16s at the real registration.main
entry: after_status HistoryConflict, _parent_from_origin123/on_stop121,
budget_expiredFalse. This independently reproduces the exact integration bug
and demonstrates that the new regression detects it. Private simulated I/O
surfaces and final delegate are mocked; observe/register/capture/after_status/
on_stop/current/synchronize remain real and append actual private Core.

From fixed/works/: `uv run --locked pytest -o addopts= -q
tests/unit/test_antigravity*.py tests/unit/test_native_isolation.py
tests/unit/test_ci_release.py`:618PASS12.25s, including real entry append2/
pending-clear/exact delegate and12actual-loop timer ordering controls. Ruff/format
all4changed files PASS. Logs/JSON accompany this review.

Whole registration file bytes match bd23 after ONLY existing metadata local
origin->context substitutions. Whole controller bytes match after ONLY moving
the existing stop_accepted_timer call before primary actor.current (after input
submission), gated timer!=None/notstopped, and deleting its late duplicate.
All other works/.github bytes unchanged except the2owning unit-test files.
The initial reviewer scope-script assertion wrongly expected only one current
anchor despite the separate receiver loop; corrected to target primary anchor,
then whole-file byte equality passed. This was a verification-script correction.

Ack-only cleanup still uses exact accepted1/running worker/public stop/PID-birth
checks. Missing/unknown/busy Native state still prevents completion; accepted
log cannot satisfy MAIN5/exact reply/current idle/fresh Stop/no-worker/normal-exit/
final-history oracles. Quotas, interval8, guards and budgets unchanged. Moving
cleanup removes an unnecessary availability gate but neither proves the refused
sixth MAIN came from an exact tick nor guarantees every recurrence race is gone.
No source blocker found. Actual Native checkpoint/timer success remains pending.
