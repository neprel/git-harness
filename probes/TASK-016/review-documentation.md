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

## Corrected source acceptance

R1 CLOSED; qualified documentation SOURCE PASS exact
f5f8aea5ad08a3271b598406aa0f1b8f2c65610f. Direct provisioning/foundation lists
only the four npm clients; --client all on LinuxARM64 adds Antigravity for its
acceptance suite. Only this recipe prose changed from01f; other editorial changes
retain the approved claims/limits/release policy. [Independent exact-source facts](review-documentation-corrected.json)
verify the five Markdown paths are the only product/workflow differences from
testedac9,111 runtime files byte-identical and no test/script/workflow/dependency/
version change. [Requirement map](review-documentation-map.log) passes from an
isolated exactf5f8 snapshot works directory with locked uv. No Native, image
rebuild, full-suite repetition or new gate is required for source review.

No source blocker to the already planned new tested archives and normal hosted
CI/build-only sequence. README/docs change package inputs, so ac9's old artifact
remains historical and must not be relabeled. New exact archives, version/default/
resource/license/platform/name/ownerhandoff and hosted evidence still await final
TASK-016 verification; this is source approval, not whole-task acceptance.
No reviewer client/model run, build, product edit, push, dispatch or upload.
