# TASK-011 private supervisor review — correction required

Reviewer: reviewer/1. Exact bc6161c. Source/fake component returned to developer/1
for R1; TASK011 stays in its existing work location. No native composition test
or product edit was performed. Existing accepted component verdicts remain intact.

## R1 — standalone Unix endpoint is a native rendezvous symlink

Pinned native app-server-transport/src/transport/unix_socket.rs:69-146 explicitly
binds a protected physical socket and advertises the requested --listen path as
a Unix symlink to it. This applies to Linux, including the approved route. It is
not a socket inode at the advertised pathname. Exact upstream bytes/Git blob/SHA
and original license/notice are retained in upstream/.

Two supervisor guards reject that actual source-supported shape:

- owned.server requires endpoint.resolve()==endpoint. Once the native rendezvous
  exists this is false, so the post-bootstrap process recheck refuses.
- launch._endpoint_identity uses lstat and requires S_ISSOCK. At the advertised
  native pathname lstat reports S_IFLNK, so readiness fails immediately after the
  successful RPC connection and before TUI creation.

Thus the proposed native composition cannot reach registration with this source,
despite the synthetic plain-socket tests passing. Correct the local verification
and cleanup to distinguish the known advertised alias from its verified physical
endpoint, retaining exact native PID/birth/peer, private path and endpoint identity
checks. Do not merely remove validation, blindly accept arbitrary symlinks or
unlink an active/unrelated target. Keep bounded owned cleanup and refusal of
replacement/unrelated files. No new fields, framework or global socket scan needed.

Portable reproduction repro_rendezvous.py creates a disposable AF_UNIX socket and
symlink in a fresh private temporary directory. It separately exercises both
checks with other process facts held valid. Both fail with the current APIError;
rendezvous-failure.log retains results. Copy it into tests/unit/test_review_rendezvous.py
in an isolated bc6161c snapshot and run from works/:
`uv run --locked pytest -q tests/unit/test_review_rendezvous.py --no-cov`.
This simulates the pinned filesystem shape; it is not native execution or proof
of final native composition. Existing plain fake socket cases miss the mismatch.

## Independent checks and scope

Exact isolated /tmp/git-harness-review-TASK-011-bc6161c/works, locked uv/Python3.13:
123 owned-launch/API/native-context checks pass in1.87s; Ruff on changed modules/
test passes. Source inspection confirms startup-frozen receipt, graceful backend
shutdown before guarded sync, stop attempt after sync failure, no later label
lookup, bounded owned-child cleanup and no public adapter wiring. npm routing,
actual writer/probe/send/history, native drain/descendants and composition remain
explicitly unproved; no full matrix/build/package claim added here.

R1 is the specific pinned native-path correction needed before fixture work,
not a request for more unknown-only validators or a broader symlink threat model.
Return correction with source-backed fake rendezvous and existing cleanup controls
to the original reviewer. No native Codex/Claude CLI, help/version, user home/config
or sessions were accessed. All fake endpoints/test processes ended. Native checks
remain fresh Linux Docker/private state/no owner-home mounts/local mock APIs only.
Root AGENTS.md/LICENSE and unrelated peer source work were preserved.

## R1 corrected source/fake re-review

Exact3cb2254 independently closes R1; private supervisor component accepted within
its source/fake-test scope. The advertised pathname stays in argv/descriptor.
Only its canonical parent is required; the code verifies the pinned deterministic
physical address, user-owned0700 root,0600 socket and exact alias target/inode,
then rechecks endpoint capture after bootstrap. Cleanup verifies captured alias
and physical inodes, accepts normal native unlink and preserves changed endpoints
or unrelated files. Native process/RPC peer checks remain separate and unchanged.
No blind alias acceptance, global scan, new persistent fields or cleanup of a
shared root is introduced.

Independent exact snapshot /tmp/git-harness-review-TASK-011-3cb2254/works:
locked uv/Python3.13,133 owned-launch/API/context checks pass in1.75s; Ruff on
changed source/tests passes. The source-shaped regressions exercise both original
failing guards plus replacement, permissions, arbitrary-target and normal-unlink
controls. Autouse protected_directory redirects every test to fresh private /tmp
fixtures. Original generic-physical-name reproduction is preserved as failure
evidence, not rerun unmodified against corrected code (its arbitrary target is
now intentionally unsupported). All five retained pinned protocol/UDS files match
manifest SHA256 and Git blob hashes, with upstream license/notice intact.

No corrected full matrix/build/package/native composition claim is made. Actual
idle registration, native queue wake/receipt integration, npm selection, native
writer/history/probe behavior and drain/descendant cleanup retain their explicit
remaining gates. Public adapter is still unsupported; no default or full task
acceptance. Tests use only fake RPC/UDS and literal Python children, all ended;
Codex/Claude native0 and no host native socket root/home/config/session access.
Future native checks require exact source/fixture preflight and fresh Linux Docker
private state/no owner-home mounts/local mocks only. Prior R1 failure remains in
this report and raw evidence; peer integration draft was excluded from review.
