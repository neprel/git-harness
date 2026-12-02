# Release candidate 1.0.0 — draft pending corrected documentation build

The corrected documentation requires NEW tested wheel/sdist archives. The prior
ac9 artifact15577708656 remains an accepted baseline; it does not contain the
TASK-016 documentation corrections. Final source/run/artifact IDs, file hashes
and download link will be recorded here after the new gates succeed.

## Verified support and limits

Python3.11/3.12/3.13 portable verification covers Linux and macOS. Native support
is limited to the pinned Linux ARM64 configured modes: Codex0.165.0 owned embedded
TUI; Claude2.1.295 glibc owned mode and explicit Channels opt-in; OpenCode2.0.23
configured native TUI/service; Pi0.80.6 with Node22.19.0 and explicit nested extension
loading; Antigravity1.5.20 configured native TUI. macOS native integration and
Windows support are not advertised. Normal project/native trust remains manual.

Claude Channels and Pi native delivery return uncertain admission (exit5), not a
processing receipt; Claude busy handling is deferred refusal (exit3), not native
queue admission. Safe tmux fallback is restricted to its verified modes and only
after definite native non-delivery. Antigravity displayed trigger replies can be
absent from persisted Native/portable history. Its ordinary no-worker checkpoints
are best effort, not a guaranteed abrupt-exit checkpoint. No lossless copy of all
TUI output or unobserved automatic-compaction identity claim is made.

History verification combines20 synthetic Core/codec directions, per-adapter
native proofs and ONE all-five native Core cycle. It is not20 native pair runs.
Accepted TASK-015/018 evidence and every historical failure/unknown cause remain
qualified; new documentation does not change runtime behavior or broaden support.

## Owner publication sequence

1. Download the final tested artifact recorded above, verify the ZIP and both
   distribution SHA256 values, and use those exact files without rebuilding.
2. Recheck PyPI name availability/ownership, then upload1.0.0 manually using the
   owner's local publishing account. The read-only check on2026-12-02 returned404;
   it did not reserve the name or verify publishing authority. Agents do not upload.
3. Verify the published project/version and clean installation. Do not try to
   automate the first upload through tagv1.0.0; that automatic path is refused.
4. After the first publication, configure the repository/default-branch/tag
   restrictions and environment `pypi` as described in works/PUBLISHING.md.
   Restrict the environment to owner-controlled version tags, with no required
   per-release environment reviewers. Do not configure a long-lived PyPI token.
5. On the existing PyPI project's Manage > Publishing page, configure these values:

| Field | Exact value |
|---|---|
| PyPI project | git-harness |
| GitHub owner | neprel |
| Repository | git-harness |
| Workflow filename | release.yml |
| Workflow path | .github/workflows/release.yml |
| Environment | pypi |
| Protected default branch | main |

Subsequent owner-controlled version tags (starting after1.0.0) require matching
package version and successful exact-commit gates/build. Only the separate publish
job requests OIDC and downloads the exact tested artifact; it does not rebuild.
No additional manual environment approval is required after owner setup. Ordinary
CI, PR and manual build-only runs never publish. A GitHub Release is created only
if the owner requests it. No tag, upload, repository/account/environment change,
Trusted Publisher setup or package publication has been performed by the agent.
