# TASK-016 documentation source review — reviewer/1

Source01f340bda4a0ec4ebcc12d7a42fa1ef6ad9f1ea0: one recipe correction required
before source approval/new build. Whole TASK-016 remains with developer/1.

R1 — works/docs/testing.md explicit native entry point lists Antigravity among
choices immediately following the --suite foundation example and standalone
provisioning example. scripts/provision_native.py restricts --client to
(*CLIENTS, "all"), where CLIENTS is only Codex/Claude/OpenCode/Pi. Antigravity is
added only in the all branch. The foundation node test_pinned_version.py also
indexes CLIENTS[client] and npm lock files, so Antigravity cannot use that node.
This is a concrete non-reproducible recipe, not a missing native support claim.

Correct only the prose/example distinction: direct npm provisioning/foundation
uses the four clients; combined --client all provisioning adds the pinned
Antigravity artifact for its existing adapter/acceptance selection, all inside
the documented private offline Docker execution. Do not change implementation,
client pins, test coverage or requirements to accommodate the mistaken prose.
Re-review exact corrected source before building new archives.

The other editorial changes match accepted015/018 evidence and FEATURE011R7-R9:
configured current Channels/native uncertainty/busy refusal, LinuxARM native vs
macOS portable scope,20 synthetic routes/per-adapter proofs/ONEshared cycle,
Antigravity displayed-vs-persisted losses, actual worker zero-status criterion and
owner first upload then later automatic configured tag publication. The five
Markdown paths are the only changed works/workflow inputs; runtime111, tests,
scripts, workflows, dependency lock and version remain identical to ac9.
[Source-only facts](review-documentation-scope.json). No Native/client/model run,
new build, push, dispatch, tag, upload, product edit or owner approval request.
