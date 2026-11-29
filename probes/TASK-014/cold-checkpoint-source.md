# Independent known-checkpoint cold-read source

Source/fakes only, after the bed3a26 version1.0.0 packaging checkpoint. No native
launch/SDK/model, no new common field or creation-origin capture. CHANGE-009 R1
still requires additional owner approval. Full next-cohort gates remain pending.

An exact positively ended writer may read its existing captured native file only
when an explicit stored cursor covers all unchanged bytes. Revalidate native
SID/version/physical cursor/hash and use cursor.branch_head as the known leaf.
No cursor, new bytes, altered hash or unknown leaf refuses. The result retains
the original owner reference; it does not assert replacement inactivity. A
separate exact-selected known-writer probe remains necessary before launch.
Protocol uncertainty is translated into the common HistoryConflict rather than
leaking a Pi-specific transport exception through Core history.

For saved launch with a canonical cursor, validate that cursor against the exact
file and require branch_head == last_record_id. Pinned0.80.6 SessionManager
_buildIndex (retained npm-source/dist/core/session-manager.js:609-620) chooses the
last physical entry on cold load. A known different active branch must not be
silently replaced. Linear known checkpoint resume remains eligible; non-tail
active-branch cold resume is explicitly unsupported. Live branch selection still
requires SDK metadata, never a file tail.

The native parent environment filter now also retains the noncredential Core
GIT_HARNESS_HISTORY_MAX_SIZE policy alongside DIR/FILE. Otherwise finalization
would silently use the default size despite a captured native setting. Existing
synthetic parent verification now asserts that setting survives; no native auth
environment is read or retained.

59 focused checks pass in cold-core-focused.log, including actual Core
registration/synchronization/checkpoint read and read-only saved launch planning.
Native identity/context replies are synthetic, and the known writer PID is an
ordinary owned Python test child that exits positively. Both linear and non-tail
branches preserve native/index bytes. Other checks verify no SDK query after
writer exit, missing/changed cursor refusal and common transport-error behavior.
No HistoryStore/synchronize stubs are used by the two Core branch regressions.

From works/:

```
uv run --locked pytest -q --no-cov tests/integration/test_pi_cold_checkpoint.py tests/unit/test_pi_managed.py tests/unit/test_pi_launch.py tests/unit/test_pi_native.py tests/integration/test_pi_import_selection.py
```

Source Ruff passes. These results do not replace the prior full source/package
checkpoint or claim current full/native acceptance. Remaining work is approved
origin binding after the owner decision, public composition and the separately
reviewed finite installed/Core native objective.
