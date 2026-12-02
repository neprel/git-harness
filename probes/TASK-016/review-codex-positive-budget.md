# TASK-016 Codex positive fixture budget review — reviewer/1

Qualified SOURCE/CONTROLS PASS exactfad6c2836bfbf6c0e182a206003cf4f6b031341e.
Manager's narrow freeze exception authorizes only the captured-history positive
test to use the existing normal public operation budget. It tests correct
captured-home/readback/launch wiring, not an approved one-second performance SLA.
Both independent write and read requests now use duration(DEFAULTS.timeout),
the existing15-second public default. Runtime deadline enforcement is unchanged.

[Independent hosted failure evidence](review-codex-positive-budget-failure.json)
binds live artifact15580471192, run46831347631/head8570906a, ZIP SHA
33300531d1cd4590cdb8a5be314f274d9f5a995c917014fea985910c88eafa57 and saved report
bytes:3472tests/1FAIL/0error-skip on LinuxPython3.11. Private job log SHA c8ea544c...
confirms storage.py57 raises operation-exceeded-budget, after materialization's
post-write deadline check at376 via runtime248/adapter98. No raw log is exported.
Detailed I/O delay cause remains UNKNOWN; no README/docs causal claim.

[Scope/AST verification](review-codex-positive-budget-scope.json) reconstructs
WHOLE original test module after removing the two local imports/one assignment
and reversing only the two timeout arguments. Eight other functions are AST
unchanged. The actual subprocess.Popen failure guard, captured CODEX_HOME,
wrong ambient CODEX_HOME, readback path and guarded launch/environment assertions
are intact. All dedicated short-budget tests in this and other files remain
unchanged. No production, packaged input, dependency, workflow, script or README
change; no new test/framework, clock manipulation or resource invocation.

[Independent100 affected checks](review-codex-positive-budget-controls.log) pass
1.87s across test_codex_adapter.py, test_codex_storage.py and test_codex_history.py.
[Ruff check/format](review-codex-positive-budget-style.log) pass for the one file.
Checks run with locked uv from an isolated works directory, archive857 plus the
single test-file overlay. The overlay hash and sole product diff independently
prove the entire tested product/workflow snapshot equals exactfad6 at review.
This is source/controls evidence, not a full portable suite or native execution.

No source blocker to manager's next existing hosted CI/merge sequence. Prior857
CI remains FAILED; developer separately reports a native-cycle failure whose
cause this narrow review does not assess. No prediction that this unit fixture
change resolves other jobs, and no old failed result is relabeled. Whole TASK-016
remains open until exact final-main gates and new tested distributions pass.
Restore all commit/push/branch/manual freeze after this permitted review record;
manager owns merge/switch/old-branch cleanup and subsequent dispatch. Reviewer
performs no Native/model, build, product edit, push, dispatch, tag or upload.
