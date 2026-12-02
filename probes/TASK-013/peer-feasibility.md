# Source-only Unix peer feasibility

Developer/1, TASK-013, 2026-11-28. No native client or new control executed.
No product/common/registration/capability change. This is feasibility, not
compatibility, response authentication or authority acceptance.

## Where the witness listener runs

The existing HTTP witness is **inside the real native TUI process**, created by
`Bun.serve` in `recorder-readonly-proof-tui.ts`'s Plugin.define setup. Python is
the outside HTTP client/PTY controller and fixed-provider server; it does not
host this witness listener. `native-readonly-proof/tui-controller.json` records
TUI PID125, plugin setup/proof endpoint PID125 and backend PID132. The outer
probe verifies actual executable SHA371820cf..., then its owned PTY child execs
that binary. This is qualified native fixture evidence, not an HTTP peer proof.

Exact release source at commit0fd7e2829449b052abf0078666669302923d77af:
`packages/tui/src/plugin/context.tsx:182,639` directly awaits plugin.setup in the
TUI host; `packages/plugin/src/host.ts:46` imports the module in process.
`packages/plugin/src/source.bun.ts` uses the normal Bun runtime loader, not a
separate Python/daemon host. The existing fixture already exercises Bun.serve
in that same setup. No separate helper owns its listener.

## Source-level AF_UNIX feasibility

**Feasible as a bounded next control, not yet verified in the pinned binary.**
The pinned root package.json selects Bun1.4.2 and SDK bun-types1.4.2. The exact
SDK npm tarball is SRI-verified without install/execution; original declarations,
package license metadata and exact-tag Bun license document are retained.
`bun-types-1.4.2/bun.d.ts:7128` defines a Unix path option for builtin sockets;
line7175 overloads Bun.listen with that option and returns UnixSocketListener.
Line6947 supplies listener stop. Existing `node:fs` builtins can create a fresh
0700 directory and chmod its own pathname socket0600. This requires no new
package, FFI or helper daemon. Raw bounded frames avoid an added HTTP library.

The exact release build script compiles Bun via Bun.build; it can optionally
select BUN_COMPILE_RELEASE. Root packageManager/SDK pin is **not proof of the
binary's embedded Bun revision**. The npm native artifact was not built locally
from this source. Actual AF_UNIX bind/accept/close and peer PID therefore remain
unproved until the approved exact-native control.

Source/metadata hashes and URLs: peer-feasibility-source-manifest.json and
bun-types-feasibility-manifest.json. Retrieval scripts do not install/run code.

## What peer credentials could establish

Linux [unix(7)](https://man7.org/linux/man-pages/man7/unix.7.html) documents
SO_PEERCRED for connected AF_UNIX stream sockets, with peer credentials captured
at connection/listen creation. A Python client can obtain the kernel peer PID,
UID/GID from its connected descriptor, then compare the actual PID's OS birth,
namespace and /proc/PID/exe hash with the expected native TUI before/after the
exact-witness exchange. This avoids trusting a PID in a response or an endpoint
file. It should reject a Python replacement listener even if its JSON says
current. That rejection has not been executed here.

SO_PEERCRED alone does not supply a session/activation generation, prove an
immutable helper acknowledgement, authenticate the client inside Bun, or prove
exclusive backend writer ownership. The same TUI PID survives route reentry and
hot reload; exact immutable expected view/token/SID still matters. Socket
permissions and process birth are supporting evidence, never a replacement for
that expected witness. Only Linux ARM is a prospective control; no macOS claim.

## Bound next experiment

One private pathname listener owned directly by the native plugin, not abstract
namespace or a shared/replaced native path. Reuse strict no-payload child audit,
positive grandchild check, external denials and fixed provider. Verify actual
SO_PEERCRED identifies the TUI rather than backend/Python; recheck OS identity
around a bounded exact expected-nonce request and immutable helper ack. Keep old
callback values frozen before the gate; a newer test label must not authorize an
old witness. Include a wrong-peer fixture refusal and normal cleanup. No common
register/stop/lease publication or actual registered-label authority.

Lost endpoint remains unknown, including after hot reload; do not replace a live
old owner on this result. Concurrent current views remain distinct and native
logical-session busy/writer checks stay separate. Any retained acknowledgement,
helper handoff, reload transition or neutral contract requires manager scope and
owner approval where it changes approved behavior. No native experiment is
started by this feasibility report.
