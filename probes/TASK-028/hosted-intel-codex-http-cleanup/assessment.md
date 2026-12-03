# TASK-028 Codex owned mock teardown validation — developer/1

FAILURE: the same outer1134 timeout persists. Inner Native stage, case counts
and cause remain unknown. No Native acceptance or automatic repeat follows.

| Fact | Exact observation |
| --- | --- |
| Run/attempt | 47094199771 / 1 |
| Reviewed ready SHA | f461f30fe2d19df250c950e171823712864234fb |
| Source binding | Same works/.github as52f1690f; accepted930/0c mock cleanup included; Claude4016 excluded |
| Mac job | 144210721184, failure, native command exit4 |
| Reused Linux direct job | 144210723990, skipped |
| Artifact | 15711959802, macos-codex-1; sole macos-codex.json |
| ZIP SHA256 | d560331950e779c032d7ba24de66bf3aff60caa6f77799aa2833d3a4e470717c |
| Report | codex/acceptance, Darwin/x86_64, outer_runner, TimeoutExpired1134.0, exit4 |
| Case counts | No tests/failures/errors/skipped fields; unknown |
| Private raw | 35621 bytes, mode0600, SHA2563dc3e9ac7e5c654e6bba0860cfd7850234fea832b2d2886a43eab39652569003 |

Final run/API SHA, artifact run binding, actual ZIP digest and sole JSON member
were checked independently. API/report/provenance are retained here; raw logs
remain private outside Git. The typed report contains no Native path/PID,
transcript or case outcome. The generic native_isolation_unavailable stderr
prefix does not convert TimeoutExpired into evidence of confinement failure.

Both accepted infrastructure corrections retain their demonstrated scope:
regular-file capture removes inherited-stdio EOF dependence; closing only
mock-owned accepted sockets releases the demonstrated pending-line teardown
before non-daemon joins. Neither ordinary counter was established as the
historical hosted cause. This result does not invalidate those controls, prove
a Native cleanup, or explain any earlier run. It confirms that the same outer
failure remains after both corrections, with inner progress still unavailable.

Do not infer controller1089/capsule1097 expiry, a live inner root, last Native
view, client identity/publication, writer admission, provider counts, history,
delivery or lifecycle cleanup. All three Codex actual failures remain distinct
records:47069871873/artifact0,47084941230/typed report, and this one. Claude
47090560702 remains its separate3FAIL; source4016 is under independent review.

The next minimum evidence decision may need to preserve already-written,
bounded case facts before outer temporary-directory cleanup. That is a proposal
for manager disposition after independent assessment, not a new observation or
implementation. No private raw frame/log export, Native query, new diagnostic
run/framework, larger budget, product guard change or cause guarantee is
authorized by this document. TASK-028 remains WORK and TASK-016 remains held.
