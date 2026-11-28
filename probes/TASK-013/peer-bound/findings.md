# Linux native Unix peer control

Developer/1, TASK-013, 2026-11-28. Manager scope91f2193. This is a probe-only
snapshot for original reviewer/1; TASK-013 remains assigned/incomplete. No
product/common/registration/stop/capability/dependency/pin change or contract
proposal. Defined assertions PASS; qualifications below are part of the result.

## Provenance and reproduction

Actual native2.0.23 Linux ARM executable SHA256371820cf... remains unchanged.
Image51c96ebcd6ce9c4896da5e4f512bd94011758ab45a01e67f4f5610b93c2949ad
contains base source23e4660, NOT this working-tree revision. Exact reviewed
foundation60a77e and peer probe sources are embedded overlays. The driver records
image/source/architecture/no mounts/network-none/commands and final removal;
report records each helper/plugin/controller hash. No code/dependency install
occurs during the native run. Native artifact/source relationship retains the
qualifications in peer-feasibility.md.

Reproduce from works/:
`uv run --locked python ../probes/TASK-013/run-native-probe.py native-peer-bound-exact.py UNIQUE_DEST`.
The exact script SHA is7680ed804a8a159222e8a8121cad58b08b755b3445a47bb49bc336649bf2dab0.
Compile all peer-bound/*.py and run the pure helper binding controls as recorded
in preparation. Normal helper may be invoked only inside the isolated Linux
fixture with a generated synthetic witness, never a real user's native session.

## Direct native and kernel observations

The actual TUI plugin successfully binds and accepts builtin Bun.listen AF_UNIX,
not a Python-owned witness server. Its fresh pathname parent is0700 and socket
0600; helper checks type/mode/UID and path identity around accepted exchanges.
Expected identity is captured from the actual controlled TUI, never a newer
registration/label. The helper checks kernel SO_PEERCRED PID/UID/GID against that
expected TUI, rechecks /proc birth/namespace/executable SHA before connect, after
peer credentials and after valid response, then rechecks socket/parent identity.
Successful state results require this entire path; JSON PID assertions alone do
not suffice. No native internal file/directory is modified.

First native TUI PID134 (distinct backend PID125) passes12 state controls:
current; foreign view/token/SID unknown; malformed witness unknown; old A revoked
at home; same-process A->B->A new current/old revoked; hot reload new nonce/current
with old endpoint unknown; old view against fresh endpoint unknown; exit unknown.
The native source watcher reloads the real plugin in the SAME TUI PID/birth.

Genuine old route handlers freeze full endpoint+OS+view/token/SID before waiting.
After A2 activation, each launches its own ephemeral Python helper with that
frozen object and a fresh challenge. Both helpers exit0, verify native peer,
return revoked with exact old expected fields/challenge and cannot select A2's
TEST label. No registration is made by that label check. Helpers never read a
current descriptor/owner file. The plugin consumes each owned helper's stdout;
no helper daemon or native auth/trust/policy bypass is added.

Six actual native-peer frame controls return unknown: malformed/oversized
request, incomplete request, held response, oversized/malformed response.
Kernel peer is verified as PID134 in all six. Incomplete/held budgets1s complete
in1.0035s/1.0039s; other invalid frames complete in0.23-0.28s. Request cap2048,
response cap4096 and LF/canonical request validation belong only to this probe.
The pure validator applies a real first-A current acknowledgement to a new
challenge and reentered A2 witness and refuses both; these replay/mismatch cases
are validator tests using actual native data, NOT over-wire stale-ack injection.

Later concurrent TUI PIDs157 and169 both report current for distinct views of
native A. Foreign/mixed view requests refuse. The short wrong-process fixture
listener PID181 has correct pathname permissions and is configured to echo a
matching challenge/expected frame with forged current. The helper rejects its
kernel PID before sending any request bytes, reason wrong_kernel_peer. Fixture
receives0bytes and exits0. Thus the forged response is CONFIGURED but never
actually sent/delivered; the observed result is pre-frame peer refusal, not an
over-wire forged-ack test. Preserve this distinction for review.

Actual backend follow-up reaches a held fixed provider request. Controller
intentionally SIGKILLs its own PID157 (expected exit-9); its endpoint becomes
unknown while PID169 stays current, same backend PID/birth remains alive and
native active-session state remains running. After release, third view PID183
is current, dead witness refuses, normal PID169 exit does not revoke183, then183
exits normally. Logical backend/session still lives after all views. Provider
counter4->5->5 proves replay/proof cause no inference. Final backend stdin EOF0.

The initial ABA/reload TUI and two normal later views exit0 with actual cleanup;
only the planned abrupt-death view is killed, no unexpected cleanup. Normal
owned pathname/parent cleanup runs before cleanup-end. Abrupt death leaves its
private stale pathname until container removal; it is never treated as revoked
or reused. Wrong-peer fixture removes its own path and exits. Driver removes the
entire no-mount private container/filesystem, including crash leftovers.

Every audited root has actual external IPv4/IPv6/DNS denials and a real traced
grandchild positive precheck. Full descendant syscall metadata has no payload
capture; native provider-port traffic and5 fixed requests/no rejects pass. All
owned native/helper/controller/container work has ended; no product test rerun
is needed for these probe-only edits. Prior1216 portable/29 distribution checks
remain qualified to productb791be6.

## Remaining boundaries

Linux ARM UID0 fixture only. No macOS/Windows support, cross-UID attack proof,
client authentication inside Bun, secure general-purpose helper installation or
untrusted manual-CLI origin proof. Frozen trusted extension closures are the
callback origin boundary tested here. Socket/kernel identity authenticates the
server process for this connection, not a logical writer or any arbitrary
caller's entitlement to act. Same-PID route and reload generations still require
the exact expected view/token/SID.

Endpoint loss/reload/abrupt death is UNKNOWN, never durable revocation/death or
permission to replace a live owner. Existing callback and registered-label
contracts are not implemented. Concurrent current views cannot prove exclusive
logical writer ownership; native backend busy/liveness guards remain separate.
A validated exchange is a snapshot, not a future lock or atomic registration/
cleanup transaction. No claim closes check/use races across later mutations.

Original reviewer must independently assess these limits and attempt falsifying
positive/revoked/unknown cases before any proposed integration/neutral contract.
Do not promote these observations into public support or move TASK-013 to done.
